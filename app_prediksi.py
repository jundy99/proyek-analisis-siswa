import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

# -------------------- PENGATURAN HALAMAN & JUDUL --------------------
st.set_page_config(
    page_title="Prediksi Status Gizi Siswa",
    page_icon="🍏",
    layout="wide"
)

st.title("📊 Aplikasi Prediksi Status Gizi & Rekomendasi Siswa")
st.markdown("Aplikasi ini menganalisis data siswa untuk memprediksi status gizi berdasarkan Indeks Massa Tubuh (IMT) dan memberikan rekomendasi yang sesuai.")
st.markdown("---")

# -------------------- FUNGSI-FUNGSI UTAMA --------------------

# Fungsi untuk memuat dan membersihkan data (dengan cache agar lebih cepat)
@st.cache_data
def load_data(file_path):
    try:
        df = pd.read_csv(file_path, delimiter=';')
        
        # Membersihkan kolom numerik
        numeric_cols = ['Berat Badan', 'Tinggi Badan']
        for col in numeric_cols:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Membersihkan kolom tanggal dan menghitung umur
        df['Tanggal Lahir'] = pd.to_datetime(df['Tanggal Lahir'], format='%d/%m/%Y', errors='coerce')
        df.dropna(subset=numeric_cols + ['Tanggal Lahir'], inplace=True)
        
        # --- Feature Engineering: Menghitung Umur & IMT ---
        current_date = datetime.now()
        df['Umur (Tahun)'] = df['Tanggal Lahir'].apply(lambda x: (current_date - x).days / 365.25)
        
        # Konversi Tinggi Badan dari cm ke meter untuk perhitungan IMT
        df['Tinggi (m)'] = df['Tinggi Badan'] / 100
        df['IMT'] = df['Berat Badan'] / (df['Tinggi (m)'] ** 2)
        
        return df
    except FileNotFoundError:
        st.error(f"File tidak ditemukan di lokasi: {file_path}. Pastikan file 'data_1.csv' berada di folder yang sama dengan aplikasi ini.")
        return None

# Fungsi untuk menentukan status gizi (Model Prediksi Sederhana)
def predict_status_gizi(imt, umur):
    # Kategori IMT sederhana untuk anak usia 5-8 tahun
    if umur <= 8:
        if imt < 14:
            return "Gizi Kurang"
        elif 14 <= imt < 18:
            return "Gizi Baik"
        else:
            return "Gizi Berlebih"
    else: # Kategori untuk usia lebih tua (jika ada)
        if imt < 18.5:
            return "Gizi Kurang"
        elif 18.5 <= imt < 25:
            return "Gizi Baik"
        else:
            return "Gizi Berlebih"

# Fungsi untuk memberikan rekomendasi
def get_rekomendasi(status):
    if status == "Gizi Kurang":
        return {
            "title": "Rekomendasi untuk Status Gizi Kurang",
            "icon": " underweight 😟",
            "color": "orange",
            "rekomendasi": """
            - **Tingkatkan Asupan Kalori Sehat**: Tambahkan porsi makan dan pilih makanan padat nutrisi seperti alpukat, kacang-kacangan, susu, dan daging.
            - **Makan Lebih Sering**: Anjurkan makan 5-6 kali sehari dalam porsi kecil untuk menghindari rasa terlalu kenyang.
            - **Pilih Protein Berkualitas**: Tingkatkan konsumsi telur, ikan, ayam, dan produk susu.
            - **Aktivitas Fisik**: Lakukan olahraga ringan untuk membangun massa otot, seperti berjalan kaki atau bersepeda santai.
            """
        }
    elif status == "Gizi Baik":
        return {
            "title": "Status Gizi Sudah Baik!",
            "icon": " healthy 😊",
            "color": "green",
            "rekomendasi": """
            - **Pertahankan Pola Makan Seimbang**: Lanjutkan konsumsi beragam makanan yang mencakup sayur, buah, protein, dan karbohidrat kompleks.
            - **Tetap Aktif Bergerak**: Pertahankan aktivitas fisik minimal 60 menit setiap hari, seperti bermain di luar, berlari, atau bersepeda.
            - **Cukupi Kebutuhan Cairan**: Pastikan minum air putih yang cukup sepanjang hari.
            - **Pantau Pertumbuhan**: Lakukan pemantauan berat dan tinggi badan secara berkala untuk memastikan pertumbuhan tetap ideal.
            """
        }
    else: # Gizi Berlebih
        return {
            "title": "Rekomendasi untuk Status Gizi Berlebih",
            "icon": " overweight 🤔",
            "color": "red",
            "rekomendasi": """
            - **Kurangi Makanan Manis & Berlemak**: Batasi konsumsi minuman manis, kue, permen, dan makanan cepat saji.
            - **Perbanyak Sayur dan Buah**: Jadikan sayur dan buah sebagai camilan utama.
            - **Tingkatkan Aktivitas Fisik**: Ajak anak untuk lebih aktif bergerak, minimal 60 menit setiap hari. Contohnya: sepak bola, lompat tali, atau berenang.
            - **Atur Porsi Makan**: Gunakan piring yang lebih kecil dan ajarkan untuk berhenti makan saat sudah merasa kenyang.
            """
        }

# -------------------- MEMUAT DATA & MEMBUAT PREDIKSI --------------------
df = load_data('data_1.csv')

if df is not None:
    # Terapkan fungsi prediksi untuk membuat kolom 'Status Gizi'
    df['Status Gizi'] = df.apply(lambda row: predict_status_gizi(row['IMT'], row['Umur (Tahun)']), axis=1)

    # -------------------- INTERFACE APLIKASI (TABS) --------------------
    tab1, tab2, tab3 = st.tabs(["📊 Dashboard Umum", "🧑‍⚕️ Prediksi & Rekomendasi Individu", "📋 Data Lengkap"])

    # --- TAB 1: DASHBOARD ---
    with tab1:
        st.header("Dashboard Analisis Data Siswa")
        
        # Metrik Utama dalam Kolom
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Siswa", f"{df.shape[0]} Siswa")
        col2.metric("Rata-rata Usia", f"{df['Umur (Tahun)'].mean():.1f} Tahun")
        col3.metric("Rata-rata IMT", f"{df['IMT'].mean():.2f}")

        st.markdown("---")
        
        # Visualisasi dalam Kolom
        col_viz1, col_viz2 = st.columns(2)
        with col_viz1:
            st.subheader("Distribusi Status Gizi")
            status_counts = df['Status Gizi'].value_counts().reset_index()
            status_counts.columns = ['Status Gizi', 'Jumlah']
            fig_pie = px.pie(status_counts, names='Status Gizi', values='Jumlah', 
                             color='Status Gizi',
                             color_discrete_map={'Gizi Baik':'green', 'Gizi Kurang':'orange', 'Gizi Berlebih':'red'},
                             hole=0.3)
            st.plotly_chart(fig_pie, use_container_width=True)

        with col_viz2:
            st.subheader("Distribusi Siswa per Kelurahan")
            kelurahan_counts = df['Kelurahan'].value_counts().head(10).reset_index()
            kelurahan_counts.columns = ['Kelurahan', 'Jumlah']
            fig_bar = px.bar(kelurahan_counts, x='Kelurahan', y='Jumlah', color='Kelurahan',
                             labels={'Jumlah': 'Jumlah Siswa'})
            st.plotly_chart(fig_bar, use_container_width=True)

    # --- TAB 2: PREDIKSI & REKOMENDASI ---
    with tab2:
        st.header("Prediksi & Rekomendasi per Individu")
        
        # Dropdown untuk memilih nama siswa
        student_name = st.selectbox("Pilih Nama Siswa untuk Melihat Detail:", options=df['Nama'].unique())
        
        if student_name:
            student_data = df[df['Nama'] == student_name].iloc[0]
            
            st.subheader(f"Hasil Analisis untuk: {student_data['Nama']}")
            
            # Tampilkan data kunci siswa
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Usia", f"{student_data['Umur (Tahun)']:.1f} Tahun")
            c2.metric("Tinggi Badan", f"{student_data['Tinggi Badan']:.0f} cm")
            c3.metric("Berat Badan", f"{student_data['Berat Badan']:.1f} kg")
            c4.metric("IMT (BMI)", f"{student_data['IMT']:.2f}")

            # Dapatkan hasil prediksi dan rekomendasi
            status_gizi = student_data['Status Gizi']
            rekomendasi_data = get_rekomendasi(status_gizi)
            
            # Tampilkan hasil dengan visual yang menarik
            st.markdown(f"**Prediksi Status Gizi: :{rekomendasi_data['color']}[{status_gizi}{rekomendasi_data['icon']}]**")

            with st.expander("**Klik di sini untuk melihat rekomendasi detail**", expanded=True):
                st.markdown(rekomendasi_data['rekomendasi'])

    # --- TAB 3: DATA LENGKAP ---
    with tab3:
        st.header("Tabel Data Siswa Lengkap")
        st.markdown("Anda dapat mencari dan menyaring data di bawah ini.")
        st.dataframe(df)