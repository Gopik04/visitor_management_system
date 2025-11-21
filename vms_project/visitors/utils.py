# visitors/utils.py
import base64
import imghdr
import uuid
from django.core.files.base import ContentFile
from django.core import signing
from django.conf import settings

# Token helpers
TOKEN_SALT = getattr(settings, 'VMS_TOKEN_SALT', 'vms-approve-salt')
TOKEN_MAX_AGE = getattr(settings, 'VMS_TOKEN_MAX_AGE', 60 * 60 * 24)  # seconds, e.g. 1 day

def make_approval_token(data: dict) -> str:
    """
    Create a signed token for approval links.
    Data should be JSON-serializable (e.g. {'visit': str(uuid)}).
    """
    return signing.dumps(data, salt=TOKEN_SALT)

def load_approval_token(token: str, max_age: int = None) -> dict:
    max_age = max_age or TOKEN_MAX_AGE
    return signing.loads(token, salt=TOKEN_SALT, max_age=max_age)


def _save_photo_from_dataurl(dataurl, name_prefix='img'):
    """
    Accepts a data URL (data:image/png;base64,....) and returns a tuple
    (filename, ContentFile) suitable for saving into a Django FileField:
        filename, content = _save_photo_from_dataurl(dataurl, 'visitor')
        instance.photo.save(filename, content, save=False)

    If the dataurl is invalid this raises ValueError.
    """
    if not dataurl or not isinstance(dataurl, str):
        raise ValueError("Expected dataurl string")

    if not dataurl.startswith('data:'):
        raise ValueError("Invalid dataurl (missing data: prefix)")

    # split header and base64 data
    try:
        header, b64data = dataurl.split(',', 1)
    except ValueError:
        raise ValueError("Malformed dataurl")

    # header example: data:image/png;base64
    # get mime type extension if possible
    mime_part = header.split(';')[0]  # "data:image/png"
    if '/' in mime_part:
        ext = mime_part.split('/')[1]
    else:
        ext = ''

    # decode base64
    try:
        binary = base64.b64decode(b64data)
    except Exception as e:
        raise ValueError("Base64 decode failed") from e

    # try to detect image type if ext is not present
    if not ext:
        detected = imghdr.what(None, h=binary)
        ext = detected or 'png'

    # sanitize ext and build filename
    ext = ext.lower().replace('jpeg', 'jpg')
    filename = f"{name_prefix}_{uuid.uuid4().hex}.{ext}"

    # Create Django ContentFile
    content = ContentFile(binary, name=filename)
    return filename, content
