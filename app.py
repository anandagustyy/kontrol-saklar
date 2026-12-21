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
PASSWORD_AKSES = "rumahmamanuel"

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
    return "background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);"

bg_css = get_background_css()

st.markdown(f"""
<style>
.stApp {{
    {bg_css}
    color: #ffffff;
}}
.block-container {{
    background: rgba(15, 23, 36, 0.82);
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 20px;
    padding: 1.5rem 1.2rem 2rem 1.2rem;
    margin-top: 1.2rem;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
}}
h1 {{
    text-align: center;
    font-size: 1.5rem !important;
    font-weight: 700 !important;
    color: #f8fafc !important;
    margin-bottom: 1.2rem !important;
}}
/* Indikator Bulat */
.indicator-card {{
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 120px;
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: 16px;
    padding: 14px;
    margin-top: 6px;
}}
.lamp-on {{
    width: 60px;
    height: 60px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #ff8a80, #e53935 60%, #990000);
    box-shadow: 0 0 20px #ff3b30, 0 0 40px rgba(255, 59, 48, 0.85);
    border: 2px solid #ffb3ad;
    margin-bottom: 10px;
}}
.lamp-off {{
    width: 60px;
    height: 60px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #3a3a3a, #111111 70%, #000000);
    box-shadow: inset 0 2px 8px rgba(0, 0, 0, 0.9);
    border: 2px solid rgba(255, 255, 255, 0.28);
    margin-bottom: 10px;
}}
.lamp-label {{
    font-size: 1.05rem;
    font-weight: 800;
    letter-spacing: 1.5px;
}}
/* Tombol besar & mudah disentuh di HP */
div.stButton > button, div.stFormSubmitButton > button {{
    width: 100%;
    min-height: 60px;
    font-size: 1.1rem;
    font-weight: 700;
    border-radius: 12px;
}}
/* Tombol ON / NYALA (Background Merah, Teks Putih) */
div.stButton > button[kind="primary"], div.stFormSubmitButton > button {{
    background-color: #e53935 !important;
    color: #ffffff !important;
    border: none !important;
}}
/* Tombol OFF / MATI (Background Hitam, Teks Putih) */
div.stButton > button[kind="secondary"] {{
    background-color: #111111 !important;
    color: #ffffff !important;
    border: 1.5px solid #555555 !important;
}}
/* Pastikan teks di dalam tombol selalu putih terang */
div.stButton > button p, div.stFormSubmitButton > button p {{
    color: #ffffff !important;
    font-weight: 700 !important;
}}
/* Styling label input password */
.stTextInput label p {{
    color: #f8fafc !important;
    font-weight: 600 !important;
}}
</style>
""", unsafe_allow_html=True)

# --- FITUR PASSWORD (TAMPILAN FULL SEBELUM MASUK DASHBOARD) ---
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.markdown("<div style='height: 6vh;'></div>", unsafe_allow_html=True)
    st.markdown(
        "<h1 style='margin-bottom: 1.5rem;'>🔒 Masukkan kata sandi untuk mengakses saklar otomatis ini</h1>",
        unsafe_allow_html=True
    )
    with st.form("form_login"):
        pwd = st.text_input("Kata Sandi", type="password", placeholder="Ketik kata sandi di sini...")
        submit = st.form_submit_button("Masuk")
        if submit:
            if pwd == PASSWORD_AKSES:
                st.session_state.authenticated = True
                st.rerun()
            else:
                st.error("Kata sandi salah! Silakan coba lagi.")
    st.stop()

# --- HALAMAN UTAMA DASHBOARD ---
st.title("Kontrol Saklar Otomatis Rumah Mama dan Nuel")

if "logs" not in st.session_state:
    st.session_state.logs = []

def ambil_info():
    try:
        r = requests.get(f"{FIREBASE_URL}/saklar/info.json", timeout=5)
        if r.status_code == 200 and isinstance(r.json(), dict):
            return r.json()
    except Exception:
        pass
    return {
        "status": "MATI",
        "sudut_on": 45,
        "sudut_tengah": 70,
        "sudut_off": 110,
    }

def kirim_perintah(cmd_code, label_log):
    try:
        with st.spinner(f"Mengirim perintah {label_log}..."):
            requests.put(f"{FIREBASE_URL}/saklar/cmd.json", json=cmd_code, timeout=5)
            time.sleep(1.5) # Dipercepat agar respons segera tampil
            waktu = datetime.now().strftime("%H:%M:%S")
            st.session_state.logs.insert(0, f"[{waktu}] {label_log}")
    except Exception as e:
        st.error(f"Gagal mengirim ke Firebase: {e}")

# Hanya bagian dashboard ini yang refresh otomatis setiap 3 detik (tidak keluar dari login!)
@st.fragment(run_every="3s")
def panel_kontrol():
    d = ambil_info()
    status_raw = str(d.get("status", "MATI")).upper()
    is_nyala = ("NYALA" in status_raw)

    # Layout: 2 tombol kontrol (ON & OFF) + indikator bulat
    col_nyala, col_mati, col_indikator = st.columns([1.2, 1.2, 1])

    with col_nyala:
        st.write("")
        if st.button("🔴 ON / NYALA", key="btn_nyala", type="primary", use_container_width=True):
            kirim_perintah("ON", "Saklar NYALA")
            st.rerun(scope="fragment")

    with col_mati:
        st.write("")
        if st.button("⚫ OFF / MATI", key="btn_mati", type="secondary", use_container_width=True):
            kirim_perintah("OFF", "Saklar MATI")
            st.rerun(scope="fragment")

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

    # Kalibrasi Sudut
    with st.expander("Kalibrasi Sudut", expanded=False):
        for label, kode, val in [
            ("MENYALA", "on", d.get("sudut_on", 45)),
            ("TENGAH", "mid", d.get("sudut_tengah", 70)),
            ("MATI", "off", d.get("sudut_off", 110)),
        ]:
            c1, c2, c3, c4 = st.columns([2, 1, 1, 1])
            c1.markdown(f"**{label}**")
            if c2.button("➖", key=f"min_{kode}", use_container_width=True):
                kirim_perintah(f"CAL_{kode}_-5", f"Kalibrasi {label} -5°")
                st.rerun(scope="fragment")
            c3.markdown(f"**{val}°**")
            if c4.button("➕", key=f"plus_{kode}", use_container_width=True):
                kirim_perintah(f"CAL_{kode}_5", f"Kalibrasi {label} +5°")
                st.rerun(scope="fragment")

    if st.session_state.logs:
        st.caption("Riwayat Terakhir:")
        st.code("\n".join(st.session_state.logs[:5]), language="text")

    st.caption(f"🔄 Status diperbarui otomatis setiap 3 detik (Terakhir cek: {datetime.now().strftime('%H:%M:%S')})")

panel_kontrol()
