# Prinsip Dasar: File di Lokal, Tabel di Server
# Untuk memahami alur kerjanya, bayangkan Anda sedang memasak resep baru:
# File Konfigurasi (01_config/): Ini adalah Buku Resep Anda. Di sinilah Anda menulis dan menyempurnakan instruksi masakan.
# File Output (04_logs/, 05_output/): Ini adalah Catatan Dapur Anda. Tempat Anda mencatat hasil dari setiap masakan percobaan, apa yang berhasil, apa yang gagal.
# Saat Anda pindah ke restoran (server), Anda tidak lagi membawa-bawa buku resep fisik atau catatan. Semuanya sudah dimasukkan ke dalam sistem komputer (database Hive).
# 1. Alur Kerja Data INPUT (Konfigurasi)
# Ini adalah file-file di dalam folder 01_config/ yang menjadi "otak" atau "buku instruksi" bagi engine EWS.
# Pemetaan & Alur Kerja
# ews_job_config.csv & ews_rules_config_enhanced.csv
# Di LOKAL (Laptop Anda):
# Bentuk: Berupa file .csv.
# Tujuan: Ini adalah master copy tempat Anda sebagai developer membuat, mengubah, dan menguji aturan baru. Engine EWS dalam mode local_csv akan membaca langsung dari file-file ini.
# Di UAT & PRODUKSI (Server):
# Bentuk: Berupa Tabel Hive (EWS_JOB_CONFIG dan EWS_RULES_CONFIG).
# Tujuan: Menjadi sumber konfigurasi yang stabil dan terpusat untuk lingkungan server. Engine EWS dalam mode production_db akan membaca langsung dari tabel-tabel Hive ini.
# Proses Pemetaan: Data dari file .csv di laptop Anda akan dimuat (di-load) ke dalam tabel Hive di UAT/Produksi saat proses deployment atau migrasi. File .csv adalah sumber untuk mengisi tabel Hive.
# schemas_enhanced.json
# Di LOKAL (Laptop Anda):
# Bentuk: Berupa file .json.
# Tujuan: Sangat krusial. Digunakan oleh DataReader untuk memastikan Pandas membaca file data CSV dengan tipe data yang benar (misalnya, cif_key sebagai string, bukan angka).
# Di UAT & PRODUKSI (Server):
# Bentuk: File ini tetap ada di server, namun perannya berubah.
# Tujuan: Lebih sebagai file referensi dan validasi. PySpark biasanya bisa mendapatkan skema langsung dari Hive Metastore. Namun, file ini tetap penting untuk:
# Validasi Pra-Deployment: Script 10_validasi bisa menggunakan file ini untuk memeriksa konsistensi aturan bahkan sebelum job dijalankan.
# Dokumentasi: Menjadi dokumentasi yang jelas dan terpusat tentang struktur data Anda.
# 2. Alur Kerja Data OUTPUT (Hasil)
# Ini adalah file-file atau data yang dihasilkan oleh engine EWS setelah ia selesai bekerja.
# Pemetaan & Alur Kerja
# Log Detail & Status Dasbor
# Di LOKAL (Laptop Anda):
# Bentuk: Berupa file .csv yang di-auto-generate oleh engine.
# Contoh: 04_logs/ews_execution_history.csv dan 05_output/dashboard_status.csv.
# Tujuan: Sebagai "Catatan Dapur" untuk Anda. Anda bisa membukanya dengan cepat untuk memeriksa apakah logika kalkulasi Anda sudah benar.
# Di UAT & PRODUKSI (Server):
# Bentuk: Berupa Tabel Hive (EWS_RUN_HISTORY dan DASH_MNTR_JOB_1).
# Tujuan: Menjadi catatan resmi dan permanen dari setiap eksekusi job.
# Proses Pemetaan: Tidak ada file CSV yang dibuat di server. Engine EWS dalam mode production_db akan langsung menjalankan perintah INSERT atau MERGE untuk menulis hasilnya ke dalam tabel-tabel Hive ini. Dasbor Tableau akan membaca langsung dari tabel DASH_MNTR_JOB_1.
# 3. Struktur Database EWS Fase 1 (Detail Skema)
# Berikut adalah detail dari empat tabel utama yang akan Anda buat di Hive, dengan skema partisi dan kolom audit yang sudah diperbarui sesuai permintaan Anda.
# Tabel Konfigurasi (Input & Aturan Main)
# Tabel 1: EWS_JOB_CONFIG
# Tujuan: Menyimpan informasi statis tentang setiap job atau pipeline.
# Peran: Menyediakan metadata seperti nama departemen, target SLA, dll.
# CREATE TABLE `test`.`EWS_JOB_CONFIG`(
#   `job_id` int COMMENT 'ID unik untuk setiap job',
#   `job_name` varchar(100) COMMENT 'Nama job spesifik, misal: MART_DPK',
#   `pipeline_name` varchar(100) COMMENT 'Nama pipeline bisnis, misal: DPK_MART',
#   `department` varchar(100) COMMENT 'Departemen pemilik',
#   `target_start_time` varchar(10) COMMENT 'Target waktu mulai (format: HH:mm)',
#   `sla_time` varchar(10) COMMENT 'Batas waktu SLA selesai (format: HH:mm)',
#   `description` varchar(500) COMMENT 'Deskripsi singkat tujuan job',
#   `is_active` boolean COMMENT 'Status aktif/nonaktif job',
#   `owner_team` varchar(100) COMMENT 'Tim yang bertanggung jawab'
# )
# COMMENT 'Tabel master untuk metadata dan SLA setiap job EWS';


# Tabel 2: EWS_RULES_CONFIG
# Tujuan: Menjadi satu-satunya sumber kebenaran untuk semua aturan pengecekan.
# Peran: Memberikan "buku instruksi" kepada engine EWS tentang apa yang harus divalidasi.
# CREATE TABLE `test`.`EWS_RULES_CONFIG`(
#   `rule_id` int COMMENT 'ID unik untuk setiap aturan',
#   `rule_name` varchar(150) COMMENT 'Nama deskriptif aturan, misal: MART_DPK_COUNT_DELTA',
#   `pipeline_name` varchar(100) COMMENT 'Pipeline bisnis yang terkait',
#   `check_stage` varchar(50) COMMENT 'Tahapan pengecekan: PREREQ atau MART',
#   `schema_name` varchar(100) COMMENT 'Nama skema dari tabel yang akan dicek',
#   `table_to_check` varchar(255) COMMENT 'Nama tabel fisik yang akan dicek',
#   `check_type` varchar(50) COMMENT 'Jenis pengecekan: DELTA, NULL_CHECK, DUPLICATE_CHECK, STATIC_VALUE',
#   `parameters_json` varchar(2000) COMMENT 'Parameter spesifik dalam format JSON',
#   `is_active` boolean COMMENT 'Status aktif/nonaktif aturan',
#   `owner_team` varchar(100) COMMENT 'Tim yang bertanggung jawab atas aturan ini',
#   `description` varchar(500) COMMENT 'Penjelasan tujuan bisnis dari aturan ini',
#   `created_date` timestamp COMMENT 'Kapan aturan ini pertama kali dibuat',
#   `created_by` varchar(100) COMMENT 'User yang pertama kali membuat aturan',
#   `last_updated` timestamp COMMENT 'Kapan aturan ini terakhir diubah',
#   `last_updated_by` varchar(100) COMMENT 'User yang terakhir mengubah aturan'
# )
# COMMENT 'Tabel pusat untuk semua konfigurasi aturan EWS';


# Tabel Log (Hasil Kerja Engine)
# Tabel 3: EWS_RUN_HISTORY
# Tujuan: Merekam hasil dari setiap aturan individual yang dieksekusi.
# Peran: Menjadi sumber data mentah untuk investigasi teknis dan bahan baku untuk tabel dasbor.
# CREATE TABLE `test`.`EWS_RUN_HISTORY`(
#   `log_id` varchar(100) COMMENT 'ID unik untuk setiap log entry (misal: UUID)',
#   `execution_id` varchar(100) COMMENT 'ID unik untuk satu batch eksekusi EWS',
#   `rule_id` int COMMENT 'ID aturan yang dieksekusi (dari EWS_RULES_CONFIG)',
#   `execution_timestamp` timestamp COMMENT 'Waktu tepat saat pengecekan dijalankan',
#   `status` varchar(50) COMMENT 'Hasil: PASS, FAIL, ERROR, WARNING',
#   `observed_value` varchar(255) COMMENT 'Nilai teramati (misal: jumlah row, jumlah null, nilai delta)',
#   `details` varchar(1000) COMMENT 'Pesan detail untuk investigasi (misal: ambang batas terlampaui)',
#   `justification_status` varchar(50) COMMENT 'Status justifikasi: OPEN, RESOLVED',
#   `justification_notes` varchar(500) COMMENT 'Catatan justifikasi dari tim operasional',
#   `justified_by` varchar(100) COMMENT 'User yang memberikan justifikasi',
#   `justified_date` timestamp COMMENT 'Kapan justifikasi diberikan'
# )
# COMMENT 'Log detail semua hasil eksekusi aturan EWS untuk investigasi teknis'
# PARTITIONED BY (
#   `business_date` date COMMENT 'Partisi harian berdasarkan tanggal data bisnis'
# );


# Tabel Dasbor (Output Final)
# Tabel 4: DASH_MNTR_JOB_1
# Tujuan: Menyimpan data yang sudah matang, teragregasi, dan siap saji untuk ditampilkan di dasbor.
# Peran: Menjadi sumber data yang sangat cepat untuk dasbor, menghilangkan kebutuhan akan VIEW yang kompleks dan lambat.
# CREATE TABLE `test`.`DASH_MNTR_JOB_1`(
#   -- ===== Kolom Identitas & Metadata Dasar =====
#   `department` varchar(100) COMMENT 'Diambil dari EWS_JOB_CONFIG',

#   -- ===== Kolom Waktu & SLA (Diisi saat eksekusi) =====
#   `execution_date` date COMMENT 'Dihasilkan oleh skrip orkestrator (.sh) saat runtime',
#   `target_start_time` varchar(10) COMMENT 'Diambil dari EWS_JOB_CONFIG',
#   `start_time` timestamp COMMENT 'Dihasilkan oleh LOG_JOB_START.sh',
#   `actual_completion` timestamp COMMENT 'Dihasilkan oleh LOG_JOB_FINISH.sh',
#   `sla_time` varchar(10) COMMENT 'Diambil dari EWS_JOB_CONFIG',

#   -- ===== Kolom Metrik Mentah (Hasil dari EWS) =====
#   `count_today` bigint COMMENT 'Diagregasi dari EWS_RUN_HISTORY (aturan DELTA)',
#   `count_prev` bigint COMMENT 'Diagregasi dari EWS_RUN_HISTORY (aturan DELTA)',
#   `business_date_prev` date COMMENT 'Dihitung dari business_date - 1',
#   `amount_threshold` decimal(38,2) COMMENT 'Diagregasi dari EWS_RUN_HISTORY (aturan STATIC_VALUE)',
#   `amount_null` bigint COMMENT 'Diagregasi dari EWS_RUN_HISTORY (aturan NULL_CHECK)',

#   -- ===== Kolom Hasil Kalkulasi (Diisi oleh PySpark di akhir) =====
#   `delta_percentage` int COMMENT 'Dihitung oleh PySpark dari count_today dan count_prev',
#   `cross_day_completion` varchar(10) COMMENT 'Dihitung oleh PySpark dari execution_date dan actual_completion',
#   `anomaly_flag` varchar(10) COMMENT 'Dihitung oleh PySpark berdasarkan status di EWS_RUN_HISTORY',
#   `anomaly_reason` varchar(500) COMMENT 'Dihitung oleh PySpark berdasarkan details di EWS_RUN_HISTORY',
#   `job_status_original` varchar(50) COMMENT 'Dihitung oleh PySpark berdasarkan anomaly_flag',
#   `job_status_final` varchar(50) COMMENT 'Dihitung oleh PySpark berdasarkan job_status_original dan error_notes',
#   `sla_status` varchar(50) COMMENT 'Dihitung oleh PySpark dari actual_completion dan sla_time',

#   -- ===== Kolom Justifikasi (Diisi oleh Tim Ops) =====
#   `error_notes` varchar(500) COMMENT 'Diisi oleh tim operasional (melalui UI/proses manual)'
# )
# COMMENT 'Tabel agregat final untuk dasbor monitoring, diisi oleh proses kalkulasi PySpark'
# PARTITIONED BY (
#   `business_date` date COMMENT 'Partisi berdasarkan tanggal data bisnis untuk performa',
#   `table_name` varchar(100) COMMENT 'Partisi berdasarkan nama tabel untuk performa'
# );


