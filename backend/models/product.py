"""
Pydantic models for the Product Catalogue Generator.
Defines the data shapes for products and catalogue requests.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, List


class ProductSpec(BaseModel):
    """A single key-value specification for a product."""
    key: str
    value: str


class Product(BaseModel):
    """
    Represents a single product in the catalogue.
    Description and image are optional — AI will fill them in if missing.
    """
    name: str = Field(..., min_length=1, description="Product name")
    price: float = Field(..., gt=0, description="Product price")
    description: Optional[str] = Field(None, description="Product description (AI-generated if missing)")
    image_url: Optional[str] = Field(None, description="Product image URL (Pollinations-generated if missing)")
    specifications: List[ProductSpec] = Field(default_factory=list, description="Key-value specs")
    currency: str = Field("USD", description="Currency symbol or code")


class CatalogueRequest(BaseModel):
    """
    Request body for catalogue generation.
    Contains all products and the chosen display template.
    """
    products: List[Product] = Field(..., min_length=1, description="List of products")
    template: str = Field("modern", description="Template name: modern | minimal | premium")
    catalogue_title: str = Field("Product Catalogue", description="Title shown on the catalogue")
    accent_color: Optional[str] = Field(None, description="Optional hex accent color for theming")


class EnrichedProduct(BaseModel):
    """
    Product after AI enrichment — all fields guaranteed to be filled.
    Used internally by the backend pipeline.
    """
    name: str
    price: float
    description: str
    image_url: str
    specifications: List[ProductSpec]
    currency: str
