import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="VoltWise Energy Audit", page_icon="⚡", layout="centered")

st.title("⚡ VoltWise: Smart Energy & Solar Predictor")
st.caption("Tap your home size or add appliances to forecast bills, subsidies & solar savings.")

APPLIANCES = {
    "Custom Appliance": 100,
    "1.5 Ton Split AC (3-Star)": 1600,
    "1.5 Ton Inverter AC (5-Star)": 1100,
    "Storage Geyser / Water Heater": 2000,
    "Refrigerator (250L Old)": 220,
    "Refrigerator (250L 5-Star)": 110,
    "Ceiling Fan (Standard)": 75,
    "Ceiling Fan (BLDC Energy Saver)": 28,
    "LED TV (43-inch)": 85,
    "Washing Machine": 500,
    "Desktop PC / Gaming Setup": 250,
    "Laptop Charger": 65,
    "Wi-Fi Router (24x7)": 12,
    "LED Bulbs (Pack of 5)": 45,
}

if "devices" not in st.session_state:
    st.session_state.devices = []

def calculate_bill(units, apply_subsidy=False):
    fixed_charge = 110.0
    if apply_subsidy and units <= 200:
        return 0.0, 0.0, fixed_charge
    if units <= 100:
        energy_cost = units * 4.75
    elif units <= 200:
        energy_cost = (100 * 4.75) + (units - 100) * 6.50
    else:
        energy_cost = (100 * 4.75) + (100 * 6.50) + (units - 200) * 8.00
    tax = energy_cost * 0.09
    total = energy_cost + fixed_charge + tax
    return round(total, 2), round(energy_cost, 2), round(tax + fixed_charge, 2)

tab1, tab2, tab3, tab4 = st.tabs(["🏠 Home Setup", "📊 Bill & Charts", "💡 Save Money", "☀️ Solar & Report"])

with tab1:
    st.subheader("⚡ 1-Tap Quick Home Setup")
    st.caption("Tap your home type to auto-fill common appliances instantly:")
    q1, q2, q3 = st.columns(3)
    if q1.button("🏠 1 BHK", use_container_width=True):
        st.session_state.devices = [
            {"Room": "Living Room", "Appliance": "Ceiling Fan (Standard)", "Watts": 75, "Qty": 2, "Hours/Day": 10.0, "Active kWh": 45.0, "Phantom kWh": 0.0, "Total kWh": 45.0},
            {"Room": "Kitchen", "Appliance": "Refrigerator (250L 5-Star)", "Watts": 110, "Qty": 1, "Hours/Day": 12.0, "Active kWh": 39.6, "Phantom kWh": 1.98, "Total kWh": 41.58},
            {"Room": "Living Room", "Appliance": "LED Bulbs (Pack of 5)", "Watts": 45, "Qty": 1, "Hours/Day": 6.0, "Active kWh": 8.1, "Phantom kWh": 0.0, "Total kWh": 8.1},
            {"Room": "Living Room", "Appliance": "LED TV (43-inch)", "Watts": 85, "Qty": 1, "Hours/Day": 4.0, "Active kWh": 10.2, "Phantom kWh": 2.55, "Total kWh": 12.75},
        ]
        st.rerun()

    if q2.button("🏡 2 BHK", use_container_width=True):
        st.session_state.devices = [
            {"Room": "Bedroom", "Appliance": "1.5 Ton Inverter AC (5-Star)", "Watts": 1100, "Qty": 1, "Hours/Day": 5.0, "Active kWh": 165.0, "Phantom kWh": 0.0, "Total kWh": 165.0},
            {"Room": "Kitchen", "Appliance": "Refrigerator (250L 5-Star)", "Watts": 110, "Qty": 1, "Hours/Day": 12.0, "Active kWh": 39.6, "Phantom kWh": 1.98, "Total kWh": 41.58},
            {"Room": "Bathroom", "Appliance": "Storage Geyser / Water Heater", "Watts": 2000, "Qty": 1, "Hours/Day": 0.5, "Active kWh": 30.0, "Phantom kWh": 0.0, "Total kWh": 30.0},
            {"Room": "Living Room", "Appliance": "Ceiling Fan (Standard)", "Watts": 75, "Qty": 3, "Hours/Day": 10.0, "Active kWh": 67.5, "Phantom kWh": 0.0, "Total kWh": 67.5},
            {"Room": "Living Room", "Appliance": "LED TV (43-inch)", "Watts": 85, "Qty": 1, "Hours/Day": 4.0, "Active kWh": 10.2, "Phantom kWh": 2.55, "Total kWh": 12.75},
        ]
        st.rerun()

    if q3.button("🏢 3 BHK + AC", use_container_width=True):
        st.session_state.devices = [
            {"Room": "Bedroom", "Appliance": "1.5 Ton Split AC (3-Star)", "Watts": 1600, "Qty": 2, "Hours/Day": 6.0, "Active kWh": 576.0, "Phantom kWh": 0.0, "Total kWh": 576.0},
            {"Room": "Kitchen", "Appliance": "Refrigerator (250L Old)", "Watts": 220, "Qty": 1, "Hours/Day": 12.0, "Active kWh": 79.2, "Phantom kWh": 3.96, "Total kWh": 83.16},
            {"Room": "Bathroom", "Appliance": "Storage Geyser / Water Heater", "Watts": 2000, "Qty": 2, "Hours/Day": 0.5, "Active kWh": 60.0, "Phantom kWh": 0.0, "Total kWh": 60.0},
            {"Room": "Living Room", "Appliance": "Ceiling Fan (Standard)", "Watts": 75, "Qty": 4, "Hours/Day": 10.0, "Active kWh": 90.0, "Phantom kWh": 0.0, "Total kWh": 90.0},
            {"Room": "Kitchen", "Appliance": "Washing Machine", "Watts": 500, "Qty": 1, "Hours/Day": 1.0, "Active kWh": 15.0, "Phantom kWh": 0.0, "Total kWh": 15.0},
        ]
        st.rerun()

    st.divider()
    with st.expander("➕ Or Add / Customize Individual Appliances", expanded=False):
        room = st.selectbox("Room Location", ["Living Room", "Bedroom", "Kitchen", "Bathroom", "Study / Office"])
        preset = st.selectbox("Select Appliance", list(APPLIANCES.keys()))
        name = st.text_input("Custom Label", value=preset if preset != "Custom Appliance" else "My Device")
        c1, c2 = st.columns(2)
        watts = c1.number_input("Power Rating (Watts)", min_value=1, value=APPLIANCES[preset])
        qty = c2.number_input("Quantity", min_value=1, value=1)
        hours = st.slider("Active Usage (Hours/Day)", 0.5, 24.0, 4.0, 0.5)
        standby = st.checkbox("Stays plugged in on standby? (Adds phantom load)")
        if st.button("➕ Add to Home Audit", type="primary", use_container_width=True):
            active_kwh = (watts * qty * hours * 30) / 1000
            standby_hours = max(0, 24 - hours)
            phantom_kwh = ((watts * 0.05) * qty * standby_hours * 30) / 1000 if standby else 0.0
            total_device_kwh = round(active_kwh + phantom_kwh, 2)
            st.session_state.devices.append({
                "Room": room, "Appliance": name, "Watts": watts, "Qty": qty,
                "Hours/Day": hours, "Active kWh": round(active_kwh, 2),
                "Phantom kWh": round(phantom_kwh, 2), "Total kWh": total_device_kwh
            })
            st.success(f"Added {name} ({total_device_kwh} kWh/month)")

    if st.session_state.devices:
        st.write("### Current Home Setup")
        df_preview = pd.DataFrame(st.session_state.devices)
        st.dataframe(df_preview[["Room", "Appliance", "Qty", "Hours/Day", "Total kWh"]], use_container_width=True, hide_index=True)
        if st.button("🗑️ Clear All Appliances", use_container_width=True):
            st.session_state.devices = []
            st.rerun()

with tab2:
    if not st.session_state.devices:
        st.info("👈 Tap **1 BHK**, **2 BHK**, or **3 BHK** in the first tab to see your bill instantly.")
    else:
        df = pd.DataFrame(st.session_state.devices)
        total_kwh = df["Total kWh"].sum()
        phantom_total = df["Phantom kWh"].sum()
        subsidy_on = st.toggle("Apply 200-Unit Free Subsidy Scheme (Gruha Jyothi)", value=True)
        total_bill, energy_cost, taxes = calculate_bill(total_kwh, subsidy_on)
        m1, m2, m3 = st.columns(3)
        m1.metric("Monthly Energy", f"{total_kwh:.1f} kWh")
        m2.metric("Estimated Bill", f"₹{total_bill:,.0f}")
        m3.metric("Standby Waste", f"{phantom_total:.1f} kWh")
        if subsidy_on and total_kwh > 200:
            st.warning(f"⚠️ You crossed the 200-unit free limit by **{total_kwh - 200:.1f} kWh**, so full slab charges apply.")
        elif subsidy_on and total_kwh <= 200:
            st.success("✅ Under 200 units! Your bill is **₹0** under the free electricity subsidy.")
        fig_pie = px.pie(df, values="Total kWh", names="Appliance", hole=0.45, title="Where Your Electricity Goes")
        st.plotly_chart(fig_pie, use_container_width=True)
        room_df = df.groupby("Room", as_index=False)["Total kWh"].sum()
        fig_bar = px.bar(room_df, x="Room", y="Total kWh", color="Room", title="Room-by-Room Usage (kWh)")
        st.plotly_chart(fig_bar, use_container_width=True)

with tab3:
    if not st.session_state.devices:
        st.info("👈 Select your home size in the first tab to see how much money you can save.")
    else:
        df = pd.DataFrame(st.session_state.devices)
        total_kwh = df["Total kWh"].sum()
        base_bill, _, _ = calculate_bill(total_kwh, False)
        st.subheader("1️⃣ Cut Daily Usage & Save")
        cut_pct = st.slider("Reduce daily usage across all appliances (%)", 5, 50, 15, 5)
        new_kwh = total_kwh * (1 - cut_pct / 100)
        new_bill, _, _ = calculate_bill(new_kwh, False)
        saved_monthly = base_bill - new_bill
        c1, c2 = st.columns(2)
        c1.metric("New Monthly Bill", f"₹{new_bill:,.0f}", f"-₹{saved_monthly:,.0f}", delta_color="inverse")
        c2.metric("Yearly Savings", f"₹{saved_monthly * 12:,.0f}")
        st.divider()
        st.subheader("2️⃣ 5-Star Appliance Upgrade ROI")
        st.caption("Check how fast a new 5-Star appliance pays for itself:")
        old_w = st.number_input("Old Appliance Wattage (W)", value=1600)
        new_w = st.number_input("New 5-Star Appliance Wattage (W)", value=1050)
        use_hrs = st.slider("Daily Usage of this Appliance (Hours)", 1.0, 24.0, 6.0)
        upgrade_cost = st.number_input("Cost of New Appliance (₹)", value=35000, step=1000)
        kwh_saved_month = ((old_w - new_w) * use_hrs * 30) / 1000
        rupees_saved_month = max(0, kwh_saved_month * 7.5)
        payback_months = (upgrade_cost / rupees_saved_month) if rupees_saved_month > 0 else 0
        u1, u2 = st.columns(2)
        u1.metric("Monthly Savings", f"₹{rupees_saved_month:,.0f} ({kwh_saved_month:.1f} kWh)")
        u2.metric("Payback Time", f"{payback_months:.1f} Months" if payback_months > 0 else "N/A")

with tab4:
    if not st.session_state.devices:
        st.info("👈 Select your home size in the first tab to check solar savings and download your report.")
    else:
        df = pd.DataFrame(st.session_state.devices)
        total_kwh = df["Total kWh"].sum()
        base_bill, _, _ = calculate_bill(total_kwh, False)
        st.subheader("☀️ Rooftop Solar Recommendation")
                rec_kw = max(1.0, round(total_kwh / 120, 1))
        est_solar_cost = rec_kw * 55000
        solar_payback_yrs = round(est_solar_cost / (base_bill * 12), 1) if base_bill > 0 else 0
        s1, s2, s3 = st.columns(3)
        s1.metric("Recommended Solar", f"{rec_kw} kW")
        s2.metric("Est. Setup Cost", f"₹{est_solar_cost:,.0f}")
        s3.metric("Payback Period", f"{solar_payback_yrs} Yrs")
        co2_kg = total_kwh * 0.82
        trees_needed = max(1, round(co2_kg / 1.8))
        st.info(f"🌍 **Environmental Impact:** Your monthly usage emits **{co2_kg:.1f} kg of CO₂**, which requires **{trees_needed} mature trees** to absorb each month.")
        st.divider()
        st.subheader("📥 Download Project Report")
        report_text = "VOLTWISE HOUSEHOLD ENERGY AUDIT REPORT\n" + f"Total Monthly Consumption: {total_kwh:.2f} kWh\n" + f"Estimated Standard Bill: Rs. {base_bill:,.2f}\n" + f"Recommended Solar System: {rec_kw} kW\n" + f"Monthly Carbon Footprint: {co2_kg:.2f} kg CO2\n\n" + df.to_string(index=False)
        d1, d2 = st.columns(2)
        d1.download_button("📄 Download Audit (.TXT)", report_text, "VoltWise_Audit_Report.txt", use_container_width=True)
        d2.download_button("📊 Download Data (.CSV)", df.to_csv(index=False), "VoltWise_Data.csv", use_container_width=True)

        
