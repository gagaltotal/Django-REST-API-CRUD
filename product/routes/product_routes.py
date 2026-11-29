"""
Route definitions for the ``product`` app (MVC **Route** layer).

Routes only map URLs to controllers — no business logic lives here.
"""
from django.urls import path

from ..controllers.product_controller import (
    ProductDetailController,
    ProductListCreateController,
)

urlpatterns = [
    path(
        "products/",
        ProductListCreateController.as_view(),
        name="product-list-create",
    ),
    path(
        "products/<int:pk>/",
        ProductDetailController.as_view(),
        name="product-detail",
    ),
]
