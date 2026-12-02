# Django REST API CRUD (Secure Upload)

Contoh REST API CRUD menggunakan:

-   Django
-   Django REST Framework
-   MySQL
-   Upload Image & PDF aman (anti webshell)
-   Pagination manual
-   Proteksi dasar: RCE, LFI, XSS, SQLi
-   Konfigurasi pakai `.env`
-   Arsitektur **MVC** dengan **Controller** berbasis **OOP** (inheritance)
-   **Unit test** CRUD Product + test keamanan (security)

------------------------------------------------------------------------

## Arsitektur (MVC + OOP)

Project ini memisahkan kode menjadi tiga lapisan:

 | Lapisan        | Peran                                      | Lokasi               |
 | -------------- | ------------------------------------------ | -------------------- |
 | **Model**      | Struktur data & akses database             | `product/models.py`  |
 | **Controller** | Logika request/response (OOP, inheritable) | `product/controllers/` |
 | **Route**      | Pemetaan URL → Controller                  | `product/routes/`    |

Controller memakai konsep **OOP inheritance**:

-   `BaseController` — operasi dasar (`get_queryset`, `get_object`).
-   `ListCreateController(BaseController)` — `GET` (list + pagination) & `POST`.
-   `DetailController(BaseController)` — `GET` / `PUT` / `DELETE`.

Menambah resource baru cukup membuat subclass yang mendeklarasikan
`model` dan `serializer_class`, tanpa menulis ulang logika CRUD.

> **Catatan:** Logic & perilaku fitur **tidak berubah** dari versi sebelumnya
> (list + pagination, create, detail, update, delete). Hanya struktur file
> yang dirapikan mengikuti MVC, ditambah unit test + hardening keamanan.

------------------------------------------------------------------------

## Struktur Project

    project/
    │
    ├── core/
    │   ├── settings.py           # Konfigurasi utama (.env)
    │   ├── settings_test.py      # Settings khusus test (SQLite in-memory)
    │   ├── db_backends/          # Backend MySQL kustom (8.0 & 8.4+)
    │   │   └── mysql/base.py
    │   ├── urls.py
    │   └── ...
    ├── product/
    │   ├── models.py             # MODEL   (struktur & akses data)
    │   ├── controllers/          # CONTROLLER (logika request/response, OOP)
    │   │   ├── base_controller.py
    │   │   └── product_controller.py
    │   ├── routes/               # ROUTE   (URL → Controller)
    │   │   └── product_routes.py
    │   ├── serializers.py        # Serializer DRF
    │   ├── validators.py         # Validasi upload (MIME + ukuran)
    │   ├── permissions.py        # Permission class
    │   ├── tests/                # UNIT TEST
    │   │   ├── test_models.py
    │   │   ├── test_crud_api.py
    │   │   └── test_security.py
    │   ├── urls.py               # Shim → product.routes
    │   ├── views.py              # Shim → product.controllers (kompatibilitas)
    │   ├── admin.py
    │   └── ...
    ├── media/
    ├── manage.py
    └── .env

> `product/views.py` & `product/urls.py` tetap ada sebagai *shim* agar import
> lama (mis. `from product.views import ProductListCreateAPIView`) tidak rusak.
> Implementasi sebenarnya ada di `product/controllers/` dan `product/routes/`.

------------------------------------------------------------------------

## Requirements

``` bash
pip install django djangorestframework mysqlclient python-dotenv pillow python-magic bleach
```

> Butuh `libmagic` (paket sistem) untuk `python-magic`:
> `sudo apt install libmagic1`

------------------------------------------------------------------------

## Setup Virtual Environment

``` bash
python -m venv venv
source venv/bin/activate
```

Pastikan VSCode menggunakan interpreter: `venv/bin/python`

------------------------------------------------------------------------

## Konfigurasi `.env`

Buat file `.env`:

``` env
DEBUG=True
SECRET_KEY=GENERATE_SENDIRI

DB_NAME=product_db
DB_USER=root
DB_PASSWORD=
DB_HOST=127.0.0.1
DB_PORT=3306

ALLOWED_HOSTS=127.0.0.1,localhost
PORT=8000
```

Generate SECRET_KEY:

``` bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

------------------------------------------------------------------------

## Setup Database

``` sql
CREATE DATABASE product_db;
```

> **Mendukung MySQL 8.0 & 8.4+.** Django 6.x sebenarnya hanya mendukung
> MySQL 8.4+, sehingga pada MySQL 8.0 memunculkan error
> `NotSupportedError: MySQL 8.4 or later is required`. Project ini memakai
> backend kustom `core.db_backends.mysql` yang menurunkan batas minimum ke
> **8.0**, jadi kode yang sama berjalan di MySQL 8.0 maupun 8.4+
> (tidak ada perubahan schema/perilaku — fitur lain tetap sama).

------------------------------------------------------------------------

## Migrasi

``` bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

------------------------------------------------------------------------

## Menjalankan Server

``` bash
python manage.py runserver
```

Buka:

    http://127.0.0.1:8000/api/products/

------------------------------------------------------------------------

## Endpoint API

 | Method  | Endpoint             | Deskripsi          | Nama Route            |
 | --------| ---------------------| -------------------| ----------------------|
 | GET     | /api/products/       | List + Pagination  | `product-list-create` |
 | POST    | /api/products/       | Create Product     | `product-list-create` |
 | GET     | /api/products/{id}/  | Detail             | `product-detail`      |
 | PUT     | /api/products/{id}/  | Update             | `product-detail`      |
 | DELETE  | /api/products/{id}/  | Delete             | `product-detail`      |

Pagination:

    /api/products/?page=2

------------------------------------------------------------------------

## Upload File

Gunakan `form-data`:

 | Field     | Tipe      |
 | ----------| --------- |
 | image     | jpg/png   |
 | document  | pdf       |

------------------------------------------------------------------------

## Menjalankan Unit Test

Unit test memakai settings khusus (`core/settings_test.py`) yang otomatis
memakai **SQLite in-memory**, sehingga:

-   Tidak butuh server MySQL.
-   Tidak menyentuh database asli.
-   Bisa dijalankan di mana saja (CI, lokal, mesin baru).

``` bash
python manage.py test product --settings=core.settings_test
```

Contoh hasil:

    Ran 36 tests in 0.12s
    OK

Cakupan test:

 | File               | Cakupan                                                          |
 | ------------------ | ---------------------------------------------------------------- |
 | `test_models.py`   | `__str__`, ordering, pembuatan record                            |
 | `test_crud_api.py` | CREATE / LIST (+pagination) / DETAIL / UPDATE / DELETE           |
 |                    | termasuk validasi 400 (payload salah) & 404 (data tidak ada)     |
 | `test_security.py` | XSS (bleach), SQL Injection (ORM), upload MIME/size, permission  |

------------------------------------------------------------------------

## Keamanan

 | Serangan          |   Proteksi                                |
 | ----------------- |------------------------------------------|
 | SQL Injection     |   Django ORM (query ter-parameterisasi)   |
 | XSS               |   `bleach.clean()` pada input text        |
 | RCE Upload        |   Validasi MIME via `python-magic`        |
 | Webshell Rename   |   Cek header/magic bytes file             |
 | File Oversize     |   Limit ukuran maksimal (5 MB)            |
 | LFI               |   `MEDIA` terisolasi                      |
 | Clickjacking      |   `X_FRAME_OPTIONS = 'DENY'`              |
 | Content Sniffing  |   `SECURE_CONTENT_TYPE_NOSNIFF`           |
 | Referrer Leak     |   `SECURE_REFERRER_POLICY`                |
 | Cookie Theft      |   `SESSION_COOKIE_HTTPONLY`, `CSRF_...`   |
 | HTTPS/HSTS        |   Aktif otomatis saat `DEBUG=False`       |

**Hardening tambahan:**

-   MIME allow-list ketat: hanya `image/jpeg`, `image/png`, `application/pdf`.
-   Header file asli dibaca (bukan ekstensi/nama dari client).
-   Permission class tersedia di `product/permissions.py`:
    -   `ReadOnlyOrAdmin` — baca bebas, tulis hanya **staff**.
    -   `IsOwnerOrAdmin` — akses objek untuk **staff/owner**, aman terhadap
        objek tanpa atribut `owner`.

> Catatan: controller saat ini berjalan dengan policy default (public).
> Untuk mengaktifkan pembatasan tulis, tambahkan
> `permission_classes = [ReadOnlyOrAdmin]` pada controller yang diinginkan.

------------------------------------------------------------------------

## Konsep CRUD (MVC OOP)

CRUD dipisah menjadi tiga lapisan:

-   **Route** (`product/routes/product_routes.py`) — hanya memetakan URL.
-   **Controller** (`product/controllers/`) — class OOP berisi `get`, `post`,
    `put`, `delete`.
-   **Model** (`product/models.py`) — sumber data.

Untuk menambah resource baru, cukup:

``` python
from .base_controller import ListCreateController, DetailController


class MyListCreateController(ListCreateController):
    model = MyModel
    serializer_class = MySerializer


class MyDetailController(DetailController):
    model = MyModel
    serializer_class = MySerializer
```

Lalu daftarkan di file route.

------------------------------------------------------------------------

## Catatan

-   Jangan ubah SECRET_KEY saat project berjalan.
-   Gunakan interpreter dari venv.
-   Jalankan test dengan `--settings=core.settings_test` agar tidak
    bergantung pada MySQL.