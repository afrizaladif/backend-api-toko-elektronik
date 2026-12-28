// =====================================
// KONFIGURASI API
// =====================================

export const API_URL = 'http://127.0.0.1:5000/api/produk';

export const METHODS_WITH_ID = ['PUT', 'PATCH', 'DELETE'];

export const METHODS_WITH_BODY = ['POST', 'PUT', 'PATCH'];

// =====================================
// INFORMASI TIAP METHOD
// =====================================

export const METHOD_INFO = {
  GET: {
    short: 'GET mengambil daftar produk dari backend.',
    description: 'Mengambil seluruh data produk yang tersedia.',
  },
  POST: {
    short: 'POST menambahkan produk baru dengan Request Body JSON.',
    description:
      'Menambahkan produk baru (khusus admin). Wajib mengirim seluruh field produk.',
  },
  PUT: {
    short: 'PUT mengganti seluruh data produk berdasarkan ID.',
    description:
      'Mengganti seluruh data produk berdasarkan ID (khusus admin). Wajib mengirim seluruh field produk.',
  },
  PATCH: {
    short: 'PATCH memperbarui sebagian field produk berdasarkan ID.',
    description:
      'Memperbarui sebagian field produk berdasarkan ID (khusus admin). Cukup kirim field yang ingin diubah.',
  },
  DELETE: {
    short: 'DELETE menghapus produk berdasarkan ID.',
    description:
      'Menghapus produk berdasarkan ID yang dimasukkan (khusus admin).',
  },
};

// =====================================
// CONTOH REQUEST BODY SESUAI BACKEND
// =====================================

export const BODY_EXAMPLES = {
  POST: {
    id_produk: 'PRD006',
    id_merk: 'MRK001',
    id_kategori: 'KAT001',
    nama_produk: 'Samsung Galaxy A56',
    harga_produk: 5999000,
    stok: 10,
    diskon_produk: 5,
  },
  PUT: {
    id_merk: 'MRK001',
    id_kategori: 'KAT001',
    nama_produk: 'Samsung Galaxy A56',
    harga_produk: 5999000,
    stok: 10,
    diskon_produk: 5,
  },
  PATCH: {
    stok: 8,
  },
};
