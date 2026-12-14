from src.nutrition.engine import NutritionEngine

def test_portion_scaling():
 e=NutritionEngine(); x=e.calculate('idli',200); assert x and x['calories_kcal']==292.0
