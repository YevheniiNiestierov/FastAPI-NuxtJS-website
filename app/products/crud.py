import os
import re
import uuid
from urllib.parse import quote

from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from app.products.models import ProductModel, ProductTypeModel, ProductFlavourModel, BundleItemModel
from app.products.schemas import CreateProduct, ImageItem, BundleItemInput
from app.s3.s3_config import s3, AWS_S3_BUCKET_NAME

BUNDLE_PRODUCT_TYPE = "Подарунковий набір"

# Optional CDN in front of the bucket (e.g. https://assets.example.com). When empty,
# cdn_url is left blank and the frontend serves images through the API instead.
CDN_BASE = os.environ.get("CDN_BASE", "").rstrip("/")


def fetch_all_gallery() -> dict[str, list[ImageItem]]:
    """One S3 listing for the whole bucket, grouped by product title and sorted by index."""
    contents = []
    try:
        for page in s3.get_paginator("list_objects_v2").paginate(Bucket=AWS_S3_BUCKET_NAME):
            contents.extend(page.get("Contents", []))
    except Exception:
        return {}

    grouped: dict[str, list[tuple[int, str, str, int]]] = {}
    for obj in contents:
        full_key = obj["Key"]
        base = os.path.splitext(full_key)[0]
        if re.search(r"_\d+-w\d+$", base):
            continue  # resized variant, served via the Worker's ?w= parameter
        match = re.match(r"^(.+)_(\d+)$", base)
        name, order = (match.group(1), int(match.group(2))) if match else (base, 0)
        grouped.setdefault(name, []).append((order, base, full_key, int(obj["LastModified"].timestamp())))

    return {
        name: [
            # ?v=<last-modified> makes the URL change whenever the image is replaced/reordered,
            # which is what lets the Cloudflare Worker cache it for a year (immutable).
            ImageItem(
                key=base,
                cdn_url=f"{CDN_BASE}/{quote(full_key, safe='')}?v={version}" if CDN_BASE else "",
            )
            for _, base, full_key, version in sorted(items)
        ]
        for name, items in grouped.items()
    }

# ---------------------------------------------------------------------------
# Seed data
# ---------------------------------------------------------------------------

_DEFAULT_TYPES = [
    "Мило", "Мило для рук", "Скраб", "Мило для душу",
    "Бомбочка для вани", "Твердий шампунь", "Подарунковий набір",
]
_DEFAULT_FLAVOURS = ["Манго", "Кастильське", "Авокадо", "Чорний кмин"]


def seed_types_and_flavours(db: Session):
    """Seed default types/flavours if the tables are empty (called once at startup)."""
    if db.query(ProductTypeModel).count() == 0:
        for name in _DEFAULT_TYPES:
            db.add(ProductTypeModel(name=name))
    if db.query(ProductFlavourModel).count() == 0:
        for name in _DEFAULT_FLAVOURS:
            db.add(ProductFlavourModel(name=name))
    db.commit()


# ---------------------------------------------------------------------------
# Types / flavours
# ---------------------------------------------------------------------------

def get_types(db: Session) -> list[str]:
    rows = db.query(ProductTypeModel).order_by(ProductTypeModel.id).all()
    return [row.name for row in rows]


def get_flavours(db: Session) -> list[str]:
    rows = db.query(ProductFlavourModel).order_by(ProductFlavourModel.id).all()
    return [row.name for row in rows]


def add_type(db: Session, name: str) -> str:
    name = name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Name must not be empty")
    if db.query(ProductTypeModel).filter(ProductTypeModel.name == name).first():
        raise HTTPException(status_code=400, detail="Type already exists")
    db.add(ProductTypeModel(name=name))
    db.commit()
    return name


def add_flavour(db: Session, name: str) -> str:
    name = name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Name must not be empty")
    if db.query(ProductFlavourModel).filter(ProductFlavourModel.name == name).first():
        raise HTTPException(status_code=400, detail="Flavour already exists")
    db.add(ProductFlavourModel(name=name))
    db.commit()
    return name


# ---------------------------------------------------------------------------
# Products
# ---------------------------------------------------------------------------

_TRANSLIT = {
    "а": "a", "б": "b", "в": "v", "г": "h", "ґ": "g", "д": "d", "е": "e", "є": "ie",
    "ж": "zh", "з": "z", "и": "y", "і": "i", "ї": "i", "й": "i", "к": "k", "л": "l",
    "м": "m", "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shch", "ь": "",
    "ю": "iu", "я": "ia", "ъ": "", "ы": "y", "э": "e", "ё": "io",
}


def slugify(text: str) -> str:
    """Transliterate Cyrillic to Latin and reduce to lowercase [a-z0-9-]."""
    out = "".join(_TRANSLIT.get(ch, ch) for ch in text.lower().replace("’", "").replace("'", ""))
    out = re.sub(r"[^a-z0-9]+", "-", out).strip("-")
    return out or "product"


def _unique_slug(db: Session, base: str, exclude_id: str | None = None) -> str:
    slug, n = base, 2
    while True:
        query = db.query(ProductModel.id).filter(ProductModel.slug == slug)
        if exclude_id:
            query = query.filter(ProductModel.id != exclude_id)
        if not query.first():
            return slug
        slug = f"{base}-{n}"
        n += 1


def backfill_slugs(db: Session) -> None:
    """Give a slug to every product that lacks one (called at startup)."""
    for product in db.query(ProductModel).filter(ProductModel.slug.is_(None)).all():
        product.slug = _unique_slug(db, slugify(product.title), product.id)
        db.flush()
    db.commit()


def _sync_bundle_items(db: Session, db_product: ProductModel, items: list[BundleItemInput]) -> None:
    """Replace the bundle contents; non-bundle products never keep items."""
    if db_product.product_type != BUNDLE_PRODUCT_TYPE:
        db.query(BundleItemModel).filter(BundleItemModel.bundle_id == db_product.id).delete()
        return

    merged: dict[str, int] = {}
    for item in items:
        merged[item.product_id] = merged.get(item.product_id, 0) + item.quantity

    if db_product.id in merged:
        raise HTTPException(status_code=400, detail="Набір не може містити сам себе")

    if merged:
        found = {
            p.id: p
            for p in db.query(ProductModel).filter(ProductModel.id.in_(list(merged))).all()
        }
        for pid in merged:
            target = found.get(pid)
            if target is None:
                raise HTTPException(status_code=400, detail=f"Товар {pid} не існує")
            if target.product_type == BUNDLE_PRODUCT_TYPE:
                raise HTTPException(status_code=400, detail="Подарунковий набір не може входити в інший набір")

    db.query(BundleItemModel).filter(BundleItemModel.bundle_id == db_product.id).delete()
    db.flush()
    for pid, qty in merged.items():
        db.add(BundleItemModel(bundle_id=db_product.id, item_product_id=pid, quantity=qty))


def insert_new_product(db: Session, product: CreateProduct) -> ProductModel:
    data = product.model_dump()
    bundle_items = product.bundle_items
    data.pop("bundle_items", None)
    slug_base = data.pop("slug", None) or data["title"]
    data["slug"] = _unique_slug(db, slugify(slug_base))
    db_product = ProductModel(id=str(uuid.uuid4()), **data)
    db.add(db_product)
    db.flush()
    _sync_bundle_items(db, db_product, bundle_items)
    db.commit()
    return get_product(db, db_product.id)


def _with_bundle_items():
    return joinedload(ProductModel.bundle_items).joinedload(BundleItemModel.item_product)


def get_products(db: Session) -> list[ProductModel]:
    return db.query(ProductModel).options(_with_bundle_items()).all()


def get_product(db: Session, id_or_slug: str) -> ProductModel:
    product = (
        db.query(ProductModel)
        .options(_with_bundle_items())
        .filter((ProductModel.id == id_or_slug) | (ProductModel.slug == id_or_slug))
        .first()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


def rename_gallery(old_title: str, new_title: str) -> None:
    """Images are keyed by product title (<title>_<n>.<ext>): move them when the title changes."""
    if old_title == new_title:
        return
    pattern = re.compile(rf"^{re.escape(old_title)}_(\d+)$")
    try:
        for page in s3.get_paginator("list_objects_v2").paginate(Bucket=AWS_S3_BUCKET_NAME, Prefix=f"{old_title}_"):
            for obj in page.get("Contents", []):
                base, ext = os.path.splitext(obj["Key"])
                match = pattern.match(base)
                if not match:
                    continue
                s3.copy_object(
                    Bucket=AWS_S3_BUCKET_NAME,
                    CopySource={"Bucket": AWS_S3_BUCKET_NAME, "Key": obj["Key"]},
                    Key=f"{new_title}_{match.group(1)}{ext}",
                )
                s3.delete_object(Bucket=AWS_S3_BUCKET_NAME, Key=obj["Key"])
    except Exception:
        raise HTTPException(status_code=500, detail="Could not rename product images")


def update_product(db: Session, product_id: str, product: CreateProduct) -> ProductModel:
    db_product = get_product(db, product_id)
    old_title = db_product.title
    data = product.model_dump()
    data.pop("bundle_items", None)
    if (
        product.product_type == BUNDLE_PRODUCT_TYPE
        and db_product.product_type != BUNDLE_PRODUCT_TYPE
        and db.query(BundleItemModel).filter(BundleItemModel.item_product_id == db_product.id).first()
    ):
        raise HTTPException(
            status_code=400,
            detail="Товар входить до складу набору, тому не може стати подарунковим набором",
        )
    requested = data.pop("slug", None)
    for key, value in data.items():
        setattr(db_product, key, value)
    if requested:
        db_product.slug = _unique_slug(db, slugify(requested), db_product.id)
    elif not db_product.slug:
        db_product.slug = _unique_slug(db, slugify(db_product.title), db_product.id)
    db.flush()
    _sync_bundle_items(db, db_product, product.bundle_items)
    rename_gallery(old_title, db_product.title)
    db.commit()
    return get_product(db, db_product.id)


def delete_item(db: Session, product_id: str) -> dict:
    from app.cart.models import CartItemModel
    from app.banners.crud import custom_keys_for_product, delete_banner_files

    product = get_product(db, product_id)
    # Banner rows are removed by the DB cascade; collect their custom images first
    banner_image_keys = custom_keys_for_product(db, product.id)
    db.query(CartItemModel).filter(CartItemModel.product_id == product.id).delete()
    db.query(BundleItemModel).filter(
        (BundleItemModel.bundle_id == product.id) | (BundleItemModel.item_product_id == product.id)
    ).delete(synchronize_session=False)
    db.expire_all()
    db.delete(product)
    db.commit()
    for key in banner_image_keys:
        delete_banner_files(key)
    return {"message": "Product deleted"}