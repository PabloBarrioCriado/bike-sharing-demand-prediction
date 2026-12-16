import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
import datetime

# =================================================================
# 1. PAGE CONFIGURATION & CSS HACKS
# =================================================================
st.set_page_config(page_title="Urban Mobility AI", page_icon="🚲", layout="wide", initial_sidebar_state="expanded")

# Título principal estilizado
st.title("🚲 Urban Mobility Predictor")
st.markdown("*Smart Bike-Sharing: Predictive Analytics for Fleet Optimization and User Experience*")

# =================================================================
# 2. MODEL LOADING
# =================================================================
@st.cache_resource
def load_model():
    directorio_actual = os.path.dirname(os.path.abspath(__file__))
    ruta_modelo = os.path.join(directorio_actual, '../models/rf_campeon_bike_sharing.pkl')
    return joblib.load(ruta_modelo)

modelo = load_model()

# =================================================================
# 3. UI LAYOUT: SIDEBAR FOR CONTROLS
# =================================================================
with st.sidebar:
    st.header("Simulation Parameters")
    st.markdown("Adjust conditions to forecast demand.")
    
    st.divider()
    
    st.subheader("📅 Date & Time")
    fecha = st.date_input("Select a Date", datetime.date.today())
    hr = st.slider("Hour of the Day", 0, 23, 12, format="%d:00")
    is_holiday = st.checkbox("Is it a Public Holiday?")
    
    st.divider()
    
    st.subheader("⛅ Weather Conditions")
    clima_desc = [
        "Clear / Few clouds", 
        "Misty / Cloudy", 
        "Light Snow / Light Rain", 
        "Heavy Rain / Thunderstorm"
    ]
    weathersit_text = st.selectbox("Weather Situation", clima_desc)
    
    temp_real = st.slider("Temperature (°C)", min_value=-10, max_value=41, value=20)
    hum_real = st.slider("Humidity (%)", min_value=0, max_value=100, value=50)
    windspeed_real = st.slider("Windspeed (km/h)", min_value=0, max_value=67, value=15)

    # El botón de predecir lo ponemos abajo del todo en la barra lateral
    st.divider()
    predict_button = st.button("Run Forecast Model", use_container_width=True, type="primary")

# =================================================================
# 4. BACKEND LOGIC & MAIN DASHBOARD
# =================================================================

# Área principal (se muestra por defecto antes de predecir)
if not predict_button:
    st.info("👈 Set your parameters in the sidebar and click **Run Forecast Model** to generate predictions.")
    st.image("https://images.unsplash.com/photo-1485965120184-e220f721d03e?q=80&w=2070&auto=format&fit=crop", 
             caption="Optimizing urban mobility through data.", use_container_width=True)

# Cuando se pulsa el botón
if predict_button:
    
    # --- TRANSLATING REAL WORLD TO MODEL FEATURES ---
    yr = 1 
    mnth = fecha.month
    weekday = fecha.isoweekday() % 7 
    
    if is_holiday:
        day_type = "Holiday"
    elif weekday in [0, 6]:
        day_type = "Weekend"
    else:
        day_type = "Working Day"
        
    if 0 <= hr <= 6:
        time_of_day = "Night"
    elif hr in [7, 8, 9, 17, 18, 19]:
        time_of_day = "Peak"
    else:
        time_of_day = "Off-Peak"
        
    weathersit = clima_desc.index(weathersit_text) + 1
    
    temp = max(0.0, temp_real / 41.0)
    hum = hum_real / 100.0
    windspeed = windspeed_real / 67.0
    
    input_dict = {
        'yr': [yr], 'mnth': [mnth], 'hr': [hr], 'weekday': [weekday],
        'weathersit': [weathersit], 'temp': [temp], 'hum': [hum],
        'windspeed': [windspeed], 'time_of_day': [time_of_day], 'day_type': [day_type]
    }
    
    input_df = pd.DataFrame(input_dict)
    
    prediccion = modelo.predict(input_df)[0]
    prediccion_redondeada = max(0, int(round(prediccion)))
    
    # --- DASHBOARD RESULTS AREA ---
    st.subheader("Demand Forecast Results")
    
    
    col_metric, col_action = st.columns([1, 2])
    
    with col_metric:
        st.metric(label="Predicted Bike Rentals", value=f"{prediccion_redondeada} 🚲")
        
    with col_action:
        
        if prediccion_redondeada > 500:
            st.error("🔥 **CRITICAL CAPACITY:** Logistics Alert")
            st.write("Ensure maximum availability in central city hubs. Repositioning trucks should be active.")
        elif prediccion_redondeada < 100:
            st.info("❄️ **LOW UTILIZATION:** Maintenance Window")
            st.write("Optimal time to pull units from the street and send broken bikes to the shop.")
        else:
            st.success("✅ **STABLE DEMAND:** Normal Operations")
            st.write("System operating within standard capacity limits. No special actions required.")

    
    with st.expander("View Model Internal Insights (For Analysts)"):
        trad_dia = {"Working Day": "Working Day", "Weekend": "Weekend", "Holiday": "Public Holiday"}
        trad_hora = {"Peak": "Rush Hours", "Off-Peak": "Regular Hours", "Night": "Nighttime"}
        
        st.markdown(f"""
        - **Model Algorithm:** Optimized Random Forest Regressor
        - **Time Segment:** System parsed this as **{trad_hora[time_of_day]}**
        - **Calendar Segment:** System parsed this as **{trad_dia[day_type]}**
        - **Weather Normalized Values:** Temp: {temp:.2f} | Hum: {hum:.2f} | Wind: {windspeed:.2f}
        """)