import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
import random

# -------------------- PENGATURAN HALAMAN & JUDUL --------------------
st.set_page_config(
    page_title="Platform Kesehatan Siswa",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Platform Kesehatan Siswa: Gizi, Stunting, & Pemantauan Pertumbuhan")
st.markdown("Analisis komprehensif yang dilengkapi dengan fitur pemantauan pertumbuhan anak dari waktu ke waktu.")
st.markdown("---")

# -------------------- DATABASE PANGAN LOKAL & FUNGSI-FUNGSI --------------------
PANGAN_LOKAL_PACITAN = {
    "Protein Hewani (Premium)": ["Ikan Tuna Segar", "Daging Sapi", "Ayam Kampung"],
    "Protein Hewani (Terjangkau)": ["Ikan Layur", "Telur Ayam", "Hati Ayam", "Ikan Tongkol"],
    "Protein Nabati": ["Tahu", "Tempe", "Kacang Tanah"],
    "Zat Besi & Vitamin A": ["Daun Kelor", "Bayam Merah", "Wortel"],
    "Karbohidrat Kompleks": ["Nasi Merah", "Ubi Jalar", "Singkong"]
}

# (Fungsi-fungsi lain tetap sama seperti sebelumnya)
@st.cache_data
def load_initial_data(file_path):
    try:
        df = pd.read_csv(file_path, delimiter=';')
        # (Preprocessing sama seperti sebelumnya)
        numeric_cols = ['Berat Badan', 'Tinggi Badan']
        for col in numeric_cols: df[col] = pd.to_numeric(df[col], errors='coerce')
        df['Tanggal Lahir'] = pd.to_datetime(df['Tanggal Lahir'], format='%d/%m/%Y', errors='coerce')
        df['JK'] = df['JK'].astype(str)
        df.dropna(subset=numeric_cols + ['Tanggal Lahir', 'JK', 'Pendidikan Ayah', 'Penghasilan Ayah'], inplace=True)
        # Menambahkan 'Tanggal Pengukuran' awal dari data
        df['Tanggal Pengukuran'] = pd.to_datetime(datetime.now().date())
        return df
    except FileNotFoundError:
        st.error(f"File tidak ditemukan: {file_path}. Pastikan 'data_1.csv' ada di folder yang sama.")
        return None

def process_data(df):
    df['Umur (Tahun)'] = df.apply(lambda row: (row['Tanggal Pengukuran'] - row['Tanggal Lahir']).days / 365.25, axis=1)
    df['Umur (Bulan)'] = df.apply(lambda row: (row['Tanggal Pengukuran'].year - row['Tanggal Lahir'].year) * 12 + row['Tanggal Pengukuran'].month - row['Tanggal Lahir'].month, axis=1)
    df['Tinggi (m)'] = df['Tinggi Badan'] / 100
    df['IMT'] = df['Berat Badan'] / (df['Tinggi (m)'] ** 2)
    df['Status Gizi'] = df.apply(lambda row: predict_status_gizi(row['IMT'], row['Umur (Tahun)']), axis=1)
    df['Status Stunting'] = df.apply(lambda row: predict_stunting(row['JK'], row['Umur (Bulan)'], row['Tinggi Badan']), axis=1)
    return df

# (Fungsi prediksi dan rekomendasi tidak berubah)
def predict_status_gizi(imt, umur):
    if umur <= 8:
        if imt < 14: return "Gizi Kurang"
        elif 14 <= 18 > imt: return "Gizi Baik"
        else: return "Gizi Berlebih"
    else:
        if imt < 18.5: return "Gizi Kurang"
        elif 18.5 <= 25 > imt: return "Gizi Baik"
        else: return "Gizi Berlebih"
def predict_stunting(gender, age_months, height_cm):
    median_height_male = {60: 110, 72: 122, 84: 130}; median_height_female = {60: 109, 72: 121, 84: 129}; sd = 5; median = 0
    if 'L' in gender.upper():
        if age_months <= 60: median = median_height_male[60]
        elif age_months <= 72: median = median_height_male[72]
        else: median = median_height_male[84]
    else:
        if age_months <= 60: median = median_height_female[60]
        elif age_months <= 72: median = median_height_female[72]
        else: median = median_height_female[84]
    z_score = (height_cm - median) / sd
    if z_score < -3: return "Stunting Berat"
    elif -3 <= z_score < -2: return "Stunting"
    elif -2 <= z_score < -1: return "Berisiko Stunting"
    else: return "Normal"
def get_gizi_rekomendasi(status):
    if status == "Gizi Kurang": return {"color": "orange", "rekomendasi": "- Tingkatkan asupan kalori sehat.\n- Makan lebih sering."}
    elif status == "Gizi Baik": return {"color": "green", "rekomendasi": "- Pertahankan pola makan seimbang.\n- Tetap aktif bergerak."}
    else: return {"color": "red", "rekomendasi": "- Kurangi makanan manis & berlemak.\n- Perbanyak aktivitas fisik."}
def get_stunting_rekomendasi(status, penghasilan):
    rekomendasi = ""
    if penghasilan in ['< Rp. 500,000', 'Rp. 500,000 - Rp. 999,999']:
        sumber_protein = random.choice(PANGAN_LOKAL_PACITAN["Protein Hewani (Terjangkau)"])
        rekomendasi += f"- **Fokus Protein Terjangkau**: Berikan **{sumber_protein}** dan **{random.choice(PANGAN_LOKAL_PACITAN['Protein Nabati'])}**.\n"
    else:
        sumber_protein = random.choice(PANGAN_LOKAL_PACITAN["Protein Hewani (Premium)"])
        rekomendasi += f"- **Optimalkan Protein Hewani**: Berikan variasi **{sumber_protein}** dan **{random.choice(PANGAN_LOKAL_PACITAN['Protein Hewani (Terjangkau)'])}**.\n"
    if status == "Stunting" or status == "Stunting Berat":
        rekomendasi += f"- **Perkaya Zat Besi**: Tambahkan **{random.choice(PANGAN_LOKAL_PACITAN['Zat Besi & Vitamin A'])}**.\n- **Segera konsultasi ke Puskesmas/Dokter**."
        return {"color": "red", "rekomendasi": rekomendasi}
    elif status == "Berisiko Stunting":
        rekomendasi += f"- **Pantau Tinggi Badan Setiap Bulan**.\n- **Pastikan Imunisasi Lengkap**."
        return {"color": "orange", "rekomendasi": rekomendasi}
    else:
        rekomendasi = f"- **Pertahankan Pola Makan Bergizi**.\n- **Ajak anak bermain aktif**."
        return {"color": "green", "rekomendasi": rekomendasi}

# -------------------- MANAJEMEN DATA DENGAN SESSION STATE --------------------
# Inisialisasi session state hanya jika belum ada
if 'master_df' not in st.session_state:
    initial_df = load_initial_data('data_1.csv')
    if initial_df is not None:
        st.session_state.master_df = process_data(initial_df)
    else:
        st.session_state.master_df = pd.DataFrame() # Buat dataframe kosong jika file gagal dimuat

if not st.session_state.master_df.empty:
    # --- Tampilan Aplikasi dengan 5 Tab ---
    tabs = st.tabs([
        "📊 Dashboard", 
        "🧑‍⚕️ Analisis Individu", 
        "💡 Analisis Sosio-Ekonomi", 
        "📈 Pantau Pertumbuhan", # <-- TAB BARU
        "📋 Data Lengkap"
    ])

    with tabs[0]: # Dashboard
        st.header("Dashboard Kesehatan Siswa")
        col1, col2 = st.columns(2)
        df_latest = st.session_state.master_df.loc[st.session_state.master_df.groupby('Nama')['Tanggal Pengukuran'].idxmax()]
        with col1:
            st.subheader("Distribusi Status Gizi (IMT)")
            st.plotly_chart(px.pie(df_latest, names='Status Gizi', hole=0.3, color='Status Gizi', color_discrete_map={'Gizi Baik':'green', 'Gizi Kurang':'orange', 'Gizi Berlebih':'red'}), use_container_width=True)
        with col2:
            st.subheader("Distribusi Risiko Stunting (TB/U)")
            st.plotly_chart(px.pie(df_latest, names='Status Stunting', hole=0.3, color='Status Stunting', color_discrete_map={'Normal':'green', 'Berisiko Stunting':'orange', 'Stunting':'red', 'Stunting Berat': '#8B0000'}), use_container_width=True)

    with tabs[1]: # Analisis Individu
        st.header("Laporan Kesehatan & Rekomendasi Lokal")
        student_name_individu = st.selectbox("Pilih Siswa untuk Laporan Statis:", options=sorted(st.session_state.master_df['Nama'].unique()), key="individu_select")
        if student_name_individu:
            student_data = st.session_state.master_df[st.session_state.master_df['Nama'] == student_name_individu].sort_values("Tanggal Pengukuran").iloc[-1]
            # (Sisa kode tab ini sama)
            st.info(f"Menampilkan Laporan Terbaru untuk **{student_data['Nama']}** | Usia: **{student_data['Umur (Tahun)']:.1f} Tahun** | Penghasilan: **{student_data['Penghasilan Ayah']}**")
            col_gizi, col_stunting = st.columns(2)
            with col_gizi:
                st.subheader("🔬 Analisis Gizi (IMT)"); status_gizi = student_data['Status Gizi']; rekom_gizi = get_gizi_rekomendasi(status_gizi)
                st.metric("IMT", f"{student_data['IMT']:.2f}"); st.markdown(f"**Status**: :{rekom_gizi['color']}[{status_gizi}]")
                with st.expander("Rekomendasi Gizi", expanded=True): st.markdown(rekom_gizi['rekomendasi'])
            with col_stunting:
                st.subheader("📏 Analisis Pertumbuhan (Stunting)"); status_stunting = student_data['Status Stunting']; rekom_stunting = get_stunting_rekomendasi(status_stunting, student_data['Penghasilan Ayah'])
                st.metric("Tinggi Badan", f"{student_data['Tinggi Badan']:.0f} cm"); st.markdown(f"**Status**: :{rekom_stunting['color']}[{status_stunting}]")
                with st.expander("Rekomendasi Pertumbuhan", expanded=True): st.markdown(rekom_stunting['rekomendasi'])

    with tabs[2]: # Analisis Sosio-Ekonomi
        # (Isi tab ini sama seperti sebelumnya)
        st.header("Analisis Hubungan Faktor Sosio-Ekonomi dan Kesehatan Anak")
        faktor_sosioekonomi = st.selectbox("Pilih Faktor:", ('Pendidikan Ayah', 'Pendidikan Ibu', 'Penghasilan Ayah'))
        analisis_kesehatan = st.radio("Pilih Hasil:", ('Status Stunting', 'Status Gizi'), horizontal=True)
        grouped_data = st.session_state.master_df.groupby([faktor_sosioekonomi, analisis_kesehatan]).size().reset_index(name='Jumlah')
        fig = px.bar(grouped_data, x=faktor_sosioekonomi, y='Jumlah', color=analisis_kesehatan, barmode='group')
        st.plotly_chart(fig, use_container_width=True)

    with tabs[3]: # Pantau Pertumbuhan (FITUR BARU)
        st.header("Pemantauan Tren Pertumbuhan Anak")
        student_name_pantau = st.selectbox("Pilih Siswa untuk Dipantau:", options=sorted(st.session_state.master_df['Nama'].unique()), key="pantau_select")
        
        if student_name_pantau:
            history_df = st.session_state.master_df[st.session_state.master_df['Nama'] == student_name_pantau].sort_values('Tanggal Pengukuran')
            
            st.subheader(f"Grafik Pertumbuhan untuk {student_name_pantau}")
            fig_height = px.line(history_df, x='Tanggal Pengukuran', y='Tinggi Badan', title='Tren Tinggi Badan (cm)', markers=True)
            st.plotly_chart(fig_height, use_container_width=True)
            
            st.subheader("Tambah Data Pengukuran Baru")
            with st.form(key='add_data_form'):
                new_date = st.date_input("Tanggal Pengukuran Baru", value=datetime.now())
                new_height = st.number_input("Tinggi Badan Baru (cm)", min_value=50.0, max_value=200.0, value=float(history_df['Tinggi Badan'].iloc[-1]))
                new_weight = st.number_input("Berat Badan Baru (kg)", min_value=5.0, max_value=100.0, value=float(history_df['Berat Badan'].iloc[-1]))
                submit_button = st.form_submit_button(label='Tambahkan Data')

                if submit_button:
                    # Buat baris baru dengan menyalin data lama
                    new_row = history_df.iloc[-1:].copy()
                    # Update dengan data baru
                    new_row['Tanggal Pengukuran'] = pd.to_datetime(new_date)
                    new_row['Tinggi Badan'] = new_height
                    new_row['Berat Badan'] = new_weight
                    
                    # Gabungkan data baru ke master dataframe di session state
                    st.session_state.master_df = pd.concat([st.session_state.master_df, new_row], ignore_index=True)
                    st.session_state.master_df = process_data(st.session_state.master_df) # Proses ulang semua data
                    st.success(f"Data baru untuk {student_name_pantau} berhasil ditambahkan! Grafik akan diperbarui.")
                    st.rerun() # Memuat ulang aplikasi untuk refresh grafik

    with tabs[4]: # Data Lengkap
        st.header("Tabel Data Siswa (Dapat Diperbarui)")
        st.dataframe(st.session_state.master_df)
        
        # Tombol untuk mengunduh data yang sudah diperbarui
        @st.cache_data
        def convert_df_to_csv(df):
            return df.to_csv(index=False, sep=';').encode('utf-8')
        
        csv = convert_df_to_csv(st.session_state.master_df)
        st.download_button(
            label="Unduh Data Terbaru (CSV)",
            data=csv,
            file_name='data_siswa_terbaru.csv',
            mime='text/csv',
        )
else:
    st.error("Gagal memuat data. Aplikasi tidak dapat dijalankan.")