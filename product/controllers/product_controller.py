"""
Product controllers (MVC **Controller** layer).

Concrete controllers for the `Product` resource. They only wire the
generic base controllers to the `Product` model + serializer, so the
behaviour stays identical to the previous `product/views.py`.
"""
from ..models import Product
from ..serializers import ProductSerializer
from .base_controller import DetailController, ListCreateController


class ProductListCreateController(ListCreateController):
    """``GET /api/products/`` (list + pagination) and ``POST`` (create)."""

    model = Product
    serializer_class = ProductSerializer


class ProductDetailController(DetailController):
    """``GET`` / ``PUT`` / ``DELETE`` for ``/api/products/<pk>/``."""

    model = Product
    serializer_class = ProductSerializer
