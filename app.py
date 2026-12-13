import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="VoltWise Energy Audit",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- PRESET DATA ---
PRESETS = {
    "Custom / Empty": [],
    "1 BHK Essential": [
        {"Appliance": "LED Bulbs (x4)", "Room": "Living Room", "Watts": 36, "Hours": 6.0, "Qty": 1, "Standby": False},
        {"Appliance": "Ceiling Fan (x2)", "Room": "Bedroom", "Watts": 150, "Hours": 12.0, "Qty": 1, "Standby": False},
        {"Appliance": "Single Door Fridge", "Room": "Kitchen", "Watts": 120, "Hours": 10.0, "Qty": 1, "Standby": False},
        {"Appliance": "Smartphone Chargers", "Room": "Bedroom", "Watts": 20, "Hours": 3.0, "Qty": 2, "Standby": True},
        {"Appliance": "Wi-Fi Router", "Room": "Living Room", "Watts": 12, "Hours": 24.0, "Qty": 1, "Standby": False},
    ],
    "2 BHK Standard": [
        {"Appliance": "LED Lights (x6)", "Room": "Living Room", "Watts": 54, "Hours": 6.0, "Qty": 1, "Standby": False},
        {"Appliance": "Ceiling Fans (x3)", "Room": "Bedroom", "Watts": 225, "Hours": 12.0, "Qty": 1, "Standby": False},
        {"Appliance": "Double Door Fridge", "Room": "Kitchen", "Watts": 200, "Hours": 10.0, "Qty": 1, "Standby": False},
        {"Appliance": "Smart TV (43-inch)", "Room": "Living Room", "Watts": 80, "Hours": 4.0, "Qty": 1, "Standby": True},
        {"Appliance": "Washing Machine", "Room": "Utility", "Watts": 500, "Hours": 1.0, "Qty": 1, "Standby": True},
        {"Appliance": "Water Geyser", "Room": "Bathroom", "Watts": 2000, "Hours": 0.5, "Qty": 1, "Standby": False},
        {"Appliance": "Wi-Fi Router", "Room": "Living Room", "Watts": 12, "Hours": 24.0, "Qty": 1, "Standby": False},
    ],
    "3 BHK + AC Heavy": [
        {"Appliance": "LED Lights (x10)", "Room": "Living Room", "Watts": 90, "Hours": 7.0, "Qty": 1, "Standby": False},
        {"Appliance": "Ceiling Fans (x4)", "Room": "Bedroom", "Watts": 300, "Hours": 14.0, "Qty": 1, "Standby": False},
        {"Appliance": "Split AC (1.5 Ton)", "Room": "Bedroom", "Watts": 1500, "Hours": 8.0, "Qty": 1, "Standby": True},
        {"Appliance": "Double Door Fridge", "Room": "Kitchen", "Watts": 250, "Hours": 12.0, "Qty": 1, "Standby": False},
        {"Appliance": "Microwave Oven", "Room": "Kitchen", "Watts": 1200, "Hours": 0.5, "Qty": 1, "Standby": True},
        {"Appliance": "Water Geyser (x2)", "Room": "Bathroom", "Watts": 2000, "Hours": 1.0, "Qty": 1, "Standby": False},
        {"Appliance": "Smart TV + Soundbar", "Room": "Living Room", "Watts": 150, "Hours": 5.0, "Qty": 1, "Standby": True},
        {"Appliance": "Desktop PC / Laptop", "Room": "Study", "Watts": 150, "Hours": 8.0, "Qty": 1, "Standby": True},
    ]
}

# --- SESSION STATE INITIALIZATION ---
if "appliances" not in st.session_state:
    st.session_state.appliances = [dict(item) for item in PRESETS["2 BHK Standard"]]

# --- BILLING CALCULATION FUNCTION ---
def calculate_bill(units, gruha_jyothi=False, fixed_charge=110.0):
    if gruha_jyothi and units <= 200:
        return 0.0, 0.0, 0.0
    
    if units <= 100:
        energy_charge = units * 4.75
    elif units <= 200:
        energy_charge = (100 * 4.75) + ((units - 100) * 6.75)
    else:
        energy_charge = (100 * 4.75) + (100 * 6.75) + ((units - 200) * 7.80)
        
    tax = energy_charge * 0.09
    total = energy_charge + fixed_charge + tax
    return energy_charge, tax, total

# --- SIDEBAR: SETTINGS & PRESETS ---
with st.sidebar:
    st.title("⚡ VoltWise Controls")
    st.subheader("1. Quick Home Presets")
    selected_preset = st.selectbox("Load a sample home:", list(PRESETS.keys()), index=2)
    if st.button("Apply Preset", use_container_width=True):
        st.session_state.appliances = [dict(item) for item in PRESETS[selected_preset]]
        st.rerun()

    st.divider()
    st.subheader("2. Tariff & Subsidy")
    gruha_jyothi = st.toggle("Enable Gruha Jyothi (Free up to 200 kWh)", value=False)
    fixed_charge = st.number_input("Monthly Fixed Charges (₹)", min_value=0.0, value=110.0, step=10.0)
    include_phantom = st.checkbox("Include Standby Phantom Load (5W/device)", value=True)

    st.divider()
    st.subheader("3. Add Custom Appliance")
    with st.form("add_appliance_form", clear_on_submit=True):
        name = st.text_input("Appliance Name", placeholder="e.g., Air Fryer")
        room = st.selectbox("Room", ["Living Room", "Bedroom", "Kitchen", "Bathroom", "Study", "Utility"])
        watts = st.number_input("Power Rating (Watts)", min_value=1, max_value=10000, value=100)
        hours = st.slider("Daily Usage (Hours)", 0.0, 24.0, 2.0, 0.5)
        qty = st.number_input("Quantity", min_value=1, max_value=20, value=1)
        standby = st.checkbox("Left plugged in on standby?", value=False)
        
        if st.form_submit_button("➕ Add Appliance", use_container_width=True):
            if name.strip():
                st.session_state.appliances.append({
                    "Appliance": name.strip(),
                    "Room": room,
                    "Watts": watts,
                    "Hours": hours,
                    "Qty": qty,
                    "Standby": standby
                })
                st.rerun()

# --- MAIN HEADER ---
st.title("⚡ VoltWise Energy Audit & Predictor")
st.caption("Smart Home Electricity Consumption Analyzer, Bill Predictor & Solar Sizing Tool")

# --- DATA PROCESSING ---
if not st.session_state.appliances:
    st.warning("No appliances added yet! Use the sidebar to load a preset or add an appliance.")
    st.stop()

df = pd.DataFrame(st.session_state.appliances)
df["Active kWh/Day"] = (df["Watts"] * df["Hours"] * df["Qty"]) / 1000.0
df["Standby Hours"] = df.apply(lambda r: max(0.0, 24.0 - r["Hours"]) if (r["Standby"] and include_phantom) else 0.0, axis=1)
df["Standby kWh/Day"] = (5.0 * df["Standby Hours"] * df["Qty"]) / 1000.0
df["Total kWh/Day"] = df["Active kWh/Day"] + df["Standby kWh/Day"]
df["Monthly kWh"] = df["Total kWh/Day"] * 30

total_daily_kwh = df["Total kWh/Day"].sum()
total_monthly_kwh = df["Monthly kWh"].sum()
total_standby_monthly = (df["Standby kWh/Day"].sum()) * 30
energy_charge, tax_charge, total_bill = calculate_bill(total_monthly_kwh, gruha_jyothi, fixed_charge)

# --- TOP KPI METRICS ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Daily Usage", f"{total_daily_kwh:.2f} kWh")
col2.metric("Monthly Units", f"{total_monthly_kwh:.1f} kWh", delta=f"{total_standby_monthly:.1f} kWh standby", delta_color="inverse")
col3.metric("Estimated Monthly Bill", f"₹{total_bill:,.2f}", delta="Subsidy Applied" if (gruha_jyothi and total_monthly_kwh <= 200) else None)
col4.metric("Annual Cost", f"₹{total_bill * 12:,.0f}")

st.divider()

# --- 5 TABS ---
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Dashboard & Appliance List",
    "💡 Save Money",
    "☀️ Solar & Report",
    "📟 Meter Check",
    "ℹ️ Tariff Slab Guide"
])

# === TAB 1: DASHBOARD & APPLIANCE LIST ===
with tab1:
    c1, c2 = st.columns([1.2, 1])
    with c1:
        st.subheader("Appliance Breakdown")
        edited_df = st.data_editor(
            df[["Appliance", "Room", "Watts", "Hours", "Qty", "Standby", "Monthly kWh"]],
            num_rows="dynamic",
            use_container_width=True,
            key="appliance_editor"
        )
        if st.button("Update Table Changes"):
            st.session_state.appliances = edited_df[["Appliance", "Room", "Watts", "Hours", "Qty", "Standby"]].to_dict("records")
            st.rerun()

    with c2:
        st.subheader("Consumption by Room")
        room_df = df.groupby("Room", as_index=False)["Monthly kWh"].sum()
        fig_pie = px.pie(room_df, names="Room", values="Monthly kWh", hole=0.45, color_discrete_sequence=px.colors.qualitative.Pastel)
        fig_pie.update_layout(margin=dict(t=20, b=20, l=20, r=20), height=320)
        st.plotly_chart(fig_pie, use_container_width=True)

    st.subheader("Top Energy Consumers (Monthly kWh)")
    top_df = df.sort_values("Monthly kWh", ascending=True)
    fig_bar = px.bar(top_df, x="Monthly kWh", y="Appliance", orientation="h", color="Room", text_auto=".1f")
    fig_bar.update_layout(height=350, margin=dict(t=20, b=20))
    st.plotly_chart(fig_bar, use_container_width=True)

# === TAB 2: SAVE MONEY ===
with tab2:
    st.subheader("🎛️ 'What-If' Usage Reduction Simulator")
    reduction_pct = st.slider("Reduce daily appliance usage hours by (%):", 0, 50, 15, 5)
    sim_units = total_monthly_kwh * (1 - reduction_pct / 100.0)
    _, _, sim_bill = calculate_bill(sim_units, gruha_jyothi, fixed_charge)
    monthly_savings = total_bill - sim_bill

    sc1, sc2, sc3 = st.columns(3)
    sc1.metric("New Monthly Units", f"{sim_units:.1f} kWh", delta=f"-{total_monthly_kwh - sim_units:.1f} kWh", delta_color="normal")
    sc2.metric("New Monthly Bill", f"₹{sim_bill:,.2f}")
    sc3.metric("Annual Savings", f"₹{monthly_savings * 12:,.0f}", delta=f"₹{monthly_savings:,.0f}/month")

    st.divider()
    st.subheader("⭐ 5-Star Appliance Upgrade ROI Calculator")
    uc1, uc2 = st.columns(2)
    with uc1:
        old_watts = st.number_input("Old Appliance Wattage (W)", value=1500, step=50)
        new_watts = st.number_input("New 5-Star Appliance Wattage (W)", value=950, step=50)
        upgrade_hours = st.slider("Hours used per day", 1.0, 24.0, 6.0, 0.5)
        upgrade_cost = st.number_input("Upgrade Purchase Cost (₹)", value=35000, step=1000)

    with uc2:
        saved_kwh_month = ((old_watts - new_watts) * upgrade_hours * 30) / 1000.0
        est_rate = 7.80 if total_monthly_kwh > 200 else 6.75
        monthly_roi_savings = max(0.0, saved_kwh_month * est_rate)
        payback_months = (upgrade_cost / monthly_roi_savings) if monthly_roi_savings > 0 else 0

        st.info(f"**Monthly Energy Saved:** {saved_kwh_month:.1f} kWh")

