import io
import tempfile
from types import SimpleNamespace

from django.contrib.auth.models import AnonymousUser, User
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image
from rest_framework import status
from rest_framework.test import APITestCase, APIRequestFactory

from product.models import Product
from product.permissions import IsOwnerOrAdmin, ReadOnlyOrAdmin
from product.validators import MAX_SIZE, validate_file


def make_png_bytes():
    """Return the bytes of a real, valid PNG image."""
    buffer = io.BytesIO()
    Image.new("RGB", (8, 8), (255, 0, 0)).save(buffer, format="PNG")
    return buffer.getvalue()


def make_pdf_bytes():
    """Return the bytes of a minimal but valid PDF file."""
    return b"%PDF-1.4\n1 0 obj<</Type/Catalog>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n"


class XSSProtectionTests(APITestCase):
    """Strict output sanitization (bleach) on user-controlled text."""

    LIST_URL = "/api/products/"

    def test_name_is_sanitized(self):
        payload = {
            "name": "<script>alert('xss')</script>Produk",
            "description": "aman",
            "price": "10.00",
        }
        response = self.client.post(self.LIST_URL, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        stored = Product.objects.get().name
        self.assertNotIn("<script>", stored)
        self.assertNotIn("<", stored)
        self.assertIn("alert", stored)

    def test_description_is_sanitized(self):
        payload = {
            "name": "Produk",
            "description": "<img src=x onerror=alert(1)>",
            "price": "10.00",
        }
        response = self.client.post(self.LIST_URL, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        stored = Product.objects.get().description
        self.assertNotIn("<img", stored)
        self.assertNotIn("<", stored)


class SQLInjectionProtectionTests(APITestCase):
    """The ORM must treat payloads as data, never as executable SQL."""

    LIST_URL = "/api/products/"

    def test_sql_injection_payload_is_stored_as_plain_text(self):
        payload = {
            "name": "Robert'); DROP TABLE product_product;--",
            "description": "1 OR 1=1",
            "price": "5.00",
        }
        response = self.client.post(self.LIST_URL, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        # Table still exists and the row was inserted as a normal string.
        self.assertEqual(Product.objects.count(), 1)
        self.assertIn("DROP TABLE", Product.objects.get().name)

    def test_list_still_works_after_injection_attempt(self):
        Product.objects.create(name="A", description="d", price="1.00")
        self.client.post(
            self.LIST_URL,
            {"name": "x' OR '1'='1", "description": "d", "price": "2.00"},
            format="json",
        )
        response = self.client.get(self.LIST_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total"], 2)


class FileUploadSecurityTests(APITestCase):
    """Strict upload validation: MIME allow-list + size limit."""

    LIST_URL = "/api/products/"

    def setUp(self):
        self._media = tempfile.mkdtemp()
        self._override = override_settings(MEDIA_ROOT=self._media)
        self._override.enable()
        self.addCleanup(self._override.disable)

    def test_disallowed_mime_document_is_rejected(self):
        upload = SimpleUploadedFile(
            "evil.pdf", b"<?php echo 'pwn'; ?>", content_type="application/pdf"
        )
        payload = {
            "name": "n",
            "description": "d",
            "price": "1.00",
            "document": upload,
        }
        response = self.client.post(self.LIST_URL, payload, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Product.objects.count(), 0)

    def test_executable_disguised_as_image_is_rejected(self):
        upload = SimpleUploadedFile(
            "shell.png",
            b"<?php system($_GET['c']); ?>",
            content_type="image/png",
        )
        payload = {
            "name": "n",
            "description": "d",
            "price": "1.00",
            "image": upload,
        }
        response = self.client.post(self.LIST_URL, payload, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Product.objects.count(), 0)

    def test_oversized_file_is_rejected(self):
        big = SimpleUploadedFile(
            "big.pdf",
            b"%PDF-1.4\n" + b"0" * (MAX_SIZE + 1024),
            content_type="application/pdf",
        )
        payload = {
            "name": "n",
            "description": "d",
            "price": "1.00",
            "document": big,
        }
        response = self.client.post(self.LIST_URL, payload, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Product.objects.count(), 0)

    def test_valid_png_image_is_accepted(self):
        upload = SimpleUploadedFile(
            "ok.png", make_png_bytes(), content_type="image/png"
        )
        payload = {
            "name": "n",
            "description": "d",
            "price": "1.00",
            "image": upload,
        }
        response = self.client.post(self.LIST_URL, payload, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Product.objects.count(), 1)

    def test_valid_pdf_document_is_accepted(self):
        upload = SimpleUploadedFile(
            "ok.pdf", make_pdf_bytes(), content_type="application/pdf"
        )
        payload = {
            "name": "n",
            "description": "d",
            "price": "1.00",
            "document": upload,
        }
        response = self.client.post(self.LIST_URL, payload, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Product.objects.count(), 1)


class ValidatorUnitTests(TestCase):
    """Direct unit tests for `product.validators.validate_file`."""

    def test_validate_file_accepts_png(self):
        upload = SimpleUploadedFile(
            "a.png", make_png_bytes(), content_type="image/png"
        )
        self.assertIs(validate_file(upload), upload)

    def test_validate_file_rejects_oversized(self):
        upload = SimpleUploadedFile(
            "a.pdf",
            b"%PDF-1.4\n" + b"0" * (MAX_SIZE + 1),
            content_type="application/pdf",
        )
        with self.assertRaises(ValidationError):
            validate_file(upload)

    def test_validate_file_rejects_bad_mime(self):
        upload = SimpleUploadedFile(
            "a.txt", b"just some plain text", content_type="text/plain"
        )
        with self.assertRaises(ValidationError):
            validate_file(upload)


class PermissionUnitTests(TestCase):
    """Unit tests for the strict permission classes."""

    def setUp(self):
        self.factory = APIRequestFactory()

    def test_safe_methods_allowed_for_anonymous(self):
        request = self.factory.get("/api/products/")
        request.user = AnonymousUser()
        self.assertTrue(ReadOnlyOrAdmin().has_permission(request, None))

    def test_write_blocked_for_anonymous(self):
        request = self.factory.post("/api/products/")
        request.user = AnonymousUser()
        self.assertFalse(ReadOnlyOrAdmin().has_permission(request, None))

    def test_write_allowed_for_staff(self):
        staff = User.objects.create_user("staff", password="pass", is_staff=True)
        request = self.factory.post("/api/products/")
        request.user = staff
        self.assertTrue(ReadOnlyOrAdmin().has_permission(request, None))

    def test_write_blocked_for_non_staff(self):
        user = User.objects.create_user("regular", password="pass")
        request = self.factory.post("/api/products/")
        request.user = user
        self.assertFalse(ReadOnlyOrAdmin().has_permission(request, None))

    def test_object_permission_allows_safe_methods(self):
        request = self.factory.get("/api/products/1/")
        request.user = AnonymousUser()
        self.assertTrue(
            IsOwnerOrAdmin().has_object_permission(request, None, object())
        )

    def test_object_permission_handles_object_without_owner(self):
        request = self.factory.post("/api/products/1/")
        request.user = AnonymousUser()
        # Must not raise AttributeError even though the object has no `owner`.
        self.assertFalse(
            IsOwnerOrAdmin().has_object_permission(request, None, object())
        )

    def test_object_permission_allows_owner(self):
        owner = User.objects.create_user("owner", password="pass")
        request = self.factory.post("/api/products/1/")
        request.user = owner
        obj = SimpleNamespace(owner=owner)
        self.assertTrue(IsOwnerOrAdmin().has_object_permission(request, None, obj))

    def test_object_permission_blocks_non_owner(self):
        owner = User.objects.create_user("owner", password="pass")
        other = User.objects.create_user("other", password="pass")
        request = self.factory.post("/api/products/1/")
        request.user = other
        obj = SimpleNamespace(owner=owner)
        self.assertFalse(IsOwnerOrAdmin().has_object_permission(request, None, obj))
