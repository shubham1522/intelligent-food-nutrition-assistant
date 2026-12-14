from fastapi import FastAPI
from backend.routes import auth, food, meals
from config.settings import settings
app=FastAPI(title=settings.app_name,version='1.0.0',description='Food recognition and nutrition estimation API')
app.include_router(auth.router,prefix='/api/auth',tags=['Authentication'])
app.include_router(food.router,prefix='/api/food',tags=['Food recognition'])
app.include_router(meals.router,prefix='/api/meals',tags=['Meals'])
@app.get('/health')
def health(): return {'status':'ok','application':settings.app_name}
