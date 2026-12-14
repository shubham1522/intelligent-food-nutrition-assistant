from fastapi import APIRouter, UploadFile, File, HTTPException
from src.vision.preprocessing import validate_and_open_image,ImageValidationError
from src.vision.classifier import classifier
from src.vision.detector import detector
from src.nutrition.engine import nutrition
router=APIRouter()
@router.post('/recognize')
async def recognize(file:UploadFile=File(...)):
    try: image=validate_and_open_image(await file.read())
    except ImageValidationError as e: raise HTTPException(400,str(e))
    if not classifier.ready: raise HTTPException(503,'Food classifier is not trained. See README Phase 2.')
    return {'predictions':classifier.predict(image),'detector':detector.detect(image)}
@router.get('/nutrition/{food}')
def get_nutrition(food:str,grams:float=100):
    if grams<=0 or grams>3000: raise HTTPException(400,'Serving size must be between 1 and 3000 grams.')
    result=nutrition.calculate(food,grams)
    if result is None: raise HTTPException(404,'Food not found in local nutrition database.')
    return result
