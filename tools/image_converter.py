import io
from PIL import Image

try:
    from pillow_heif import register_heif_opener
    register_heif_opener()  # enables reading HEIC/HEIF photos from iPhones
    HEIC_SUPPORTED = True
except ImportError:
    HEIC_SUPPORTED = False

# output format key -> (Pillow format name, MIME type, file extension)
OUTPUT_FORMATS = {
    "jpg": ("JPEG", "image/jpeg", "jpg"),
    "png": ("PNG", "image/png", "png"),
    "webp": ("WEBP", "image/webp", "webp"),
    "bmp": ("BMP", "image/bmp", "bmp"),
    "gif": ("GIF", "image/gif", "gif"),
}

INPUT_EXTENSIONS = {"jpg", "jpeg", "png", "webp", "bmp", "gif", "tif", "tiff", "heic", "heif"}


class ImageConversionError(Exception):
    pass


def convert_image(file_storage, target_format, quality=85):
    """Convert an uploaded image to target_format. Returns (bytes, mimetype, extension)."""
    if target_format not in OUTPUT_FORMATS:
        raise ImageConversionError(f"Unsupported output format: {target_format}")

    pil_format, mimetype, extension = OUTPUT_FORMATS[target_format]

    try:
        image = Image.open(file_storage.stream)
        image.load()
    except Exception:
        raise ImageConversionError("This file could not be read as an image.")

    # JPEG and BMP have no transparency, so flatten transparent areas onto white
    if pil_format in ("JPEG", "BMP") and image.mode in ("RGBA", "LA", "P"):
        image = image.convert("RGBA")
        background = Image.new("RGB", image.size, (255, 255, 255))
        background.paste(image, mask=image.split()[-1])
        image = background
    elif pil_format == "JPEG" and image.mode != "RGB":
        image = image.convert("RGB")

    output = io.BytesIO()
    save_options = {}
    if pil_format in ("JPEG", "WEBP"):
        save_options["quality"] = quality
    if pil_format == "JPEG":
        save_options["optimize"] = True

    image.save(output, format=pil_format, **save_options)
    output.seek(0)
    return output, mimetype, extension
