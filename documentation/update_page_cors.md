# DOKUMENTASI KEGIATAN PENGEMBANGAN

## Backend API Toko Elektronik dan CORS Testing Portal

**Tanggal:** 18 Desember 2026  
**Fokus Kegiatan:** Pengembangan autentikasi, integrasi frontend dengan backend API, dan pengujian CORS.

## 1. Tujuan Kegiatan

Kegiatan hari ini berfokus pada pengembangan dan perbaikan sistem autentikasi pengguna serta antarmuka CORS Testing Portal. Selain itu, dilakukan pemeriksaan integrasi antara frontend dan backend Flask agar proses login, registrasi, pengelolaan JWT, dan pengujian komunikasi lintas origin dapat berjalan dengan baik.

## 2. Pekerjaan yang Dilakukan

### 2.1 Pemeriksaan Sistem Autentikasi

Melakukan pemeriksaan terhadap struktur autentikasi pengguna yang terdiri dari proses registrasi dan login.

Pekerjaan yang dilakukan:

- Memeriksa `auth_controller.py` untuk memastikan fungsi `register()` dan `login()` tersedia.
- Memeriksa `auth_routes.py` untuk memastikan endpoint autentikasi terdaftar.
- Memastikan penggunaan Flask Blueprint.
- Memastikan penerapan rate limiting pada endpoint registrasi dan login.
- Memeriksa integrasi dengan model pengguna (`models/users.py`).
- Memastikan password diproses menggunakan Bcrypt sebelum disimpan ke database.

Endpoint autentikasi:

| Method | Endpoint        | Fungsi              |
| ------ | --------------- | ------------------- |
| POST   | `/api/register` | Registrasi pengguna |
| POST   | `/api/login`    | Login pengguna      |

### 2.2 Pengembangan Halaman Registrasi

Membuat dan memperbaiki halaman registrasi pengguna menggunakan HTML, CSS, dan JavaScript.

Komponen halaman:

- Nama lengkap.
- Email.
- Nomor telepon.
- Password.
- Konfirmasi password.
- Tombol Daftar Sekarang.
- Tautan kembali ke halaman login.

Validasi frontend:

- Seluruh kolom wajib diisi.
- Password minimal 8 karakter.
- Password maksimal 72 byte untuk menyesuaikan batas Bcrypt.
- Konfirmasi password harus sesuai.
- Data dikirim ke backend menggunakan POST dengan format JSON.

File:

- `register.html`
- `css/register.css`
- `js/register.js`

### 2.3 Fitur Tampilkan dan Sembunyikan Password

Menambahkan fitur tombol mata pada halaman registrasi dan login.

Fitur ini memungkinkan pengguna menampilkan atau menyembunyikan password dan mengubah ikon sesuai kondisinya.

Ikon Lucide sempat tidak muncul, kemungkinan karena pemuatan library dari CDN tidak berhasil. Solusi yang disiapkan adalah menggunakan SVG secara langsung sehingga ikon tidak bergantung pada library eksternal maupun koneksi internet.

### 2.4 Pengembangan Halaman Login

Memeriksa dan memperbaiki halaman login agar terintegrasi dengan backend API.

Fitur:

- Input email dan password.
- Validasi input.
- Pengiriman data login menggunakan Fetch API.
- Penerimaan respons JSON dari backend.
- Pengambilan JWT dari respons login.
- Penyimpanan JWT menggunakan `localStorage`.
- Penyimpanan informasi email pengguna.
- Pengalihan ke dashboard setelah login berhasil.
- Penampilan pesan ketika login berhasil atau gagal.

Endpoint: `POST /api/login`

File:

- `login.html`
- `css/login.css`
- `js/login.js`

### 2.5 Integrasi JWT dan Dashboard

Memeriksa penggunaan JSON Web Token (JWT) setelah pengguna berhasil login.

Pekerjaan:

- Mengambil access token dari respons login.
- Menyimpan token ke `localStorage`.
- Mengirim token melalui header Authorization.
- Menggunakan format `Bearer <token>`.
- Memeriksa keberadaan token sebelum dashboard ditampilkan.

Contoh header:

`Authorization: Bearer <JWT_TOKEN>`

### 2.6 Pengembangan Dashboard

Mengembangkan halaman dashboard CORS Testing Portal dengan komponen:

1. Navbar dan informasi pengguna.
2. Tombol Logout.
3. Informasi Frontend Origin.
4. Informasi Backend API.
5. Status autentikasi.
6. Konfigurasi request API.
7. Pemilihan HTTP Method.
8. Input Request Body JSON.
9. Hasil pengujian.
10. Informasi HTTP Status dan Response Time.
11. Response Body.

HTTP Method yang disediakan:

- GET
- POST
- PUT
- PATCH
- DELETE

File:

- `dashboard.html`
- `css/dashboard.css`
- `js/cors.js`

### 2.7 Pemeriksaan Fitur Logout

Memeriksa tombol Logout yang sebelumnya tidak memberikan respons ketika ditekan.

Pemeriksaan mencakup:

- ID tombol Logout pada HTML.
- Pemanggilan file JavaScript.
- Event listener pada tombol.
- Penghapusan token autentikasi.
- Pengalihan kembali ke halaman login.

Proses logout dirancang untuk menghapus:

- `access_token`
- `user_email`
- Token pada `sessionStorage` apabila digunakan.

Setelah data autentikasi dihapus, pengguna diarahkan kembali ke halaman login.

### 2.8 Pengujian CORS Lintas Origin

Mempersiapkan pengujian komunikasi frontend dan backend yang berjalan pada port berbeda.

| Komponen         | Alamat                  |
| ---------------- | ----------------------- |
| Backend API      | `http://127.0.0.1:5000` |
| Frontend Testing | `http://127.0.0.1:5001` |

Pengujian mencakup:

- Request GET, POST, PUT, PATCH, dan DELETE.
- Pengiriman Authorization Bearer JWT.
- Pengiriman Content-Type application/json.
- Pemeriksaan respons HTTP dari backend.

Tujuannya memastikan frontend dapat mengirim request ke backend meskipun keduanya memiliki origin berbeda.

### 2.9 Pemeriksaan Routing dan Static File Flask

Memeriksa konfigurasi Flask agar halaman HTML, CSS, dan JavaScript dapat diakses.

Struktur frontend:

```text
website/
└── client/
    ├── css/
    │   ├── login.css
    │   ├── register.css
    │   └── dashboard.css
    ├── js/
    │   ├── login.js
    │   ├── register.js
    │   └── cors.js
    ├── login.html
    ├── register.html
    └── dashboard.html
```

Pemeriksaan meliputi:

- `template_folder`.
- `static_folder`.
- `static_url_path`.
- Routing halaman login dan dashboard.
- Pemanggilan CSS dan JavaScript melalui URL static.

Ditemukan kendala ketika file JavaScript dipanggil melalui URL dan menghasilkan HTTP 404. Lokasi file atau URL pemanggilan static perlu disesuaikan.

### 2.10 Pemeriksaan Koneksi MySQL

Memeriksa koneksi database melalui library `mysql.connector`.

Kendala yang ditemukan:

`ModuleNotFoundError: No module named 'mysql'`

Kendala ini menunjukkan interpreter Python yang digunakan untuk menjalankan Flask belum menemukan modul MySQL Connector.

`requirements.txt` telah mencantumkan:

`mysql-connector-python==26.7.0`

Perlu dipastikan instalasi dependency dilakukan pada virtual environment yang sama dengan interpreter yang digunakan untuk menjalankan aplikasi.

---

## 3. Kendala yang Ditemukan

| No. | Kendala                                         | Penanganan                                                     |
| --- | ----------------------------------------------- | -------------------------------------------------------------- |
| 1   | Ikon mata password tidak muncul                 | Menyiapkan penggunaan SVG langsung tanpa ketergantungan Lucide |
| 2   | Login mengalami Failed to fetch                 | Memeriksa alamat backend, koneksi, dan konfigurasi CORS        |
| 3   | Dashboard menampilkan HTTP 404                  | Memeriksa routing Flask dan alamat halaman                     |
| 4   | Tombol Logout tidak merespons                   | Memeriksa pemanggilan JavaScript dan event listener            |
| 5   | File `cors.js` menghasilkan HTTP 404            | Memeriksa lokasi file dan URL static                           |
| 6   | MySQL Connector tidak ditemukan                 | Memeriksa virtual environment dan instalasi dependency         |
| 7   | Frontend dan backend berjalan pada port berbeda | Menyiapkan konfigurasi dan pengujian CORS lintas origin        |

---

## 4. Teknologi dan Library yang Digunakan

| Teknologi       | Kegunaan                                 |
| --------------- | ---------------------------------------- |
| Python          | Bahasa pemrograman backend               |
| Flask           | Framework REST API                       |
| MySQL           | Database                                 |
| MySQL Connector | Koneksi Python dengan MySQL              |
| HTML            | Struktur halaman frontend                |
| CSS             | Tampilan antarmuka                       |
| JavaScript      | Interaksi frontend dan request API       |
| Fetch API       | Komunikasi frontend dengan backend       |
| JWT             | Autentikasi berbasis token               |
| Flask-Bcrypt    | Hashing password                         |
| Flask-CORS      | Pengaturan Cross-Origin Resource Sharing |
| Flask-Limiter   | Pembatasan jumlah request                |
| Flask-Talisman  | Pengaturan security headers              |
| SVG             | Menampilkan ikon mata password           |

---

## 5. Hasil Kegiatan

Pekerjaan yang telah dibahas dan dikerjakan:

1. Pemeriksaan struktur autentikasi pengguna.
2. Pemeriksaan endpoint registrasi dan login.
3. Pengembangan halaman registrasi.
4. Pengembangan fitur tampilkan dan sembunyikan password.
5. Pemeriksaan integrasi login dengan JWT.
6. Pengembangan dan pemeriksaan dashboard CORS Testing Portal.
7. Pemeriksaan mekanisme logout.
8. Pemisahan file CSS dan JavaScript berdasarkan halaman.
9. Pemeriksaan konfigurasi routing dan static file Flask.
10. Persiapan pengujian komunikasi frontend dan backend pada port berbeda.

---

## 6. Rencana Pekerjaan Selanjutnya

1. Memastikan seluruh dependency Python terinstal pada virtual environment.
2. Memastikan koneksi MySQL berjalan dengan baik.
3. Memastikan file `cors.js` berhasil dimuat tanpa HTTP 404.
4. Memastikan tombol Logout dapat menghapus JWT dan mengarahkan pengguna kembali ke halaman login.
5. Menguji registrasi pengguna hingga data berhasil tersimpan ke database.
6. Menguji login menggunakan akun yang telah terdaftar.
7. Menguji akses endpoint menggunakan JWT.
8. Melakukan pengujian CORS lintas origin pada port 5000 dan 5001.
9. Menguji seluruh HTTP Method: GET, POST, PUT, PATCH, dan DELETE.
10. Memastikan dashboard tidak dapat diakses tanpa autentikasi.

---

## 7. Kesimpulan

Kegiatan pengembangan hari ini berfokus pada penyempurnaan sistem autentikasi pengguna dan CORS Testing Portal pada proyek Backend API Toko Elektronik.

Pekerjaan mencakup pemeriksaan backend autentikasi, pengembangan halaman registrasi dan login, integrasi JWT, pengembangan dashboard, pemeriksaan logout, serta persiapan pengujian komunikasi lintas origin.

Beberapa kendala teknis masih memerlukan pengujian lanjutan, terutama terkait pemanggilan file JavaScript, koneksi MySQL, dan mekanisme logout. Tahap selanjutnya adalah memastikan seluruh komponen frontend dan backend terintegrasi dengan baik serta melakukan pengujian fungsional secara menyeluruh.
