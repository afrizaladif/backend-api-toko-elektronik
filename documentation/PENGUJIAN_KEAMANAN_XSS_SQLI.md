# Pengujian Keamanan API: XSS dan SQL Injection (SQLi)

Dokumen ini memuat simulasi pengujian, bukti hasil pengujian, dan langkah
pencegahan untuk dua celah keamanan pada API Toko Elektronik:

- **Cross-Site Scripting (XSS)**
- **SQL Injection (SQLi)**

Semua bukti di bawah ini dihasilkan dari pengujian otomatis (`pytest`) dan
pengujian manual menggunakan Flask test client pada aplikasi di repositori ini.

---

## 1. Ringkasan Hasil

| Aspek | Status | Bukti |
| --- | --- | --- |
| Validasi/sanitasi input XSS | Memenuhi | `tests/test_xss.py` |
| Output encoding (JSON + escape HTML di frontend) | Memenuhi | `tests/test_xss.py` |
| Header keamanan & CSP | Memenuhi | `tests/test_xss.py`, header aktual di bawah |
| Query rentan vs query aman (SQLi) | Memenuhi | `tests/test_sqli.py` |
| Parameterized query / prepared statement | Memenuhi | Semua model di `models/` memakai `%s` |
| Bukti pengujian otomatis | Memenuhi | **30 passed** (`pytest -v`) |

Perintah pengujian:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Hasil aktual:

```text
platform win32 -- Python 3.13.5, pytest-9.2.0, pluggy-1.7.0
collected 30 items

tests/test_sqli.py ...............                                       [ 50%]
tests/test_xss.py ...............                                        [100%]

======================= 30 passed, 1 warning in 0.25s ========================
```

> Catatan: warning yang muncul hanya peringatan Flask-Limiter bahwa penyimpanan
> rate limit menggunakan memori (bukan database Redis), bukan kegagalan keamanan.

---

## 2. Cross-Site Scripting (XSS)

### 2.1 Skenario dan payload berbahaya

Pengujian dilakukan pada dua endpoint input utama:

1. `POST /api/register` — endpoint publik yang menerima `nama_user`.
2. `POST /api/produk` — endpoint admin (JWT + role admin) yang menerima
   `nama_produk`.

Payload yang diujikan:

| Payload | Target field | Endpoint |
| --- | --- | --- |
| `<script>alert(1)</script>` | `nama_user` | `POST /api/register` |
| `<img src=x onerror=alert(1)>` | `nama_user` | `POST /api/register` |
| `<svg/onload=alert(1)>` | `nama_user` | `POST /api/register` |
| `<script>alert('xss')</script>` | `nama_produk` | `POST /api/produk` |
| `<img src=x onerror=alert(1)>` | `nama_produk` | `POST /api/produk` |

Contoh request manual:

```bash
# Register dengan payload XSS pada nama_user
curl -s -X POST http://127.0.0.1:5000/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "nama_user": "<script>alert(1)</script>",
    "email": "xss1@example.com",
    "no_telepon": "081234567890",
    "password": "Rahasia123",
    "konfirmasi_password": "Rahasia123"
  }'

# Produk dengan payload XSS pada nama_produk (butuh JWT admin)
curl -s -X POST http://127.0.0.1:5000/api/produk \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{
    "id_produk": "PRD-XSS1",
    "id_merk": "MRK-001",
    "id_kategori": "KAT-001",
    "nama_produk": "<script>alert(\"xss\")</script>",
    "harga_produk": 1000,
    "stok": 1,
    "diskon_produk": 0
  }'
```

### 2.2 Respons sistem saat ini (bukti)

```http
HTTP/1.1 400 Bad Request
Content-Type: application/json

{"message":"Nama mengandung karakter yang tidak diperbolehkan. Silakan periksa kembali.","status":"error"}
```

```http
HTTP/1.1 400 Bad Request
Content-Type: application/json

{"message":"Nama mengandung karakter yang tidak diperbolehkan. Silakan periksa kembali.","status":"error"}
```

```http
HTTP/1.1 400 Bad Request
Content-Type: application/json

{"message":"nama_produk mengandung karakter yang tidak diperbolehkan."}
```

Payload ditolak sebelum menyentuh database, dan payload tidak dipantulkan
kembali (reflected) ke dalam respons.

### 2.3 Langkah mitigasi yang diterapkan

#### a. Sanitasi input — `utils/sanitizer.py`

`sanitize_text()` melakukan normalisasi Unicode (NFC), menghapus karakter
kontrol, memangkas spasi awal/akhir, dan merapikan spasi berulang.
`sanitize_dict()` menerapkan sanitasi ke seluruh field string pada body JSON,
kecuali `password` (agar password tidak berubah dari input pengguna).

#### b. Validasi input ketat

- `controllers/produk_controller.py` → `validate_text()` menolak karakter `<`
  dan `>` serta karakter kontrol.
- `validate_identifier()` hanya mengizinkan `[A-Za-z0-9_-]+` untuk ID.
- `controllers/auth/auth_controller.py` → `validate_nama()` memakai whitelist
  `[A-Za-zÀ-ÿ0-9 .'-]+`, `validate_email()` memakai pola email ketat, dan
  `validate_telepon()` hanya mengizinkan angka serta simbol telepon.
- Field yang tidak dikenal ditolak (`Field tidak dikenal: ...`).

#### c. Output encoding

- API mengembalikan JSON (`Content-Type: application/json`) dengan
  `X-Content-Type-Options: nosniff`.
- Frontend tidak menyisipkan data API sebagai HTML mentah:
  - `website/client/js/activity-logs.js` memakai fungsi `escapeHtml()` untuk
    setiap field dinamis sebelum masuk ke `innerHTML`.
  - Halaman lain memakai `textContent` / DOM API (`createElement`,
    `replaceChildren`), bukan `innerHTML`.
- Inline script di `website/client/register.html` dipindahkan ke
  `website/client/js/register.js` agar halaman patuh CSP `script-src 'self'`.

#### d. Header keamanan — `app.py` (Flask-Talisman)

Header aktual pada halaman utama (`GET /`) dan API (`GET /api/status`):

```http
Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self' http://127.0.0.1:5000 http://localhost:5000; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'
X-Frame-Options: DENY
X-Content-Type-Options: nosniff
Referrer-Policy: no-referrer
```

Halaman dokumentasi Swagger (`/apidocs/`) memiliki CSP khusus yang tetap
membatasi sumber daya:

```http
Content-Security-Policy: default-src 'self'; img-src 'self' data:; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' data: https://fonts.gstatic.com
```

> `'unsafe-inline'` pada `/apidocs/` hanya diperlukan oleh Swagger UI dan
> diterapkan khusus pada endpoint dokumentasi, bukan pada halaman aplikasi.

---

## 3. SQL Injection (SQLi)

### 3.1 Perbandingan query rentan dan query aman

**Query rentan (harus dihindari)** — input pengguna digabung langsung ke string
SQL:

```python
# RENTAN: payload seperti ' OR '1'='1' --  dapat mengubah logika query
email = request.json["email"]
query = f"SELECT * FROM users WHERE email = '{email}'"
cursor.execute(query)
```

**Implementasi aman (sudah dipakai di API)** — parameterized query dengan
placeholder `%s`; nilai dikirim terpisah sebagai parameter sehingga selalu
diperlakukan sebagai data, bukan bagian dari perintah SQL:

```python
# AMAN: nilai email dikirim sebagai parameter
cursor.execute(
    """
    SELECT id_user, nama_user, email, password, role
    FROM users
    WHERE email = %s
    """,
    (email,),
)
```

Untuk operasi `UPDATE` dinamis, nama kolom diambil dari whitelist, sedangkan
nilainya tetap dikirim sebagai parameter (contoh `models/produk.py`):

```python
# Nama kolom hanya dari whitelist, bukan dari input pengguna
assignments = ", ".join(f"{allowed_fields[field]} = %s" for field in fields)
values = [data[field] for field in fields]
values.append(id_produk)

cursor.execute(
    f"UPDATE produk SET {assignments} WHERE id_produk = %s",
    tuple(values),
)
```

### 3.2 Simulasi payload dan bukti hasil

| Payload | Endpoint | Respons aktual |
| --- | --- | --- |
| `' OR '1'='1' -- ` pada `email` | `POST /api/login` | `400` `{"message":"Format email tidak valid.","status":"error"}` |
| `admin@example.com' OR 1=1 -- ` pada `email` | `POST /api/login` | `400` `{"message":"Format email tidak valid.","status":"error"}` |
| `admin@example.com'--` pada `email` | `POST /api/login` | `400` `{"message":"Format email tidak valid.","status":"error"}` |
| `admin@example.com' UNION SELECT 1,2,3,4,5 -- ` | `POST /api/login` | `400` `{"message":"Format email tidak valid.","status":"error"}` |
| `' OR '1'='1' -- ` pada `password` | `POST /api/login` | `401` `{"message":"Email atau password salah.","status":"error"}` |
| `PROD-001' OR '1'='1` pada path | `GET /api/produk/{id}` | `400` `{"message":"id_produk hanya boleh berisi huruf, angka, tanda hubung, dan underscore"}` |
| `PROD-001'--` pada path | `GET /api/produk/{id}` | `400` pesan validasi identifier yang sama |
| `PROD-001'UNION--` pada path | `GET /api/produk/{id}` | `400` pesan validasi identifier yang sama |

Contoh request manual:

```bash
# SQLi pada field email login
curl -s -X POST http://127.0.0.1:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{"email": "'"'"' OR '"'"'1'"'"'='"'"'1'"'"' -- ", "password": "Password123"}'

# SQLi pada field password login (query tetap parameterized)
curl -s -X POST http://127.0.0.1:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@example.com", "password": "'"'"' OR '"'"'1'"'"'='"'"'1'"'"' -- "}'

# SQLi pada path parameter produk
curl -s "http://127.0.0.1:5000/api/produk/PROD-001%27%20OR%20%271%27%3D%271" \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

#### Bukti parameterized query pada database

`tests/test_sqli.py::test_parameterized_query_blocks_tautology` membuat tabel
sementara `sqli_demo` berisi satu baris `admin@example.com`, lalu membandingkan
kedua pendekatan dengan payload `' OR '1'='1' -- `:

| Pendekatan | Query yang dieksekusi | Jumlah baris |
| --- | --- | --- |
| Rentan (interpolasi string) | `SELECT COUNT(*) FROM sqli_demo WHERE email = '' OR '1'='1' -- '` | **1** (bocor) |
| Aman (parameterized) | `SELECT COUNT(*) FROM sqli_demo WHERE email = %s` dengan parameter payload | **0** (aman) |

Test ini **PASSED**, membuktikan payload hanya menjadi data biasa pada query
parameterized.

### 3.3 Langkah mitigasi yang diterapkan

1. **Parameterized query / prepared statement** di seluruh model
   (`models/users.py`, `models/produk.py`, `models/merk.py`,
   `models/kategori.py`, `models/supplier.py`, `models/supply.py`,
   `models/detail_supply.py`, `models/pembelian.py`,
   `models/detail_pembelian.py`, `models/unit_produk.py`,
   `models/activity_log.py`): semua nilai input dikirim lewat placeholder `%s`
   dan parameter tuple/list.
2. **Whitelist nama kolom** untuk query `UPDATE` dinamis (`allowed_fields` di
   setiap model, `ALLOWED_FIELDS` di `models/users.py`).
3. **Whitelist nama tabel** pada `models/admin_data.py`: nama tabel diambil
   dari konstanta `DELETE_ORDER` yang berisi nama tabel statis, bukan input
   pengguna.
4. **Validasi input sebelum query**:
   - `validate_identifier()` menolak karakter kutip, spasi, dan simbol SQL pada
     ID path.
   - `validate_email()` menolak payload SQLi pada field email.
   - Tipe data angka (`harga_produk`, `stok`, `diskon_produk`) divalidasi
     sebagai angka, bukan string.
5. **Pesan error tidak membocorkan detail SQL**: error database ditangani dan
   dikembalikan sebagai pesan umum (`500`), bukan pesan query mentah.
6. **Pengujian statis** (`test_all_model_queries_are_parameterized_or_static_constants`)
   memastikan tidak ada `cursor.execute()` dengan f-string/concatenation/
   `format()` selain pola whitelist yang telah disetujui.

---

## 4. Daftar Pengujian Otomatis

| File | Cakupan |
| --- | --- |
| `tests/conftest.py` | Fixture Flask test client, JWT admin, koneksi database |
| `tests/test_xss.py` | Payload XSS di register & produk, sanitasi, CSP dan header keamanan, output encoding frontend, tidak ada inline script |
| `tests/test_sqli.py` | Payload SQLi di login & path produk, bukti parameterized query pada database, pemeriksaan statis model |

Menjalankan ulang pengujian:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Jika database tidak sedang aktif, pengujian yang membutuhkan database akan
otomatis di-skip, sedangkan pengujian validasi input dan header tetap berjalan.
Rate limiter dinonaktifkan hanya di dalam fixture pengujian (`limiter.enabled =
False`) agar banyak payload dapat diuji dalam satu sesi.

---

## 5. Kesimpulan

API Toko Elektronik **sudah memenuhi** ketentuan mitigasi dan pengujian XSS
maupun SQL Injection:

- Payload XSS (`<script>`, `<img onerror>`, `<svg onload>`) ditolak dengan
  `400 Bad Request`, input disanitasi/direkayasa ulang sesuai aturan validasi,
  output di-encode aman di frontend, dan header CSP/keamanan aktif.
- Payload SQLi ditolak oleh validasi input, dan seluruh query database memakai
  parameterized query sehingga payload yang lolos validasi pun hanya menjadi
  data biasa (dibuktikan pada pengujian tabel sementara).
- Bukti pengujian tersedia sebagai kode tes yang dapat dijalankan ulang di
  `tests/test_xss.py` dan `tests/test_sqli.py` dengan hasil **30 passed**.
