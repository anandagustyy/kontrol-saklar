import streamlit as st
import requests
import time
from datetime import datetime

st.set_page_config(page_title="Kontrol Saklar Cloud", page_icon="🔘", layout="centered")

# Styling warna tombol (Merah, Kuning, Hitam)
st.markdown("""
<style>
div.stButton > button {
    width: 100%;
    height: 55px;
    font-weight: bold;
    font-size: 16px;
    border-radius: 10px;
}
/* Kolom 1: MENYALA (Merah) */
div[data-testid="column"]:nth-of-type(1) div.stButton > button {
    background-color: #e74c3c; color: white; border: none;
}
/* Kolom 2: TENGAH (Kuning) */
div[data-testid="column"]:nth-of-type(2) div.stButton > button {
    background-color: #f39c12; color: white; border: none;
}
/* Kolom 3: MATI (Hitam) */
div[data-testid="column"]:nth-of-type(3) div.stButton > button {
    background-color: #1a1a1a; color: white; border: none;
}
</style>
""", unsafe_allow_html=True)

st.title("Kontrol Saklar")

# Sidebar untuk URL Firebase
with st.sidebar:
    st.header("Pengaturan Cloud (Firebase)")
    fb_url = st.text_input(
        "URL Firebase Realtime DB",
        value="https://GANTI-DENGAN-URL-FIREBASE-KAMU.firebasedatabase.app"
    ).rstrip("/")
    st.caption("Bisa diakses dari jaringan mana saja (beda Wi-Fi / kuota HP).")

if "logs" not in st.session_state:
    st.session_state.logs = []

def ambil_info():
    try:
        r = requests.get(f"{fb_url}/saklar/info.json", timeout=5)
        if r.status_code == 200 and r.json():
            return r.json()
    except Exception:
        pass
    return {
        "status": "BELUM TERHUBUNG",
        "sudut_on": 30,
        "sudut_tengah": 65,
        "sudut_off": 100,
        "sudut_parkir": 65
    }

def kirim_perintah_fb(cmd_code, label_log):
    try:
        with st.spinner(f"Mengirim perintah ke Cloud: {label_log}..."):
            requests.put(f"{fb_url}/saklar/cmd.json", json=cmd_code, timeout=5)
            # Beri jeda agar ESP32 sempat mengambil perintah, bergerak, & update status
            time.sleep(3.5)
            waktu = datetime.now().strftime("%H:%M:%S")
            st.session_state.logs.insert(0, f"[{waktu}] {label_log} terkirim")
    except Exception as e:
        st.error(f"Gagal mengirim ke Firebase: {e}")

# Tombol Refresh Status
if st.button("🔄 Refresh Status dari Cloud"):
    st.rerun()

d = ambil_info()
st.info(f"**Kondisi Saat Ini:** {d.get('status', 'STANDBY')} (Parkir: {d.get('sudut_parkir', 65)}°)")

# --- TOMBOL UTAMA TERPISAH + INDIKATOR DERAJAT ---
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(label="Sudut Menyala", value=f"{d.get('sudut_on', 30)}°")
    if st.button("MENYALA"):
        kirim_perintah_fb("ON", f"MENYALA ({d.get('sudut_on', 30)}°)")
        st.rerun()

with col2:
    st.metric(label="Sudut Tengah", value=f"{d.get('sudut_tengah', 65)}°")
    if st.button("TENGAH"):
        kirim_perintah_fb("MID", f"TENGAH ({d.get('sudut_tengah', 65)}°)")
        st.rerun()

with col3:
    st.metric(label="Sudut Mati", value=f"{d.get('sudut_off', 100)}°")
    if st.button("MATI"):
        kirim_perintah_fb("OFF", f"MATI ({d.get('sudut_off', 100)}°)")
        st.rerun()

st.divider()

# --- INDIKATOR ARUS & TEGANGAN ---
st.subheader("Indikator Arus & Tegangan")
p1, p2, p3 = st.columns(3)
p1.metric("Tegangan", "5.0 V")
p2.metric("Arus Servo", "0 mA (Detach)")
p3.metric("Status Gerak", "MATI / RILEKS")
st.caption("*Servo otomatis detach (0 mA) setelah bergerak agar tidak panas.")

st.divider()

# --- KALIBRASI SUDUT ---
st.subheader("Kalibrasi Sudut")

def baris_kalibrasi(label, key, nilai):
    c_lbl, c_min, c_val, c_plus = st.columns([2, 1, 1, 1])
    c_lbl.write(f"**{label}**")
    if c_min.button("➖", key=f"min_{key}"):
        kirim_perintah_fb(f"CAL_{key}_-5", f"Kalibrasi {label} (-5°)")
        st.rerun()
    c_val.write(f"**{nilai}°**")
    if c_plus.button("➕", key=f"plus_{key}"):
        kirim_perintah_fb(f"CAL_{key}_5", f"Kalibrasi {label} (+5°)")
        st.rerun()

baris_kalibrasi("MENYALA", "on", d.get("sudut_on", 30))
baris_kalibrasi("TENGAH", "mid", d.get("sudut_tengah", 65))
baris_kalibrasi("MATI", "off", d.get("sudut_off", 100))

st.divider()

# --- RIWAYAT LOG ---
st.subheader("Riwayat Log")
if not st.session_state.logs:
    st.caption("Belum ada aktivitas.")
else:
    st.code("\n".join(st.session_state.logs[:10]), language="text")