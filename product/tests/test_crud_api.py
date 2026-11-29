from decimal import Decimal

from rest_framework import status
from rest_framework.test import APITestCase

from product.models import Product


class ProductCRUDAPITests(APITestCase):
    """Unit tests for the Product CRUD endpoints (happy path + error path)."""

    LIST_URL = "/api/products/"

    def _detail_url(self, pk):
        return f"/api/products/{pk}/"

    def _payload(self, **overrides):
        data = {
            "name": "Produk Contoh",
            "description": "Deskripsi produk contoh",
            "price": "1500.00",
        }
        data.update(overrides)
        return data

    # ------------------------------------------------------------------ CREATE
    def test_create_product_success(self):
        response = self.client.post(self.LIST_URL, self._payload(), format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Product.objects.count(), 1)
        product = Product.objects.first()
        self.assertEqual(product.name, "Produk Contoh")
        self.assertEqual(product.price, Decimal("1500.00"))

    def test_create_product_missing_price_returns_400(self):
        response = self.client.post(
            self.LIST_URL,
            {"name": "Tanpa Harga", "description": "x"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("price", response.data)
        self.assertEqual(Product.objects.count(), 0)

    def test_create_product_invalid_price_returns_400(self):
        response = self.client.post(
            self.LIST_URL, self._payload(price="bukan-angka"), format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("price", response.data)
        self.assertEqual(Product.objects.count(), 0)

    # -------------------------------------------------------------------- LIST
    def test_list_products_is_ordered_desc_by_id(self):
        for i in range(3):
            Product.objects.create(
                name=f"P{i}", description="d", price=Decimal("1.00")
            )
        response = self.client.get(self.LIST_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ids = [item["id"] for item in response.data["results"]]
        self.assertEqual(ids, sorted(ids, reverse=True))

    def test_list_products_first_page_shape(self):
        for i in range(3):
            Product.objects.create(
                name=f"P{i}", description="d", price=Decimal("1.00")
            )
        response = self.client.get(self.LIST_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["page"], 1)
        self.assertEqual(response.data["total"], 3)
        self.assertEqual(len(response.data["results"]), 3)

    def test_list_products_pagination_second_page(self):
        for i in range(7):
            Product.objects.create(
                name=f"P{i}", description="d", price=Decimal("1.00")
            )
        response = self.client.get(self.LIST_URL, {"page": 2})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["page"], 2)
        self.assertEqual(response.data["total"], 7)
        # Page size is 5 -> the second page holds the remaining 2 items.
        self.assertEqual(len(response.data["results"]), 2)

    # ------------------------------------------------------------------ DETAIL
    def test_retrieve_product_detail(self):
        product = Product.objects.create(
            name="Detail", description="d", price=Decimal("9.99")
        )
        response = self.client.get(self._detail_url(product.pk))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Detail")
        self.assertEqual(response.data["id"], product.pk)

    def test_retrieve_missing_product_returns_404(self):
        response = self.client.get(self._detail_url(999999))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # ------------------------------------------------------------------ UPDATE
    def test_update_product_put(self):
        product = Product.objects.create(
            name="Lama", description="d", price=Decimal("1.00")
        )
        response = self.client.put(
            self._detail_url(product.pk),
            {"name": "Baru", "description": "deskripsi baru", "price": "2.00"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        product.refresh_from_db()
        self.assertEqual(product.name, "Baru")
        self.assertEqual(product.price, Decimal("2.00"))

    def test_update_product_invalid_returns_400(self):
        product = Product.objects.create(
            name="Lama", description="d", price=Decimal("1.00")
        )
        response = self.client.put(
            self._detail_url(product.pk),
            {"name": "", "description": "d", "price": "2.00"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        product.refresh_from_db()
        self.assertEqual(product.name, "Lama")

    def test_update_missing_product_returns_404(self):
        response = self.client.put(
            self._detail_url(999999), self._payload(), format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # ------------------------------------------------------------------ DELETE
    def test_delete_product(self):
        product = Product.objects.create(
            name="Hapus", description="d", price=Decimal("1.00")
        )
        response = self.client.delete(self._detail_url(product.pk))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Product.objects.filter(pk=product.pk).exists())

    def test_delete_missing_product_returns_404(self):
        response = self.client.delete(self._detail_url(999999))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
