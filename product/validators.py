import magic
from django.core.exceptions import ValidationError

# Strict MIME allow-list: no executables or scripts can ever be accepted.
ALLOWED_MIME = [
    'image/jpeg',
    'image/png',
    'application/pdf',
]

MAX_SIZE = 5 * 1024 * 1024


def validate_file(file):
    """Validate an uploaded file by true content (magic bytes) and size.

    Uses ``libmagic`` to sniff the real MIME type from the file header
    instead of trusting the client-supplied name/extension, then enforces
    a size limit and a strict MIME allow-list.
    """
    if file.size > MAX_SIZE:
        raise ValidationError("File too large")

    header = file.read(2048)
    file.seek(0)

    mime = magic.from_buffer(header, mime=True)

    if mime not in ALLOWED_MIME:
        raise ValidationError("Invalid file type")
    return file