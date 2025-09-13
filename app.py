# Inisialisasi Faker dengan lokal Bahasa Indonesia
fake = Faker('id_ID')

# Tentukan jumlah data yang ingin dibuat
num_entries = 100
new_data = []

# Loop untuk membuat data baru
for i in range(num_entries):
    nama = fake.name()
    jk = random.choice(['L', 'P'])
    tempat_lahir = fake.city()
    tanggal_lahir = fake.date_of_birth(minimum_age=5, maximum_age=7).strftime('%d/%m/%Y')
    agama = random.choice(['Islam', 'Kristen', 'Katolik', 'Hindu', 'Buddha'])
    alamat_dusun = fake.street_name()
    alamat_kelurahan = fake.subdistrict()
    alamat_kecamatan = fake.city_name()
    kode_pos = fake.postcode()
    jenis_tinggal = 'Bersama orang tua'
    transportasi = random.choice(['Sepeda motor', 'Jalan kaki', 'Angkutan umum'])
    nama_ayah = fake.name_male()
    tahun_lahir_ayah = fake.year()
    pendidikan_ayah = random.choice(['SD / sederajat', 'SMP / sederajat', 'SMA / sederajat', 'S1', 'S2', 'S3'])
    pekerjaan_ayah = fake.job()
    penghasilan_ayah = random.choice(['Rp. 500,000 - Rp. 999,999', 'Rp. 1,000,000 - Rp. 1,999,999', 'Rp. 2,000,000 - Rp. 4,999,999'])
    nama_ibu = fake.name_female()
    tahun_lahir_ibu = fake.year()
    pendidikan_ibu = random.choice(['SD / sederajat', 'SMP / sederajat', 'SMA / sederajat', 'S1', 'S2', 'S3'])
    pekerjaan_ibu = fake.job()
    penghasilan_ibu = random.choice(['Rp. 500,000 - Rp. 999,999', 'Rp. 1,000,000 - Rp. 1,999,999', 'Rp. 2,000,000 - Rp. 4,999,999'])
    sekolah_asal = 'TK ' + fake.company()
    anak_ke = random.randint(1, 5)
    berat_badan = random.randint(15, 30)
    tinggi_badan = random.randint(100, 140)
    lingkar_kepala = random.randint(40, 55)
    jumlah_saudara = random.randint(0, 4)
    jarak_rumah = random.randint(1, 10)

    # Buat dictionary untuk setiap baris data baru
    new_row = {
        'No': i + 1,
        'Nama': nama,
        'NIPD': fake.unique.random_number(digits=8),
        'JK': jk,
        'NISN': fake.unique.random_number(digits=10),
        'Tempat Lahir': tempat_lahir,
        'Tanggal Lahir': tanggal_lahir,
        'NIK': fake.unique.random_number(digits=16),
        'Agama': agama,
        'RT': random.randint(1, 10),
        'RW': random.randint(1, 10),
        'Dusun': alamat_dusun,
        'Kelurahan': alamat_kelurahan,
        'Kecamatan': alamat_kecamatan,
        'Kode Pos': kode_pos,
        'Jenis Tinggal': jenis_tinggal,
        'Alat Transportasi': transportasi,
        'Nama Ayah': nama_ayah,
        'Tahun Lahir Ayah': tahun_lahir_ayah,
        'Pendidikan Ayah': pendidikan_ayah,
        'Pekerjaan Ayah': pekerjaan_ayah,
        'Penghasilan Ayah': penghasilan_ayah,
        'Nama Ibu': nama_ibu,
        'Tahun Lahir Ibu': tahun_lahir_ibu,
        'Pendidikan Ibu': pendidikan_ibu,
        'Pekerjaan Ibu': pekerjaan_ibu,
        'Penghasilan Ibu': penghasilan_ibu,
        'Sekolah Asal': sekolah_asal,
        'Anak ke-berapa': anak_ke,
        'Berat Badan': berat_badan,
        'Tinggi Badan': tinggi_badan,
        'Lingkar Kepala': lingkar_kepala,
        'Jumlah Saudara Kandung': jumlah_saudara,
        'Jarak Rumah ke Sekolah (KM)': jarak_rumah
    }
    new_data.append(new_row)

# Konversi list of dictionaries menjadi DataFrame
df_new = pd.DataFrame(new_data)

# Simpan DataFrame ke file CSV baru
nama_file_baru = 'data_baru_faker.csv'
df_new.to_csv(nama_file_baru, index=False, sep=';')

print(f"Berhasil membuat {num_entries} data baru dan menyimpannya ke dalam file '{nama_file_baru}'")

# Tampilkan 5 baris pertama dari data yang baru dibuat
df_new.head()