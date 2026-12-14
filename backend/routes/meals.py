from fastapi import APIRouter,HTTPException
from pydantic import BaseModel
from datetime import datetime,timezone
from src.database.store import store
from src.auth.security import decode_token
from src.nutrition.engine import nutrition
router=APIRouter()
class MealIn(BaseModel): token:str; food:str; grams:float; meal_type:str='Meal'
@router.post('/')
def add_meal(data:MealIn):
    email=decode_token(data.token)
    if not email: raise HTTPException(401,'Invalid or expired token.')
    if not 1<=data.grams<=3000: raise HTTPException(400,'Serving size must be 1–3000 grams.')
    values=nutrition.calculate(data.food,data.grams)
    if not values: raise HTTPException(404,'Food not found.')
    meal={'email':email,'meal_type':data.meal_type,'created_at':datetime.now(timezone.utc).isoformat(),**values}
    store.save_meal(meal); return meal
@router.get('/')
def list_meals(token:str):
    email=decode_token(token)
    if not email: raise HTTPException(401,'Invalid or expired token.')
    return store.meals_for(email)
