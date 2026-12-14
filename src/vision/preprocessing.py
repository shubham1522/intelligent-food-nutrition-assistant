from PIL import Image, ImageOps, UnidentifiedImageError
from io import BytesIO
class ImageValidationError(ValueError): pass
ALLOWED={'JPEG','PNG','WEBP'}
def validate_and_open_image(file_or_bytes):
    try:
        raw=file_or_bytes.read() if hasattr(file_or_bytes,'read') else file_or_bytes
        if len(raw)>12*1024*1024: raise ImageValidationError('Image exceeds 12 MB limit.')
        img=Image.open(BytesIO(raw)); img.verify(); img=Image.open(BytesIO(raw)); img=ImageOps.exif_transpose(img).convert('RGB')
        if img.format and img.format.upper() not in ALLOWED: raise ImageValidationError('Use JPG, PNG or WEBP.')
        if img.width<64 or img.height<64: raise ImageValidationError('Image must be at least 64 x 64 pixels.')
        return img
    except ImageValidationError: raise
    except (UnidentifiedImageError,OSError,ValueError) as e: raise ImageValidationError('Invalid or unsupported image file.') from e
def prepare_image(image,size=(224,224)):
    return image.convert('RGB').resize(size)
