import logging
import uuid
from urllib.parse import quote

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.banners.models import Banner
from app.banners.schemas import BannerCreate, BannerUpdate
from app.images.router import CDN_OR_S3_BASE, VARIANT_WIDTHS
from app.products.crud import fetch_all_gallery
from app.products.models import ProductModel
from app.s3.s3_config import s3, AWS_S3_BUCKET_NAME

logger = logging.getLogger(__name__)

BANNER_PREFIX = "banners/"


# ---------------------------------------------------------------------------
# S3 helpers
# ---------------------------------------------------------------------------

def new_banner_key() -> str:
    return f"{BANNER_PREFIX}{uuid.uuid4().hex}"


def delete_banner_files(key: str | None) -> None:
    """Delete a custom banner image (original + every -w<width> variant). Best effort."""
    if not key or not key.startswith(BANNER_PREFIX):
        return  # never touch anything outside the banners/ namespace
    files = [f"{key}.webp"] + [f"{key}-w{w}.webp" for w in VARIANT_WIDTHS]
    for file_key in files:
        try:
            s3.delete_object(Bucket=AWS_S3_BUCKET_NAME, Key=file_key)
        except Exception as e:
            logger.warning(f"Could not delete {file_key}: {e}")


def _banner_versions() -> dict[str, int]:
    """{ "banners/<uuid>": last-modified timestamp } for every custom banner original."""
    versions: dict[str, int] = {}
    try:
        for page in s3.get_paginator("list_objects_v2").paginate(
            Bucket=AWS_S3_BUCKET_NAME, Prefix=BANNER_PREFIX
        ):
            for obj in page.get("Contents", []):
                full_key = obj["Key"]
                if not full_key.endswith(".webp"):
                    continue
                base = full_key[: -len(".webp")]
                if "-w" in base.rsplit("/", 1)[-1]:
                    continue  # resized variant
                versions[base] = int(obj["LastModified"].timestamp())
    except Exception as e:
        logger.error(f"Could not list banner images: {e}")
    return versions


def _custom_url(key: str, versions: dict[str, int]) -> str | None:
    version = versions.get(key)
    if version is None:
        return None  # file is missing in S3
    return f"{CDN_OR_S3_BASE}/{quote(key + '.webp', safe='')}?v={version}"


def _product_image_url(product: ProductModel, gallery: dict) -> str | None:
    images = gallery.get(product.title) or []
    if not images:
        return None
    first = images[0]
    if first.cdn_url:
        return first.cdn_url
    return f"{CDN_OR_S3_BASE}/{quote(first.key + '.webp', safe='')}"


# ---------------------------------------------------------------------------
# Serialisation
# ---------------------------------------------------------------------------

def _clean(value: str | None) -> str | None:
    value = (value or "").strip()
    return value or None


def serialize(banners: list[Banner]) -> list[dict]:
    """Banner rows -> dicts with resolved image url (None when no image can be resolved)."""
    versions = _banner_versions() if any(b.custom_image_key for b in banners) else {}
    gallery_cache: list[dict] = []  # fetched lazily: one bucket listing at most

    def gallery() -> dict:
        if not gallery_cache:
            gallery_cache.append(fetch_all_gallery())
        return gallery_cache[0]

    result = []
    for b in banners:
        product = b.product
        image_url = _custom_url(b.custom_image_key, versions) if b.custom_image_key else None
        is_custom = image_url is not None
        if image_url is None:
            # no custom image (or its file is missing): first product image
            image_url = _product_image_url(product, gallery())
        result.append({
            "id": b.id,
            "product_id": b.product_id,
            "product_slug": product.slug,
            "product_title": product.title,
            "product_type": product.product_type,
            "product_price": product.price,
            "custom_title": b.custom_title,
            "custom_subtitle": b.custom_subtitle,
            "display_title": b.custom_title if (b.custom_title or "").strip() else product.title,
            "image_url": image_url,
            "is_custom_image": is_custom,
            "sort_order": b.sort_order,
            "is_active": b.is_active,
            "custom_image_key": b.custom_image_key,
        })
    return result


# ---------------------------------------------------------------------------
# Queries / mutations
# ---------------------------------------------------------------------------

def _ordered_query(db: Session):
    return db.query(Banner).order_by(Banner.sort_order.asc(), Banner.id.asc())


def list_public(db: Session) -> list[dict]:
    banners = _ordered_query(db).filter(Banner.is_active.is_(True)).all()
    return [item for item in serialize(banners) if item["image_url"]]


def list_admin(db: Session) -> list[dict]:
    return serialize(_ordered_query(db).all())


def _get_banner(db: Session, banner_id: int) -> Banner:
    banner = db.query(Banner).filter(Banner.id == banner_id).first()
    if not banner:
        raise HTTPException(status_code=404, detail="Banner not found")
    return banner


def _require_product(db: Session, product_id: str) -> ProductModel:
    product = db.query(ProductModel).filter(ProductModel.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


def create_banner(db: Session, data: BannerCreate) -> dict:
    _require_product(db, data.product_id)
    max_order = db.query(func.max(Banner.sort_order)).scalar()
    banner = Banner(
        product_id=data.product_id,
        custom_title=_clean(data.custom_title),
        custom_subtitle=_clean(data.custom_subtitle),
        custom_image_key=data.custom_image_key,
        is_active=data.is_active,
        sort_order=(max_order + 1) if max_order is not None else 0,
    )
    db.add(banner)
    db.commit()
    db.refresh(banner)
    return serialize([banner])[0]


def update_banner(db: Session, banner_id: int, data: BannerUpdate) -> dict:
    banner = _get_banner(db, banner_id)
    changes = data.model_dump(exclude_unset=True)
    old_key = banner.custom_image_key

    if "product_id" in changes:
        if not changes["product_id"]:
            raise HTTPException(status_code=400, detail="product_id must not be empty")
        _require_product(db, changes["product_id"])
        banner.product_id = changes["product_id"]
    if "custom_title" in changes:
        banner.custom_title = _clean(changes["custom_title"])
    if "custom_subtitle" in changes:
        banner.custom_subtitle = _clean(changes["custom_subtitle"])
    if "is_active" in changes and changes["is_active"] is not None:
        banner.is_active = changes["is_active"]
    if "custom_image_key" in changes:
        banner.custom_image_key = changes["custom_image_key"]

    db.commit()
    db.refresh(banner)
    if old_key and old_key != banner.custom_image_key:
        delete_banner_files(old_key)  # replaced or cleared
    return serialize([banner])[0]


def delete_banner(db: Session, banner_id: int) -> None:
    banner = _get_banner(db, banner_id)
    key = banner.custom_image_key
    db.delete(banner)
    db.commit()
    delete_banner_files(key)


def reorder(db: Session, banner_ids: list[int]) -> None:
    if len(set(banner_ids)) != len(banner_ids):
        raise HTTPException(status_code=400, detail="Duplicate banner ids")
    all_banners = _ordered_query(db).all()
    by_id = {b.id: b for b in all_banners}
    missing = [i for i in banner_ids if i not in by_id]
    if missing:
        raise HTTPException(status_code=404, detail=f"Banners not found: {missing}")
    ordered = [by_id[i] for i in banner_ids] + [b for b in all_banners if b.id not in set(banner_ids)]
    for index, banner in enumerate(ordered):
        banner.sort_order = index
    db.commit()


def custom_keys_for_product(db: Session, product_id: str) -> list[str]:
    """Custom image keys of banners linked to a product (used before the product is deleted)."""
    rows = (
        db.query(Banner.custom_image_key)
        .filter(Banner.product_id == product_id, Banner.custom_image_key.isnot(None))
        .all()
    )
    return [row[0] for row in rows]

