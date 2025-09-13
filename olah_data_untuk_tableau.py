# Isi file: olah_data_untuk_tableau.py
import pandas as pd
from datetime import datetime
import random # Diperlukan untuk rekomendasi

print("Skrip pengolahan data untuk Tableau dimulai...")

# --- Salin semua fungsi prediksi dari app_stunting.py ---

# Fungsi Prediksi 1: Status Gizi (IMT/BMI)
def predict_status_gizi(imt, umur):
    if umur <= 8:
        if imt < 14: return "Gizi Kurang"
        elif 14 <= imt < 18: return "Gizi Baik"
        else: return "Gizi Berlebih"
    else:
        if imt < 18.5: return "Gizi Kurang"
        elif 18.5 <= imt < 25: return "Gizi Baik"
        else: return "Gizi Berlebih"

# Fungsi Prediksi 2: Risiko Stunting (TB/U)
def predict_stunting(gender, age_months, height_cm):
    median_height_male = {60: 110, 72: 122, 84: 130}; median_height_female = {60: 109, 72: 121, 84: 129}; sd = 5; median = 0
    if 'L' in str(gender).upper():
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

# Fungsi Prediksi 3: Kelayakan Bantuan (PIP)
def predict_pip_eligibility(row):
    score = 0
    try:
        penghasilan = row['Penghasilan Ayah']
        if penghasilan == '< Rp. 500,000': score += 4
        elif penghasilan == 'Rp. 500,000 - Rp. 999,999': score += 3
        elif penghasilan == 'Rp. 1,000,000 - Rp. 1,999,999': score += 2
        
        pendidikan = row['Pendidikan Ayah']
        if pendidikan in ['Tidak sekolah', 'SD / sederajat', 'SMP / sederajat']: score += 2
        
        if row['Jumlah Saudara Kandung'] >= 3: score += 1
    except KeyError:
        return "Data Tidak Lengkap"
        
    if score >= 5: return "Sangat Direkomendasikan"
    elif score >= 3: return "Dipertimbangkan"
    else: return "Tidak Prioritas"

# --- Fungsi Utama untuk Memuat dan Memproses Data ---
def load_and_process(file_path):
    try:
        df = pd.read_csv(file_path, delimiter=';')
        
        # === KUNCI PERBAIKAN ERROR ADA DI SINI ===
        df.rename(columns={'\"Jumlah Saudara\nKandung\"': 'Jumlah Saudara Kandung'}, inplace=True)
        # =========================================
        
        numeric_cols = ['Berat Badan', 'Tinggi Badan', 'Jumlah Saudara Kandung']
        for col in numeric_cols: df[col] = pd.to_numeric(df[col], errors='coerce')
        df['Tanggal Lahir'] = pd.to_datetime(df['Tanggal Lahir'], format='%d/%m/%Y', errors='coerce')
        df['JK'] = df['JK'].astype(str)
        df.dropna(subset=numeric_cols + ['Tanggal Lahir', 'JK', 'Pendidikan Ayah', 'Penghasilan Ayah'], inplace=True)
        
        current_date = datetime.now()
        df['Tanggal Pengukuran'] = pd.to_datetime(current_date.date())
        df['Umur (Tahun)'] = df.apply(lambda row: (row['Tanggal Pengukuran'] - row['Tanggal Lahir']).days / 365.25, axis=1)
        df['Umur (Bulan)'] = df.apply(lambda row: (row['Tanggal Pengukuran'].year - row['Tanggal Lahir'].year) * 12 + row['Tanggal Pengukuran'].month - row['Tanggal Lahir'].month, axis=1)
        
        df['Tinggi (m)'] = df['Tinggi Badan'] / 100
        df['IMT'] = df['Berat Badan'] / (df['Tinggi (m)'] ** 2)
        
        print("Menerapkan model prediksi...")
        df['Status Gizi'] = df.apply(lambda row: predict_status_gizi(row['IMT'], row['Umur (Tahun)']), axis=1)
        df['Status Stunting'] = df.apply(lambda row: predict_stunting(row['JK'], row['Umur (Bulan)'], row['Tinggi Badan']), axis=1)
        df['Prediksi Kelayakan PIP'] = df.apply(predict_pip_eligibility, axis=1)
        
        return df

    except Exception as e:
        print(f"Terjadi error saat memproses file: {e}")
        return None

# --- Bagian Utama Skrip untuk Dijalankan ---
if __name__ == "__main__":
    # Mencoba memuat data_1.csv, jika tidak ada, coba Data.csv
    input_file = 'data_1.csv'
    try:
        with open(input_file, 'r') as f:
            pass
    except FileNotFoundError:
        input_file = 'Data.csv'

    print(f"Memproses data dari file '{input_file}' untuk Tableau...")
    final_df = load_and_process(input_file)
    
    if final_df is not None:
        output_filename = 'data_untuk_tableau.csv'
        final_df.to_csv(output_filename, index=False, sep=';', encoding='utf-8-sig')
        print(f"\n✅ Selesai! Data telah disimpan di file: {output_filename}")