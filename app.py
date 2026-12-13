import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
from helpers import PRESETS, calculate_bill

st.set_page_config(page_title="VoltWise Energy Audit", page_icon="⚡", layout="wide")

if "appliances" not in st.session_state:
    st.session_state.appliances = [dict(item) for item in PRESETS["2 BHK Standard"]]

with st.sidebar:
    st.title("⚡ VoltWise Controls")
    selected_preset = st.selectbox("1. Load Home Preset:", list(PRESETS.keys()), index=2)
    if st.button("Apply Preset", use_container_width=True):
        st.session_state.appliances = [dict(item) for item in PRESETS[selected_preset]]
        st.rerun()
    st.divider()
    gruha_jyothi = st.toggle("2. Gruha Jyothi (Free <= 200 kWh)", value=False)
    fixed_charge = st.number_input("Fixed Charges (₹)", min_value=0.0, value=110.0, step=10.0)
    include_phantom = st.checkbox("Include Standby Load (5W)", value=True)
    st.divider()
    with st.form("add_form", clear_on_submit=True):
        st.subheader("3. Add Appliance")
        name = st.text_input("Name", placeholder="e.g., Air Fryer")
        room = st.selectbox("Room", ["Living Room", "Bedroom", "Kitchen", "Bathroom", "Study", "Utility"])
        watts = st.number_input("Watts", min_value=1, max_value=10000, value=100)
        hours = st.slider("Hours/Day", 0.0, 24.0, 2.0, 0.5)
        qty = st.number_input("Qty", min_value=1, max_value=20, value=1)
        standby = st.checkbox("Standby mode?", value=False)
        if st.form_submit_button("➕ Add", use_container_width=True) and name.strip():
            st.session_state.appliances.append({"Appliance": name.strip(), "Room": room, "Watts": watts, "Hours": hours, "Qty": qty, "Standby": standby})
            st.rerun()

st.title("⚡ VoltWise Energy Audit & Predictor")
if not st.session_state.appliances:
    st.warning("Add an appliance or load a preset from the sidebar.")
    st.stop()

df = pd.DataFrame(st.session_state.appliances)
df["Active kWh/Day"] = (df["Watts"] * df["Hours"] * df["Qty"]) / 1000.0
df["Standby kWh/Day"] = df.apply(lambda r: (5.0 * max(0.0, 24.0 - r["Hours"]) * r["Qty"]) / 1000.0 if (r["Standby"] and include_phantom) else 0.0, axis=1)
df["Monthly kWh"] = (df["Active kWh/Day"] + df["Standby kWh/Day"]) * 30

total_daily_kwh = df["Monthly kWh"].sum() / 30.0
total_monthly_kwh = df["Monthly kWh"].sum()
total_standby_monthly = df["Standby kWh/Day"].sum() * 30
_, _, total_bill = calculate_bill(total_monthly_kwh, gruha_jyothi, fixed_charge)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Daily Usage", f"{total_daily_kwh:.2f} kWh")
c2.metric("Monthly Units", f"{total_monthly_kwh:.1f} kWh", delta=f"{total_standby_monthly:.1f} kWh standby", delta_color="inverse")
c3.metric("Monthly Bill", f"₹{total_bill:,.2f}", delta="Subsidy Applied" if (gruha_jyothi and total_monthly_kwh <= 200) else None)
c4.metric("Annual Cost", f"₹{total_bill * 12:,.0f}")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Dashboard", "💡 Save Money", "☀️ Solar & Report", "📟 Meter Check", "ℹ️ Tariff Guide"])

with tab1:
    col_a, col_b = st.columns([1.2, 1])
    with col_a:
        edited = st.data_editor(df[["Appliance", "Room", "Watts", "Hours", "Qty", "Standby", "Monthly kWh"]], num_rows="dynamic", use_container_width=True)
        if st.button("Save Table Edits"):
            st.session_state.appliances = edited[["Appliance", "Room", "Watts", "Hours", "Qty", "Standby"]].to_dict("records")
            st.rerun()
    with col_b:
        st.plotly_chart(px.pie(df.groupby("Room", as_index=False)["Monthly kWh"].sum(), names="Room", values="Monthly kWh", hole=0.45, title="By Room"), use_container_width=True)
    st.plotly_chart(px.bar(df.sort_values("Monthly kWh"), x="Monthly kWh", y="Appliance", orientation="h", color="Room", text_auto=".1f", title="Top Consumers"), use_container_width=True)

with tab2:
    st.subheader("🎛️ What-If Reduction Simulator")
    pct = st.slider("Reduce usage hours by (%):", 0, 50, 15, 5)
    sim_units = total_monthly_kwh * (1 - pct / 100.0)
    _, _, sim_bill = calculate_bill(sim_units, gruha_jyothi, fixed_charge)
    m1, m2, m3 = st.columns(3)
    m1.metric("New Units", f"{sim_units:.1f} kWh", f"-{total_monthly_kwh - sim_units:.1f} kWh")
    m2.metric("New Bill", f"₹{sim_bill:,.2f}")
    m3.metric("Annual Savings", f"₹{(total_bill - sim_bill)*12:,.0f}")
    st.divider()
    st.subheader("⭐ 5-Star Upgrade ROI Calculator")
    u1, u2 = st.columns(2)
    old_w = u1.number_input("Old Watts", value=1500, step=50)
    new_w = u1.number_input("New 5-Star Watts", value=950, step=50)
    u_hrs = u2.slider("Hours/Day", 1.0, 24.0, 6.0, 0.5)
    u_cost = u2.number_input("Upgrade Cost (₹)", value=35000, step=1000)
    saved_m = ((old_w - new_w) * u_hrs * 30) / 1000.0
    sav_rs = max(0.0, saved_m * (7.80 if total_monthly_kwh > 200 else 6.75))
    st.success(f"Saves {saved_m:.1f} kWh/month (₹{sav_rs:,.0f}/month) | Payback: {(u_cost/sav_rs if sav_rs>0 else 0):.1f} months")
    st.divider()
    st.subheader("🧠 Smart Action Plan")
    top_app = df.sort_values("Monthly kWh", ascending=False).iloc[0]
    st.write(f"1. **Top Load ({top_app['Appliance']}):** Uses {top_app['Monthly kWh']:.1f} kWh/mo. Cutting 1 hr/day saves {(top_app['Watts']*30)/1000:.1f} kWh/mo.")
    if total_standby_monthly > 5:
        st.write(f"2. **Standby Power:** Costs {total_standby_monthly:.1f} kWh/mo. Switch off plugs at night.")
    if 180 <= total_monthly_kwh <= 230 and gruha_jyothi:
        st.write("3. **Gruha Jyothi Alert:** Trim a few units to stay under 200 kWh for a ₹0 bill.")

with tab3:
    st.subheader("☀️ Rooftop Solar Sizing")
    kw = max(1.0, round(total_monthly_kwh / 120.0, 1))
    cost = kw * 55000
    ann_sav = min(total_bill * 12, kw * 120 * 12 * 7.0)
    co2 = (kw * 120 * 12 * 0.82) / 1000.0
    s1, s2, s3, s4 = st.columns(4)
    s1.metric("System Size", f"{kw} kW")
    s2.metric("Net Cost", f"₹{cost:,.0f}")
    s3.metric("Payback", f"{(cost/ann_sav if ann_sav>0 else 0):.1f} Yrs")
    s4.metric("CO₂ Offset", f"{co2:.2f} T/yr", f"~{int(co2*45)} Trees")
    st.divider()
    txt = f"VOLTWISE REPORT ({datetime.now().strftime('%Y-%m-%d')})\nMonthly: {total_monthly_kwh:.1f} kWh | Bill: Rs.{total_bill:,.2f} | Solar: {kw} kW\n\n" + df[['Appliance', 'Room', 'Watts', 'Hours', 'Monthly kWh']].to_string(index=False)
    d1, d2 = st.columns(2)
    d1.download_button("📄 Download .TXT", txt, "VoltWise_Report.txt", use_container_width=True)
    d2.download_button("📊 Download .CSV", df.to_csv(index=False), "VoltWise_Data.csv", "text/csv", use_container_width=True)

with tab4:
    st.subheader("📟 Live Meter Check")
    m_prev = st.number_input("Previous Reading (kWh)", 0.0, value=1200.0)
    m_curr = st.number_input("Current Reading (kWh)", 0.0, value=1265.0)
    m_days = st.number_input("Days Elapsed", 1, 60, 7)
    if m_curr >= m_prev:
        proj_30 = ((m_curr - m_prev) / m_days) * 30
        _, _, proj_bill = calculate_bill(proj_30, gruha_jyothi, fixed_charge)
        r1, r2 = st.columns(2)
        r1.metric("Projected 30-Day Units", f"{proj_30:.1f} kWh")
        r2.metric("Projected 30-Day Bill", f"₹{proj_bill:,.2f}")
    else:
        st.error("Current reading must be >= previous reading.")

with tab5:
    st.subheader("ℹ️ Tariff Slab Guide")
    st.write("- **0–100 Units:** ₹4.75/kWh | **101–200 Units:** ₹6.75/kWh | **>200 Units:** ₹7.80/kWh")
    st.write("- **Fixed Charge:** ₹110/month | **Tax:** 9% | **Gruha Jyothi:** ₹0 bill if <= 200 units.")
