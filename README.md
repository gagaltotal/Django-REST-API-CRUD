# Django REST API CRUD (Secure Upload)

Contoh REST API CRUD menggunakan:

-   Django
-   Django REST Framework
-   MySQL
-   Upload Image & PDF aman (anti webshell)
-   Pagination manual
-   Proteksi dasar: RCE, LFI, XSS, SQLi
-   Konfigurasi pakai `.env`
-   CRUD manual pakai `APIView`

------------------------------------------------------------------------

## Struktur Project

    project/
    │
    ├── core/
    │   ├── settings.py
    │   ├── urls.py
    │   └── ...
    ├── product/
    │   ├── models.py
    │   ├── views.py
    │   ├── serializers.py
    │   ├── validators.py
    │   └── ...
    ├── media/
    ├── manage.py
    └── .env

------------------------------------------------------------------------

## Requirements

``` bash
pip install django djangorestframework mysqlclient python-dotenv pillow python-magic bleach
```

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

 | Method  | Endpoint             | Deskripsi          |
 | --------| ---------------------| -------------------|
 | GET     | /api/products/       | List + Pagination  |
 | POST    | /api/products/       | Create Product     |
 | GET     | /api/products/{id}/  | Detail             |
 | PUT     | /api/products/{id}/  | Update             |
 | DELETE  | /api/products/{id}/  | Delete             |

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

## Keamanan

 | Serangan         |   Proteksi                   |
 | ---------------- |------------------------------|
 | SQL Injection    |   Django ORM                 |
 | XSS              |  bleach.clean()              |
 | RCE Upload       |  Validasi MIME python-magic  |
 | Webshell Rename  |  Cek header file             |
 | LFI              |  MEDIA terisolasi            |
 | Clickjacking     |  X_FRAME_OPTIONS             |
 | Content Sniffing |  SECURE_CONTENT_TYPE_NOSNIFF |

------------------------------------------------------------------------

## Konsep CRUD Manual

CRUD ditulis di `product/views.py` menggunakan:

-   APIView
-   get, post, put, delete

------------------------------------------------------------------------

## Catatan

-   Jangan ubah SECRET_KEY saat project berjalan
-   Gunakan interpreter dari venv