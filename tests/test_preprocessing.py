from io import BytesIO
import pytest
from PIL import Image
from src.vision.preprocessing import validate_and_open_image,prepare_image,ImageValidationError

def sample():
 b=BytesIO(); Image.new('RGB',(300,300),'red').save(b,format='PNG'); return b.getvalue()
def test_valid_image(): assert validate_and_open_image(sample()).size==(300,300)
def test_prepare_image(): assert prepare_image(validate_and_open_image(sample())).size==(224,224)
def test_invalid_image():
 with pytest.raises(ImageValidationError): validate_and_open_image(b'not an image')
