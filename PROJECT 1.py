import streamlit as st
import math
import pandas as pd

# 1. Konfigurasi Halaman
st.set_page_config(page_title="Kada-Solver Pro", page_icon="📐", layout="wide")

# Inisialisasi session state
if 'page' not in st.session_state:
    st.session_state.page = 'home'
if 'rows' not in st.session_state:
    st.session_state.rows = 2 

def next_page(): st.session_state.page = 'calculator'
def prev_page(): st.session_state.page = 'home'
def add_row(): st.session_state.rows += 1
def rem_row(): 
    if st.session_state.rows > 1: st.session_state.rows -= 1

# ---------------------------------------------------------
# HALAMAN 1: MUKA HADAPAN
# ---------------------------------------------------------
if st.session_state.page == 'home':
    # Susunan Logo PUO supaya berada di tengah
    col_l1, col_l2, col_l3 = st.columns([1, 2, 1]) 
    with col_l2:
        # Pautan logo rasmi daripada portal PUO berdasarkan carian awak
        st.image("https://www.puo.edu.my/webportal/wp-content/uploads/2023/12/Poli_Logo1-1024x599.png", use_container_width=True)

    st.markdown("<h1 style='text-align: center;'>📝 MISSING LINE CALCULATION</h1>", unsafe_allow_html=True)
    
    # Nama Ahli Kumpulan
    st.markdown("<p style='text-align: center; font-size: 1.2rem; color: #888;'>Disediakan oleh: <b>LYDIA, DHIA, AIN</b></p>", unsafe_allow_html=True)
    st.write("---")
    
    with st.container(border=True):
        st.subheader("Sila Isi Maklumat Anda")
        nama_user = st.text_input("Nama Penuh", placeholder="Contoh: ALI")
        matriks_user = st.text_input("No Matriks", placeholder="Contoh: 01DGU22F1001")
        
        senarai_kelas = [f"DGU{i}{j}" for i in range(1, 6) for j in ['A', 'B', 'C']]
        pilihan_kelas = st.selectbox("Kod Kelas", senarai_kelas)

    if st.button("MULA MENGIRA (NEXT) ➡️", use_container_width=True):
        if nama_user and matriks_user:
            st.session_state.nama_pelajar = nama_user
            next_page()
            st.rerun()
        else:
            st.warning("⚠️ Sila isi maklumat!")

# ---------------------------------------------------------
# HALAMAN 2: KALKULATOR
# ---------------------------------------------------------
elif st.session_state.page == 'calculator':
    st.title(f"🚀 Kalkulator: {st.session_state.nama_pelajar}")
    st.write("---")

    st.subheader("📋 Jadual Data Terabas")
    
    data_list = []

    for i in range(st.session_state.rows):
        with st.container(border=True):
            st.markdown(f"**📍 STESEN {i+1}**")
            
            col_a, col_b = st.columns(2)
            stn = col_a.text_input(f"Label Stesen {i+1}", value=f"{i+1}-{i+2}", key=f"stn_{i}")
            dist = col_b.number_input(f"Jarak (m) {i+1}", min_value=0.0, format="%.3f", value=None, key=f"dist_{i}")
            
            st.markdown("*Bering (DMS)*")
            c1, c2, c3 = st.columns(3)
            d = c1.number_input(f"D_{i}", min_value=0, max_value=360, step=1, value=None, key=f"d_{i}")
            m = c2.number_input(f"M_{i}", min_value=0, max_value=60, step=1, value=None, key=f"m_{i}")
            s = c3.number_input(f"S_{i}", min_value=0.0, max_value=60.0, step=0.1, value=None, key=f"s_{i}")
            
            lat_val = 0.0
            dip_val = 0.0
            if d is not None and m is not None and s is not None and dist is not None:
                brg_dec = d + (m/60) + (s/3600)
                lat_val = dist * math.cos(math.radians(brg_dec))
                dip_val = dist * math.sin(math.radians(brg_dec))
            
            st.caption(f"Hasil Stesen {i+1}: Latit = {lat_val:.3f} | Dipat = {dip_val:.3f}")
            data_list.append({"Stesen": stn, "Latit": lat_val, "Dipat": dip_val})

    c_btn1, c_btn2 = st.columns(2)
    c_btn1.button("➕ Tambah Baris", on_click=add_row, use_container_width=True)
    c_btn2.button("➖ Buang Baris", on_click=rem_row, use_container_width=True)

    st.write("---")

    st.subheader("🔍 Analisis Missing Line")
    po_dist = st.number_input("Masukkan Jarak PO (m) untuk perbandingan:", value=None, format="%.3f")

    if st.button("HITUNG MISSING LINE", type="primary", use_container_width=True):
        if po_dist:
            total_lat = sum(item['Latit'] for item in data_list)
            total_dip = sum(item['Dipat'] for item in data_list)
            
            new_dist = math.sqrt(total_lat**2 + total_dip**2)
            brg_rad = math.atan2(-total_dip, -total_lat)
            brg_deg = math.degrees(brg_rad) % 360
            
            deg = int(brg_deg)
            min_ = int((brg_deg - deg) * 60)
            sec = round((((brg_deg - deg) * 60) - min_) * 60, 1)
            diff = abs(po_dist - new_dist)

            with st.expander("📝 Langkah Pengiraan", expanded=True):
                st.latex(rf"\sum \text{{Latit}} = {total_lat:.3f}")
                st.latex(rf"\sum \text{{Dipat}} = {total_dip:.3f}")
                st.latex(rf"\text{{Jarak NEW}} = \sqrt{{({total_lat:.3f})^2 + ({total_dip:.3f})^2}} = {new_dist:.3f}m")
                st.latex(rf"\theta = \tan^{{-1}}\left(\frac{{{-total_dip:.3f}}}{{{-total_lat:.3f}}}\right) = {deg}^\circ {min_}' {sec}''")
            
            res1, res2 = st.columns(2)
            res1.metric("Jarak NEW", f"{new_dist:.3f} m")
            res2.metric("Tikaian", f"{diff:.4f} m")

            if diff <= 0.05:
                st.balloons()
                st.success("✅ STATUS: LULUS")
            else:
                st.error("❌ STATUS: GAGAL")

    if st.button("⬅️ KEMBALI"):
        prev_page()
        st.rerun()