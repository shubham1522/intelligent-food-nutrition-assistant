def daily_energy_target(profile):
    try:
        age=float(profile['age']); height=float(profile['height_cm']); weight=float(profile['weight_kg'])
        sex=profile.get('sex','unspecified'); activity=float(profile.get('activity_factor',1.2))
        bmr=10*weight+6.25*height-5*age+(5 if sex=='male' else -161 if sex=='female' else -78)
        return round(bmr*activity)
    except (KeyError,ValueError,TypeError): return None
def suggestions(totals,goal=None):
    tips=[]
    if totals.get('protein_g',0)<30: tips.append('Consider adding a protein-rich food such as dal, eggs, paneer, tofu or yogurt.')
    if totals.get('fiber_g',0)<10: tips.append('Add vegetables, fruit, beans or whole grains for more fibre.')
    if not tips: tips.append('Good progress. Keep meals varied and stay hydrated.')
    if goal: tips.append(f'Your estimated daily energy target is {goal} kcal. Treat this as a general estimate, not medical advice.')
    return tips
