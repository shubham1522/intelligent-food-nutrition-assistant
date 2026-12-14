import streamlit as st
from PIL import Image
from datetime import date
from src.vision.preprocessing import validate_and_open_image,ImageValidationError
from src.vision.classifier import classifier
from src.vision.detector import detector
from src.nutrition.engine import nutrition
from src.database.store import store
from src.personalization.recommendations import daily_energy_target,suggestions

st.set_page_config(page_title='Food & Nutrition Assistant',page_icon='🥗',layout='wide')
st.title('🥗 Intelligent Food Recognition & Nutrition Assistant')
st.caption('Indian + international food · Computer vision · Nutrition estimates · Meal tracking')
st.info('Food recognition requires trained weights. Until then, you can explore the nutrition database and log foods manually.')
with st.sidebar:
    st.header('Your profile')
    email=st.text_input('Email for local meal history',value=st.session_state.get('email','demo@example.com'))
    st.session_state.email=email.strip().lower()
    age=st.number_input('Age',min_value=13,max_value=100,value=22)
    sex=st.selectbox('Sex used for energy estimate',['unspecified','female','male'])
    weight=st.number_input('Weight (kg)',min_value=25.0,max_value=300.0,value=65.0)
    height=st.number_input('Height (cm)',min_value=100.0,max_value=230.0,value=170.0)
    activity=st.selectbox('Activity level',[('Sedentary',1.2),('Light',1.375),('Moderate',1.55),('High',1.725)],format_func=lambda x:x[0])[1]
    target=daily_energy_target({'age':age,'sex':sex,'weight_kg':weight,'height_cm':height,'activity_factor':activity})
    st.metric('Estimated daily energy target',f'{target:,} kcal' if target else '—')
    st.caption('General estimate only; not a medical or dietetic prescription.')

tab1,tab2,tab3,tab4=st.tabs(['Recognize food','Log a meal','Daily dashboard','About'])
with tab1:
    up=st.file_uploader('Upload a food photo',type=['jpg','jpeg','png','webp'])
    if up:
        try:
            image=validate_and_open_image(up.getvalue()); st.image(image,caption='Uploaded image',use_container_width=True)
            if classifier.ready:
                preds=classifier.predict(image)
                st.subheader('Model predictions')
                for p in preds: st.write(f"**{p['food'].replace('_',' ').title()}** — {p['confidence']*100:.1f}%")
                det=detector.detect(image)
                if det['available']: st.write('Detected items:',det['detections'])
                else: st.caption(det['message'])
            else:
                st.warning('No trained food classifier weights found. Train it using the commands in README.md (Phase 2).')
        except ImageValidationError as e: st.error(str(e))
with tab2:
    foods=sorted(nutrition.df.food.unique().tolist()) if not nutrition.df.empty else []
    if foods:
        food=st.selectbox('Food',foods); grams=st.number_input('Serving size (grams)',min_value=1,max_value=3000,value=150); meal_type=st.selectbox('Meal type',['Breakfast','Lunch','Dinner','Snack'])
        calc=nutrition.calculate(food,grams)
        if calc:
            c1,c2,c3,c4=st.columns(4); c1.metric('Calories',f"{calc['calories_kcal']} kcal"); c2.metric('Protein',f"{calc['protein_g']} g"); c3.metric('Carbs',f"{calc['carbs_g']} g"); c4.metric('Fat',f"{calc['fat_g']} g")
            if st.button('Save meal',type='primary'):
                from datetime import datetime,timezone
                store.save_meal({'email':st.session_state.email,'meal_type':meal_type,'created_at':datetime.now(timezone.utc).isoformat(),**calc}); st.success('Meal saved.')
    else: st.error('Nutrition CSV is missing or empty.')
with tab3:
    meals=store.meals_for(st.session_state.email)
    today=date.today().isoformat(); todays=[m for m in meals if str(m.get('created_at','')).startswith(today)]
    totals={k:sum(float(m.get(k,0)) for m in todays) for k in ['calories_kcal','protein_g','carbs_g','fat_g']}
    a,b,c,d=st.columns(4); a.metric('Calories',f"{totals['calories_kcal']:.0f} kcal",f"Target {target} kcal"); b.metric('Protein',f"{totals['protein_g']:.1f} g"); c.metric('Carbs',f"{totals['carbs_g']:.1f} g"); d.metric('Fat',f"{totals['fat_g']:.1f} g")
    st.subheader('Suggestions');
    for tip in suggestions({'protein_g':totals['protein_g']},target): st.write('• '+tip)
    st.subheader('Recent meals'); st.dataframe(meals[:30],use_container_width=True) if meals else st.caption('No meals logged yet.')
with tab4:
    st.write('**Storage backend:**',store.backend)
    st.write('**Food classifier:**','Ready' if classifier.ready else 'Not trained')
    st.write('**Multi-food detector:**','Ready' if detector.ready else 'Custom weights not installed')
    st.markdown('Nutrition values are estimates and vary with ingredients, recipes and preparation. This application is for general wellness education, not diagnosis or treatment.')
