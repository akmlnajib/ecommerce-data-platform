# End-to-End NYC Taxi Data Engineering Pipeline

Proyek ini merupakan implementasi **end-to-end data pipeline** menggunakan dataset **NYC Yellow Taxi Trip Records**. Pipeline ini mencakup proses *extract, transform, load* (ELT), data modeling dengan dbt, orkestrasi dengan Apache Airflow, penyimpanan data di PostgreSQL, hingga visualisasi data melalui Metabase — seluruhnya dijalankan dalam lingkungan **Docker**.

---

## Deskripsi Proyek

Pipeline ini dibangun untuk mengolah data perjalanan taksi kuning NYC (NYC Yellow Taxi) dari file mentah (`.parquet`) hingga menjadi data mart yang siap dianalisis dan divisualisasikan. Alur kerja utama meliputi:

1. **Extract** — Mengambil data mentah `yellow_tripdata` dalam format parquet.
2. **Transform** — Membersihkan dan mentransformasi data (menghapus data tidak valid, menghitung kolom turunan seperti durasi trip).
3. **Load** — Memuat data ke dalam Data Warehouse PostgreSQL pada schema `raw`.
4. **Modeling (dbt)** — Membangun layer `staging` → `intermediate` → `mart` menggunakan dbt, lengkap dengan testing dan dokumentasi.
5. **Orchestration (Airflow)** — Menjadwalkan dan memonitor seluruh proses ingestion dan transformasi.
6. **Visualization (Metabase)** — Menyajikan dashboard analitik dari data mart.

Seluruh proses ini diorkestrasi melalui dua DAG utama di Airflow: `taxi_ingestion_pipeline` dan `taxi_transform_pipeline`.

---

## Arsitektur Sistem

![Architecture](docs/architecture.png)

Seluruh komponen (Airflow, PostgreSQL, dbt, Metabase) dijalankan sebagai container terpisah menggunakan **Docker Compose**, sehingga environment mudah direplikasi.

### Entity Relationship Diagram (ERD)

Struktur tabel pada Data Warehouse, mulai dari tabel raw (`yellow_taxi_trip`), staging (`stg_yellow_taxi`), intermediate (`int_taxi_trip`), hingga mart (`mart_daily_summary`, `mart_zone_revenue`, `mart_hourly_pattern`) dapat dilihat pada `docs/ERD.png`.

---

## Technology Stack

| Komponen | Teknologi |
|---|---|
| Orkestrasi Workflow | Apache Airflow |
| Bahasa Pemrograman | Python |
| Data Warehouse | PostgreSQL |
| Data Transformation & Modeling | dbt (data build tool) |
| Visualisasi / BI Tool | Metabase |
| Containerization | Docker & Docker Compose |
| Format Data Sumber | Parquet (NYC Yellow Taxi Trip Data) |

---

## Cara Menjalankan Proyek

1. **Clone repository**
   ```bash
   https://github.com/akmlnajib/End-to-End-NYC-Taxi-Data-Engineering-Pipeline.git
   cd End-to-End-NYC-Taxi-Data-Engineering-Pipeline
   ```

2. **Siapkan file environment** (`.env`) yang berisi kredensial database, Airflow, dan Metabase sesuai kebutuhan.

3. **Jalankan seluruh service dengan Docker Compose**
   ```bash
   docker compose up -d
   ```

4. **Akses Airflow Webserver**
   - Buka `http://localhost:8080`
   - Login menggunakan kredensial Airflow yang telah dikonfigurasi.

5. **Jalankan DAG secara berurutan**
   - Trigger `taxi_ingestion_pipeline` untuk melakukan extract → transform → load data mentah ke schema `raw`.
   - Setelah selesai, trigger `taxi_transform_pipeline` untuk menjalankan dbt models (staging → intermediate → mart) beserta testing dan dokumentasi.

6. **Akses Metabase Dashboard**
   - Buka `http://localhost:3000`
   

7. **Cek hasil data mart via query SQL** (opsional, misalnya lewat DB client seperti DBeaver/pgAdmin):
   ```sql
   SELECT * FROM mart.mart_daily_summary LIMIT 10;
   ```

---

## Airflow DAGs

Daftar DAG yang berjalan pada Airflow: `taxi_ingestion_pipeline` dan `taxi_transform_pipeline`, keduanya berstatus aktif dan telah berhasil dijalankan.

![Airflow DAGs](docs/airflow-dags.png)

---

## DAG Ingestion

Task graph dari `taxi_ingestion_pipeline` yang terdiri dari: `start` → `extract_parquet` → `transform_data` → `load_to_warehouse` → `data_quality_check` → `end`. Seluruh task berstatus **success**.

![DAG Ingestion](docs/dags-ingestion.png)

Log eksekusi task `load_to_warehouse` menunjukkan proses ekstraksi ±3,9 juta baris data, transformasi menjadi ±2,66 juta baris data valid, hingga proses load ke schema `raw.yellow_taxi_trips` berhasil dilakukan.

![DAG Ingestion Logs](docs/dags-logs-ingestion.png)

---

## DAG Transform

Task graph dari `taxi_transform_pipeline` yang menjalankan tahapan dbt secara berurutan: `dbt_deps` → `dbt_run_staging` → `dbt_test_staging` → `dbt_run_intermediate` → `dbt_test_intermediate` → `dbt_run_mart` → `dbt_test_mart` → `dbt_docs_generate`. Seluruh task berhasil dijalankan dengan status **success**.

![DAG Transform](docs/dags-transform.png)

---

## PostgreSQL (Data Mart)

Hasil query pada tabel `mart.mart_daily_summary` yang berisi ringkasan harian seperti total trip, total revenue, rata-rata fare per trip, total tips, rata-rata jarak tempuh, hingga rata-rata kecepatan perjalanan.

![Mart PostgreSQL](docs/mart.png)

---

## Metabase Dashboard

Dashboard **NYC Yellow Taxi Analytics** menampilkan tren revenue & trips per hari, total revenue, total trips, rata-rata fare per trip, serta pola perjalanan (jumlah trip) berdasarkan jam dan hari.

![Metabase Dashboard](docs/metabase.png)

---

## Tantangan dan Solusi

| Tantangan | Solusi |
|---|---|
| Volume data mentah cukup besar (±3,9 juta baris per file parquet) sehingga proses transform dan load memakan waktu cukup lama | Melakukan transformasi data secara batch dan optimasi query load, serta memanfaatkan Airflow untuk memonitor durasi tiap task agar bottleneck mudah teridentifikasi |
| Data mentah mengandung baris yang tidak valid (misalnya passenger_count 0, trip_distance negatif, atau outlier ekstrem) | Menambahkan tahap `data_quality_check` pada DAG ingestion serta dbt tests (`dbt_test_staging`, `dbt_test_intermediate`, `dbt_test_mart`) untuk memastikan validitas data di setiap layer |
| Kompleksitas dependency antar layer (raw → staging → intermediate → mart) | Menggunakan dbt untuk mengelola dependency antar model secara deklaratif (`ref()`), sehingga urutan eksekusi otomatis mengikuti graph dependency (DAG dbt) |
| Kebutuhan orkestrasi dua pipeline berbeda (ingestion dan transformasi) yang harus berjalan berurutan | Memisahkan menjadi dua DAG terpisah (`taxi_ingestion_pipeline` dan `taxi_transform_pipeline`) agar lebih modular, mudah dipantau, dan dapat dijalankan/di-retry secara independen |
| Menyamakan environment antar tim/mesin (Airflow, PostgreSQL, dbt, Metabase) | Mengemas seluruh service dalam container Docker terpisah menggunakan Docker Compose agar environment konsisten dan mudah direplikasi |

---

## Pengembangan Selanjutnya

- **Penambahan sumber data**: Mengintegrasikan data taksi lain (Green Taxi, For-Hire Vehicle/FHV) untuk analisis yang lebih komprehensif.
- **Optimasi performa query**: Menambahkan indexing dan partitioning pada tabel besar seperti `yellow_taxi_trip` untuk mempercepat query di layer mart.
- **Migrasi ke cloud data warehouse**: Mempertimbangkan migrasi dari PostgreSQL ke platform cloud (BigQuery/Snowflake/Redshift) untuk mendukung skala data yang lebih besar.