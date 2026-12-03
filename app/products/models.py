from sqlalchemy import Column, String, Integer, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from app.postgres.database import Base
import uuid


class ProductModel(Base):
    __tablename__ = "products"

    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    product_type = Column(String, nullable=False)
    title = Column(String, nullable=False)
    slug = Column(String, unique=True, index=True, nullable=True)
    description = Column(String, nullable=False)
    ingredients = Column(String, nullable=True)
    instructions = Column(String, nullable=True)
    characteristics = Column(JSONB, nullable=True, default=dict)
    price = Column(Integer, nullable=False)
    flavour = Column(String, nullable=False)
    weight = Column(Integer, nullable=False)

    bundle_items = relationship(
        "BundleItemModel",
        foreign_keys="BundleItemModel.bundle_id",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class BundleItemModel(Base):
    __tablename__ = "bundle_items"
    __table_args__ = (
        CheckConstraint("quantity >= 1", name="ck_bundle_items_quantity_positive"),
        CheckConstraint("bundle_id <> item_product_id", name="ck_bundle_items_no_self"),
    )

    bundle_id = Column(String, ForeignKey("products.id", ondelete="CASCADE"), primary_key=True, index=True)
    item_product_id = Column(String, ForeignKey("products.id", ondelete="CASCADE"), primary_key=True, index=True)
    quantity = Column(Integer, nullable=False, default=1)

    item_product = relationship("ProductModel", foreign_keys=[item_product_id])

    @property
    def product_id(self):
        return self.item_product_id

    @property
    def title(self):
        return self.item_product.title

    @property
    def slug(self):
        return self.item_product.slug


class ProductTypeModel(Base):
    __tablename__ = "product_types"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, unique=True, nullable=False)


class ProductFlavourModel(Base):
    __tablename__ = "product_flavours"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, unique=True, nullable=False)
