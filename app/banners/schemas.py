from typing import List, Optional, Dict

from pydantic import BaseModel, Field

# "banners/<uuid hex>" - never collides with product gallery keys ("<title>_<n>")
BANNER_KEY_PATTERN = r"^banners/[A-Za-z0-9-]{8,64}$"


class BannerCreate(BaseModel):
    product_id: str
    custom_title: Optional[str] = None
    custom_subtitle: Optional[str] = None
    custom_image_key: Optional[str] = Field(default=None, pattern=BANNER_KEY_PATTERN)
    is_active: bool = True


class BannerUpdate(BaseModel):
    """Partial update: only fields present in the request body are changed
    (an explicit `custom_image_key: null` reverts to the product's first image)."""
    product_id: Optional[str] = None
    custom_title: Optional[str] = None
    custom_subtitle: Optional[str] = None
    custom_image_key: Optional[str] = Field(default=None, pattern=BANNER_KEY_PATTERN)
    is_active: Optional[bool] = None


class BannerReorder(BaseModel):
    banner_ids: List[int]


class BannerPublic(BaseModel):
    id: int
    product_id: str
    product_slug: Optional[str] = None
    product_title: str
    product_type: Optional[str] = None
    product_price: int
    custom_title: Optional[str] = None
    custom_subtitle: Optional[str] = None
    display_title: str
    image_url: str
    is_custom_image: bool
    sort_order: int


class BannerAdmin(BannerPublic):
    image_url: Optional[str] = None  # empty when neither a custom nor a product image exists
    is_active: bool
    custom_image_key: Optional[str] = None


class BannerUploadUrls(BaseModel):
    key: str
    urls: Dict[str, str]  # "original" / "200" / "480" ... -> presigned PUT url

