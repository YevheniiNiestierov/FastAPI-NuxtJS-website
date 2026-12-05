from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth.jwt import get_current_admin
from app.banners import crud
from app.banners.schemas import (
    BannerAdmin, BannerCreate, BannerPublic, BannerReorder, BannerUpdate, BannerUploadUrls,
)
from app.images.router import VARIANT_WIDTHS
from app.postgres.database import get_db
from app.s3.s3_config import s3, AWS_S3_BUCKET_NAME

router = APIRouter(
    tags=["Banners"],
    prefix="/banners"
)


@router.get("/", response_model=List[BannerPublic])
def get_banners(db: Session = Depends(get_db)):
    return crud.list_public(db)


@router.get("/admin", response_model=List[BannerAdmin])
def get_banners_admin(db: Session = Depends(get_db), current_user=Depends(get_current_admin)):
    return crud.list_admin(db)


@router.post("/", response_model=BannerAdmin)
def create_banner(data: BannerCreate, db: Session = Depends(get_db), current_user=Depends(get_current_admin)):
    return crud.create_banner(db, data)


@router.put("/reorder")
def reorder_banners(data: BannerReorder, db: Session = Depends(get_db), current_user=Depends(get_current_admin)):
    crud.reorder(db, data.banner_ids)
    return {"banner_ids": data.banner_ids}


@router.post("/upload-url", response_model=BannerUploadUrls)
def get_banner_upload_urls(current_user=Depends(get_current_admin), expires: int = 3600):
    """Presigned PUT urls for a new banners/<uuid>.webp and its -w<width>.webp variants."""
    key = crud.new_banner_key()
    files = {"original": f"{key}.webp"}
    files.update({str(w): f"{key}-w{w}.webp" for w in VARIANT_WIDTHS})
    try:
        urls = {
            name: s3.generate_presigned_url(
                ClientMethod="put_object",
                ExpiresIn=expires,
                Params={"Bucket": AWS_S3_BUCKET_NAME, "Key": file_key, "ContentType": "image/webp"},
            )
            for name, file_key in files.items()
        }
    except Exception:
        raise HTTPException(status_code=500, detail="Could not create upload urls")
    return {"key": key, "urls": urls}


@router.patch("/{banner_id}", response_model=BannerAdmin)
def update_banner(banner_id: int, data: BannerUpdate, db: Session = Depends(get_db), current_user=Depends(get_current_admin)):
    return crud.update_banner(db, banner_id, data)


@router.delete("/{banner_id}")
def delete_banner(banner_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_admin)):
    crud.delete_banner(db, banner_id)
    return {"message": "Banner deleted"}

