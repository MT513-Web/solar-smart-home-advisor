import streamlit as st
import pandas as pd
from rag_advisor import ask_solar_advisor

st.set_page_config(
    page_title="Solar Smart Home Advisor",
    page_icon="☀️",
    layout="wide"
)

# --- Sidebar: House Info & Editable Assumptions ---
with st.sidebar:
    st.header("1. House Info")
    city = st.selectbox("City", ["Karachi", "Lahore", "Islamabad", "Multan", "Other"])
    supply_type = st.radio("Supply Type", ["Single-Phase (230V)", "Three-Phase (400V)"])
    backup_hours = st.number_input("Backup Hours Needed", min_value=1, max_value=24, value=8)

    st.divider()
    with st.expander("Assumptions (Editable)"):
        peak_sun_hours = st.number_input("Peak Sun Hours (hrs/day)", value=5.0, step=0.1)
        system_eff = st.number_input("System Efficiency", value=0.75, step=0.05)
        dod = st.number_input("Battery DoD", value=0.90, step=0.05)
        rt_eff = st.number_input("Round-Trip Efficiency", value=0.90, step=0.05)

    st.divider()
    st.caption("Team Flying Angels C12 • PakAngels Cohort 12")

# --- Header ---
st.markdown(
    """
    <div style="
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 55%, rgba(245, 158, 11, 0.25) 100%);
        border: 1px solid rgba(245, 158, 11, 0.35);
        border-radius: 16px;
        padding: 28px 32px;
        margin-bottom: 24px;
    ">
        <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 8px;">
            <span style="font-size: 2.2rem;">☀️</span>
            <h1 style="margin: 0; color: #F8FAFC; font-size: 2.1rem; font-weight: 700; letter-spacing: -0.5px;">
                Solar Smart Home Advisor
            </h1>
        </div>
        <p style="margin: 0; color: #CBD5E1; font-size: 1.05rem;">
            Calculate your home's connected load, PV size, inverter size, and battery capacity with AI-powered guidance.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab1, tab2, tab3 = st.tabs(["📋 Appliances", "📊 Results", "🤖 AI Advisor"])

# --- Tab 1: Editable Appliance Table ---
with tab1:
    st.subheader("2. Home Appliances List")
    st.caption("Use rated electrical input watts from the nameplate (not AC cooling tons/BTU). Mark Critical for backup sizing.")

    default_data = pd.DataFrame([
        {"Appliance": "Inverter AC", "Qty": 2, "Watts": 1200, "Hours/day": 8.0, "Duty Factor": 0.6, "Critical": False},
        {"Appliance": "Refrigerator", "Qty": 1, "Watts": 150, "Hours/day": 24.0, "Duty Factor": 0.4, "Critical": True},
        {"Appliance": "Ceiling Fan", "Qty": 5, "Watts": 75, "Hours/day": 10.0, "Duty Factor": 1.0, "Critical": True},
        {"Appliance": "LED Light", "Qty": 10, "Watts": 12, "Hours/day": 6.0, "Duty Factor": 1.0, "Critical": True},
    ])

    edited_df = st.data_editor(
        default_data,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "Qty": st.column_config.NumberColumn(min_value=0, step=1),
            "Watts": st.column_config.NumberColumn("Rated Watts (W)", min_value=0, step=10),
            "Hours/day": st.column_config.NumberColumn(min_value=0.0, max_value=24.0, step=0.5),
            "Duty Factor": st.column_config.NumberColumn(min_value=0.1, max_value=1.0, step=0.1),
            "Critical": st.column_config.CheckboxColumn("Critical (Backup)"),
        },
    )

    if st.button("Calculate Solar Plan", type="primary"):
        df = edited_df.copy()
        df["Load (W)"] = df["Qty"] * df["Watts"]
        df["Energy (kWh/day)"] = (df["Qty"] * df["Watts"] * df["Hours/day"] * df["Duty Factor"]) / 1000

        connected_load_w = df["Load (W)"].sum()
        connected_load_kw = connected_load_w / 1000
        daily_kwh = df["Energy (kWh/day)"].sum()
        monthly_kwh = daily_kwh * 30

        pv_kwp = daily_kwh / (peak_sun_hours * system_eff) if (peak_sun_hours * system_eff) > 0 else 0
        critical_load_w = df[df["Critical"] == True]["Load (W)"].sum()
        critical_load_kw = critical_load_w / 1000

        usable_backup_kwh = critical_load_kw * backup_hours
        battery_kwh = usable_backup_kwh / (dod * rt_eff) if (dod * rt_eff) > 0 else 0
        inverter_kw = max(critical_load_kw * 1.25, 1.0)  # 25% surge margin

        st.session_state["results"] = {
            "df": df,
            "connected_load_w": connected_load_w,
            "connected_load_kw": connected_load_kw,
            "daily_kwh": daily_kwh,
            "monthly_kwh": monthly_kwh,
            "pv_kwp": pv_kwp,
            "critical_load_kw": critical_load_kw,
            "usable_backup_kwh": usable_backup_kwh,
            "battery_kwh": battery_kwh,
            "inverter_kw": inverter_kw,
        }
        st.session_state["solar_context"] = (
            f"City: {city}, Supply: {supply_type}, Backup Hours: {backup_hours} hrs. "
            f"Connected Load: {connected_load_w:.0f} W ({connected_load_kw:.2f} kW), "
            f"Daily Energy: {daily_kwh:.2f} kWh/day, Monthly Energy: {monthly_kwh:.1f} kWh/month, "
            f"PV Size: {pv_kwp:.2f} kWp, Critical Load: {critical_load_kw:.2f} kW, "
            f"Usable Backup: {usable_backup_kwh:.2f} kWh, Nominal Battery: {battery_kwh:.2f} kWh, "
            f"Recommended Inverter: {inverter_kw:.2f} kW."
        )
        st.success("Calculations complete! Switch to the **Results** tab to view your plan.")

# --- Tab 2: Deterministic Results ---
with tab2:
    st.subheader("3. Sizing Results")
    if "results" not in st.session_state:
        st.info("Please add your appliances and click **Calculate Solar Plan** in the Appliances tab.")
    else:
        r = st.session_state["results"]

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Connected Load", f"{r['connected_load_kw']:.2f} kW", f"{r['connected_load_w']:.0f} W")
        m2.metric("Daily Energy", f"{r['daily_kwh']:.2f} kWh", f"{r['monthly_kwh']:.1f} kWh/mo")
        m3.metric("PV Size", f"{r['pv_kwp']:.2f} kWp")
        m4.metric("Inverter Size", f"{r['inverter_kw']:.2f} kW")

        b1, b2, b3 = st.columns(3)
        b1.metric("Critical Load", f"{r['critical_load_kw']:.2f} kW")
        b2.metric("Usable Backup Energy", f"{r['usable_backup_kwh']:.2f} kWh")
        b3.metric("Nominal Battery Size", f"{r['battery_kwh']:.2f} kWh")

        st.divider()
        st.markdown("#### Energy Breakdown by Appliance (kWh/day)")
        chart_df = r["df"][["Appliance", "Energy (kWh/day)"]].set_index("Appliance")
        st.bar_chart(chart_df)

        st.warning(
            "These are preliminary estimates based on your inputs and editable assumptions. "
            "Final design requires site measurements and qualified engineering review."
        )

# --- Tab 3: RAG AI Advisor ---
with tab3:
    st.subheader("4. AI Solar Advisor (RAG)")
    st.write("The AI explains your calculated results and offers practical guidance—it never alters the calculated numbers.")

    if "solar_context" in st.session_state:
        st.caption(f"Current Plan: {st.session_state['solar_context']}")

    user_q = st.text_input("Ask a question (e.g., What warnings should I know for my inverter and battery?):")
    if st.button("Get Advice", type="primary"):
        if user_q.strip():
            with st.spinner("Thinking..."):
                context = st.session_state.get("solar_context", "")
                answer = ask_solar_advisor(user_q, context)
            st.markdown("### Advisor's Guidance")
            st.write(answer)
        else:
            st.warning("Please enter a question first.")