
import pandas as pd
from config.settings import settings, project_path


class NutritionEngine:

    def __init__(self):
        csv_path = project_path(settings.nutrition_csv)
        self.data = pd.read_csv(csv_path)
        self.data["food"] = self.data["food"].astype(str).str.lower()
        self.df = self.data

    def search(self, food):
        food = food.lower().strip()

        matches = self.data[self.data["food"] == food]

        if matches.empty:
            return None

        return matches.iloc[0].to_dict()

    def calculate(self, food, grams):
        row = self.search(food)

        if row is None:
            return None

        factor = float(grams) / 100

        return {
            "food": row["food"],
            "serving_g": float(grams),
            "calories_kcal": round(float(row["calories_kcal"]) * factor, 1),
            "protein_g": round(float(row["protein_g"]) * factor, 1),
            "carbs_g": round(float(row["carbs_g"]) * factor, 1),
            "fat_g": round(float(row["fat_g"]) * factor, 1),
            "basis": "Approximate values per 100 g; actual recipe varies."
        }


nutrition = NutritionEngine()
