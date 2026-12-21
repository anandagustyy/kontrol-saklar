import streamlit as st
import requests
import base64
import os
import time
from datetime import datetime

st.set_page_config(
    page_title="Kontrol Saklar Otomatis Rumah Mama dan Nuel",
    page_icon="💡",
    layout="centered"
)

# URL Firebase Realtime Database sudah tertanam langsung
FIREBASE_URL = "https://saklarotomatis-d42d7-default-rtdb.asia-southeast1.firebasedatabase.app"

def get_background_css():
    for nama_file in ("background.jpg.jpeg", "background.jpg", "background.png", "background.jpeg"):
        if os.path.exists(nama_file):
            ext = nama_file.split(".")[-1].lower()
            mime = "jpeg" if ext in ("jpg", "jpeg") else "png"
            with open(nama_file, "rb") as f:
                encoded = base64.b64encode(f.read()).decode()
            return f"""
            background: linear-gradient(rgba(12, 22, 34, 0.72), rgba(12, 22, 34, 0.80)),
                        url("data:image/{mime};base64,{encoded}") center/cover no-repeat fixed;
            """
    # Fallback jika file gambar belum ditaruh di folder
    return "background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);"

bg_css = get_background_css()

st.markdown(f"""
<style>
.stApp {{
    {bg_css}
    color: #ffffff;
}}
.block-container {{
    background: rgba(15, 23, 36, 0.72);
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 20px;
    padding: 2rem 2rem 2.2rem 2rem;
    margin-top: 2rem;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
}}
h1 {{
    text-align: center;
    font-size: 1.85rem !important;
    font-weight: 700 !important;
    color: #f8fafc !important;
    margin-bottom: 1.2rem !important;
}}
div.stButton > button {{
    width: 100%;
    height: 62px;
    font-weight: 700;
    font-size: 1.15rem;
    border-radius: 12px;
    border: none;
    transition: transform 0.1s ease, filter 0.15s ease;
}}
div.stButton > button:hover {{
    filter: brightness(1.1);
    transform: translateY(-1px);
}}
/* Tombol NYALA (Merah) */
div[data-testid="column"]:nth-of-type(1) div.stButton > button {{
    background: linear-gradient(135deg, #ff3b30, #c0392b);
    color: #ffffff;
    box-shadow: 0 4px 16px rgba(231, 76, 60, 0.45);
}}
/* Tombol MATI (Hitam) */
div[data-testid="column"]:nth-of-type(2) div.stButton > button {{
    background: linear-gradient(135deg, #2c2c2c, #0a0a0a);
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.25);
}}
.indicator-card {{
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 100%;
    min-height: 120px;
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-radius: 16px;
    padding: 12px;
}}
.lamp-on {{
    width: 56px;
    height: 56px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #ff8a80, #e53935 60%, #990000);
    box-shadow: 0 0 18px #ff3b30, 0 0 38px rgba(255, 59, 48, 0.75);
    border: 2px solid #ffb3ad;
    margin-bottom: 10px;
}}
.lamp-off {{
    width: 56px;
    height: 56px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #3a3a3a, #111111 70%, #000000);
    box-shadow: inset 0 2px 8px rgba(0, 0, 0, 0.9);
    border: 2px solid rgba(255, 255, 255, 0.22);
    margin-bottom: 10px;
}}
.lamp-label {{
    font-size: 1rem;
    font-weight: 700;
    letter-spacing: 1.2px;
}}
</style>
""", unsafe_allow_html=True)

st.title("Kontrol Saklar Otomatis Rumah Mama dan Nuel")

if "logs" not in st.session_state:
    st.session_state.logs = []

def ambil_status():
    try:
        r = requests.get(f"{FIREBASE_URL}/saklar/info.json", timeout=5)
        if r.status_code == 200 and r.json():
            status = r.json().get("status", "MATI")
            if status in ("NYALA", "MATI"):
                return status
    except Exception:
        pass
    return "MATI"

def kirim_perintah(cmd_code, label_log):
    try:
        with st.spinner(f"Mengirim perintah {label_log}..."):
            requests.put(f"{FIREBASE_URL}/saklar/cmd.json", json=cmd_code, timeout=5)
            time.sleep(2.8)
            waktu = datetime.now().strftime("%H:%M:%S")
            st.session_state.logs.insert(0, f"[{waktu}] Saklar {label_log}")
    except Exception as e:
        st.error(f"Gagal mengirim ke Firebase: {e}")

status_sekarang = ambil_status()
is_nyala = (status_sekarang == "NYALA")

# Layout: 2 tombol kontrol (NYALA & MATI) + 1 indikator bulat di sampingnya
col_nyala, col_mati, col_indikator = st.columns([1.2, 1.2, 1])

with col_nyala:
    st.write("")
    if st.button("NYALA"):
        kirim_perintah("ON", "NYALA")
        st.rerun()

with col_mati:
    st.write("")
    if st.button("MATI"):
        kirim_perintah("OFF", "MATI")
        st.rerun()

with col_indikator:
    kelas_lampu = "lamp-on" if is_nyala else "lamp-off"
    warna_teks = "#ff6b6b" if is_nyala else "#cbd5e1"
    teks_status = "NYALA" if is_nyala else "MATI"
    st.markdown(f"""
    <div class="indicator-card">
        <div class="{kelas_lampu}"></div>
        <div class="lamp-label" style="color: {warna_teks};">{teks_status}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

if st.session_state.logs:
    st.caption("Riwayat Terakhir:")
    st.code("\n".join(st.session_state.logs[:5]), language="text")
