import magic
from django.core.exceptions import ValidationError

ALLOWED_MIME = [
    'image/jpeg',
    'image/png',
    'application/pdf'
]

MAX_SIZE = 5 * 1024 * 1024

def validate_file(file):
    if file.size > MAX_SIZE:
        raise ValidationError("File too large")

    header = file.read(2048)
    file.seek(0)

    mime = magic.from_buffer(header, mime=True)

    if mime not in ALLOWED_MIME:
        raise ValidationError("Invalid file type")
    return file