from io import BytesIO

from django.core.files.base import ContentFile
from django.core.files.uploadedfile import UploadedFile
from PIL import Image, ImageOps


def clean_photo(photo):
    if not isinstance(photo, UploadedFile):
        return photo

    image = Image.open(photo)
    image = ImageOps.exif_transpose(image)
    image.thumbnail((1600, 1600))
    image = image.convert('RGB')

    buffer = BytesIO()
    image.save(buffer, format='JPEG', quality=85)
    name = photo.name.rsplit('.', 1)[0] + '.jpg'
    return ContentFile(buffer.getvalue(), name=name)
