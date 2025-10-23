import streamlit as st
import pandas as pd
import requests

# --- Page Configuration ---
st.set_page_config(
    page_title="Exchange Rate Calculator",
    page_icon="💱",
    layout="wide"
)

# --- Main Title ---
st.title("💱 Real-time Exchange Rate Calculator")
st.markdown("อ้างอิงข้อมูลล่าสุดจาก [ExchangeRate-API](https://www.exchangerate-api.com/)")
st.markdown("---")

# --- Sidebar for Controls ---
st.sidebar.header("⚙️ Options")

# ====================================
# Exchange Rate + Converter
# ====================================

# --- Exchange Rate Controls in Sidebar ---
st.sidebar.subheader("สกุลเงิน (Currency)")
base = st.sidebar.selectbox("เลือกสกุลเงินหลัก (Base)", ["USD", "THB", "EUR", "JPY", "GBP"], index=0)

@st.cache_data(ttl=900) # Cache for 15 minutes
def get_rates(base_code: str):
    url = f"https://open.er-api.com/v6/latest/{base_code}"
    r = requests.get(url, timeout=20)
    r.raise_for_status() # Will raise an exception for 4xx/5xx errors
    data = r.json()
    if data.get("result") != "success":
        raise RuntimeError(data.get("error-type", "unknown error"))
    return data

try:
    data = get_rates(base)
    rates = data["rates"]

    st.info(f"ข้อมูลล่าสุดเมื่อ: **{data.get('time_last_update_utc', 'N/A')}**")

    # --- Display Key Metrics ---
    col_ex1, col_ex2, col_ex3 = st.columns(3)
    if "THB" in rates and base != "THB":
        col_ex1.metric(f"1 {base}", f"{rates['THB']:,.2f} THB")
    if "USD" in rates and base != "USD":
        col_ex2.metric(f"1 {base}", f"{rates['USD']:,.3f} USD")
    if "EUR" in rates and base != "EUR":
        col_ex3.metric(f"1 {base}", f"{rates['EUR']:,.3f} EUR")

    st.markdown("---")
    
    # --- Converter UI ---
    st.header("🔢 ตัวคำนวณแลกเปลี่ยน")
    c1, c2, c3 = st.columns([1, 2, 2])
    with c1:
        amount = st.number_input("จำนวนเงิน", min_value=0.01, value=100.0, step=1.0)
    
    all_ccy = sorted(rates.keys())
    with c2:
        from_ccy = st.selectbox("จากสกุลเงิน", all_ccy, index=all_ccy.index(base) if base in all_ccy else 0)
    with c3:
        to_ccy = st.selectbox("เป็นสกุลเงิน", all_ccy, index=all_ccy.index("THB") if "THB" in all_ccy else 1)
    
    # Calculation
    amount_in_base = amount if from_ccy == base else amount / float(rates[from_ccy])
    converted = amount_in_base * float(rates[to_ccy])
    
    st.success(f"### {amount:,.2f} {from_ccy}  =  **{converted:,.2f} {to_ccy}**")

    # --- Full Rates Table ---
    with st.expander("ตารางอัตราแลกเปลี่ยนทั้งหมด"):
        df_rates = (
            pd.DataFrame(rates.items(), columns=["Currency", f"Rate (1 {base})"])
              .sort_values("Currency")
              .reset_index(drop=True)
        )
        st.dataframe(df_rates, use_container_width=True, height=500)

except Exception as e:
    st.error(f"เกิดข้อผิดพลาดในการดึงอัตราแลกเปลี่ยน: {e}")
