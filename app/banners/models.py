from sqlalchemy import Column, String, Integer, Boolean, ForeignKey, DateTime, func
from sqlalchemy.orm import relationship

from app.postgres.database import Base
from app.products.models import ProductModel  # noqa: F401  (products table must exist for the FK)


class Banner(Base):
    __tablename__ = "banners"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(
        String,
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    # S3 key without extension ("banners/<uuid>"); NULL = use the product's first image
    custom_image_key = Column(String, nullable=True)
    custom_title = Column(String, nullable=True)
    custom_subtitle = Column(String, nullable=True)
    sort_order = Column(Integer, nullable=False, default=0, index=True)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    product = relationship("ProductModel", foreign_keys=[product_id], lazy="joined")

