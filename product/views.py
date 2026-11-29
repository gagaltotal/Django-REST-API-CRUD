"""
Backward-compatible shim.

The view/controller logic now lives in the MVC controller layer
(`product/controllers/`). These aliases are kept so existing imports
such as `from product.views import ProductListCreateAPIView` keep working.
"""
from .controllers.product_controller import (
    ProductDetailController,
    ProductListCreateController,
)


class ProductListCreateAPIView(ProductListCreateController):
    """Deprecated alias for :class:`ProductListCreateController`."""


class ProductDetailAPIView(ProductDetailController):
    """Deprecated alias for :class:`ProductDetailController`."""


__all__ = ["ProductListCreateAPIView", "ProductDetailAPIView"]
