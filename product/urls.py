"""
Backward-compatible shim.

Routes are now defined in the MVC route layer (`product/routes/`).
This module re-exports them so ``include('product.urls')`` keeps working.
"""
from .routes.product_routes import urlpatterns

__all__ = ["urlpatterns"]
