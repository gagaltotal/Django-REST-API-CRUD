from decimal import Decimal

from django.test import TestCase

from product.models import Product


class ProductModelTests(TestCase):
    """Unit tests for the Product model."""

    def test_str_returns_name(self):
        product = Product(name="Kaos Polos")
        self.assertEqual(str(product), "Kaos Polos")

    def test_meta_ordering_is_latest_first(self):
        self.assertEqual(Product._meta.ordering, ["-created_at"])

    def test_create_product_persists_fields(self):
        product = Product.objects.create(
            name="Sepatu",
            description="Sepatu lari",
            price=Decimal("250000.00"),
        )
        self.assertIsNotNone(product.pk)
        self.assertEqual(product.price, Decimal("250000.00"))
        self.assertIsNotNone(product.created_at)
