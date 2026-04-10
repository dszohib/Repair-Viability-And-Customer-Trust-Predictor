import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="iPhone Repair Viability", layout="wide")
st.title("📱 iPhone Repair Viability & Risk Predictor")

@st.cache_data
def load_data():
    df = pd.read_csv('iphone_repairs.csv')
    # Compute net profit (same as notebook)
    df['expected_loss'] = df['warning_shown'] * df['repair_revenue'] * 0.5 + df['function_loss'] * df['repair_revenue'] * 0.8
    df['net_profit'] = df['repair_revenue'] - df['repair_cost'] - df['expected_loss']
    return df

df = load_data()

st.sidebar.header("Repair Details")
model = st.sidebar.selectbox("iPhone Model", df['model'].unique())
repair = st.sidebar.selectbox("Repair Type", df['repair_type'].unique())
source = st.sidebar.selectbox("Part Source", df['part_source'].unique())
ios = st.sidebar.slider("iOS Version", 14.0, 17.0, 16.5, 0.1)

# Simple risk estimation (heuristic)
model_risk = {'iPhone X':0.4, 'iPhone XS':0.5, 'iPhone XR':0.4, 'iPhone 11':0.6,
              'iPhone 12':0.7, 'iPhone 13':0.8, 'iPhone 14':0.9,
              'iPhone SE 2020':0.5, 'iPhone SE 2022':0.7}
repair_risk = {'Screen replacement':0.7, 'Battery replacement':0.5, 'Home button':0.9,
               'Earpiece speaker':0.3, 'Rear camera':0.4, 'Lightning port':0.2,
               'Face ID sensor':0.95, 'Logic board':0.8}
source_factor = {'Genuine used':0.8, 'Aftermarket':1.0, 'Original donor':0.3}
ios_factor = 1 + (ios - 16) * 0.2

risk = model_risk.get(model, 0.5) * repair_risk.get(repair, 0.5) * source_factor.get(source, 0.8) * ios_factor
risk = min(risk, 1.0)

st.subheader("Risk Assessment")
col1, col2 = st.columns(2)
col1.metric("Predicted Warning Probability", f"{risk:.1%}")
if risk > 0.6:
    col2.error("⚠️ High risk – consider declining or explaining to customer")
elif risk > 0.3:
    col2.warning("⚠️ Medium risk – manage expectations")
else:
    col2.success("✅ Low risk – proceed")

# Profitability table
st.subheader("Profitability by Repair Type")
profit_by_repair = df.groupby('repair_type')['net_profit'].mean().reset_index()
fig = px.bar(profit_by_repair, x='repair_type', y='net_profit', title='Avg Net Profit per Repair')
st.plotly_chart(fig)

# Optional: show warning rate by repair type
st.subheader("Warning Rate by Repair Type")
warning_rate = df.groupby('repair_type')['warning_shown'].mean().reset_index()
fig2 = px.bar(warning_rate, x='repair_type', y='warning_shown', title='Probability of "Unknown Part" Warning')
st.plotly_chart(fig2)