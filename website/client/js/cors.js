document.addEventListener('DOMContentLoaded', () => {
  // ======================================
  // KONFIGURASI API
  // ======================================

  const API_BASE_URL = 'http://127.0.0.1:5000';

  // ======================================
  // KATALOG ENDPOINT API
  // ======================================

  const ENDPOINT_CATALOG = [
    // --------------------------------------
    // SISTEM
    // --------------------------------------
    {
      id: 'status-backend',
      group: 'Sistem',
      label: 'Status Backend',
      path: '/api/status',
      methods: {
        GET: {
          label: 'Cek status backend',
          description: 'Memeriksa apakah backend API sedang aktif.',
        },
      },
    },
    {
      id: 'cors-test',
      group: 'Sistem',
      label: 'Pengujian CORS',
      path: '/api/cors-test',
      methods: {
        GET: {
          label: 'Pengujian CORS',
          description: 'Menguji apakah konfigurasi CORS backend berjalan.',
        },
      },
    },
    {
      id: 'test-db',
      group: 'Sistem',
      label: 'Cek Koneksi Database',
      path: '/test-db',
      methods: {
        GET: {
          label: 'Cek koneksi database',
          description: 'Memeriksa koneksi backend ke database MySQL.',
        },
      },
    },

    // --------------------------------------
    // ADMIN
    // --------------------------------------
    {
      id: 'admin-reset-data',
      group: 'Admin',
      label: 'Hapus Semua Data',
      path: '/api/admin/reset-data',
      methods: {
        DELETE: {
          label: 'Reset semua data',
          description:
            'Menghapus seluruh data master, transaksi, dan activity log tanpa perlu ID. Akun admin yang sedang login dipertahankan (khusus admin).',
        },
      },
    },

    // --------------------------------------
    // AUTENTIKASI
    // --------------------------------------
    {
      id: 'auth-register',
      group: 'Autentikasi',
      label: 'Registrasi Customer',
      path: '/api/register',
      methods: {
        POST: {
          label: 'Registrasi customer',
          description: 'Mendaftarkan akun customer baru.',
          body: {
            nama_user: 'Budi Santoso',
            email: 'budi@example.com',
            no_telepon: '081234567890',
            password: 'rahasia123',
            konfirmasi_password: 'rahasia123',
          },
        },
      },
    },
    {
      id: 'auth-login',
      group: 'Autentikasi',
      label: 'Login Pengguna',
      path: '/api/login',
      methods: {
        POST: {
          label: 'Login pengguna',
          description: 'Login menggunakan email dan password untuk mendapat JWT.',
          body: {
            email: 'budi@example.com',
            password: 'rahasia123',
          },
        },
      },
    },
    {
      id: 'auth-admin-register',
      group: 'Autentikasi',
      label: 'Registrasi Admin',
      path: '/api/admin/register',
      methods: {
        POST: {
          label: 'Registrasi admin baru',
          description: 'Mendaftarkan akun admin baru (khusus admin).',
          body: {
            nama_user: 'Admin Baru',
            email: 'admin@example.com',
            password: 'rahasia123',
            no_telepon: '081234567890',
          },
        },
      },
    },

    // --------------------------------------
    // USERS
    // --------------------------------------
    {
      id: 'users-list',
      group: 'Users',
      label: 'Daftar Pengguna',
      path: '/api/users',
      methods: {
        GET: {
          label: 'Ambil semua pengguna',
          description: 'Mengambil seluruh data pengguna (khusus admin).',
        },
        POST: {
          label: 'Tambah pengguna',
          description: 'Menambahkan pengguna customer baru.',
          body: {
            nama_user: 'Budi Santoso',
            email: 'budi@example.com',
            password: 'rahasia123',
            no_telepon: '081234567890',
          },
        },
        DELETE: {
          label: 'Hapus semua pengguna',
          description:
            'Menghapus seluruh data pengguna kecuali akun admin yang sedang login (khusus admin).',
        },
      },
    },
    {
      id: 'users-detail',
      group: 'Users',
      label: 'Pengguna berdasarkan ID',
      path: '/api/users/{id_user}',
      param: {
        name: 'id_user',
        label: 'ID Pengguna',
        example: 'USR001',
      },
      methods: {
        GET: {
          label: 'Ambil pengguna berdasarkan ID',
          description:
            'Mengambil detail satu pengguna berdasarkan ID. Customer hanya dapat melihat data miliknya sendiri.',
        },
        PUT: {
          label: 'Ubah seluruh data pengguna',
          description:
            'Mengganti seluruh data pengguna. Customer hanya dapat mengubah data miliknya sendiri.',
          body: {
            nama_user: 'Budi Santoso',
            email: 'budi@example.com',
            password: 'rahasia456',
            no_telepon: '081234567891',
          },
        },
        PATCH: {
          label: 'Ubah sebagian data pengguna',
          description:
            'Memperbarui sebagian field data pengguna. Customer hanya dapat mengubah data miliknya sendiri.',
          body: {
            nama_user: 'Budi Santoso Baru',
          },
        },
        DELETE: {
          label: 'Hapus pengguna',
          description: 'Menghapus pengguna berdasarkan ID (khusus admin).',
        },
      },
    },

    // --------------------------------------
    // PRODUK
    // --------------------------------------
    {
      id: 'produk-list',
      group: 'Produk',
      label: 'Daftar Produk',
      path: '/api/produk',
      methods: {
        GET: {
          label: 'Ambil semua produk',
          description: 'Mengambil seluruh data produk yang tersedia.',
        },
        POST: {
          label: 'Tambah produk',
          description: 'Menambahkan data produk baru (khusus admin).',
          body: {
            id_produk: 'PRD006',
            id_merk: 'MRK001',
            id_kategori: 'KAT001',
            nama_produk: 'Samsung Galaxy A56',
            harga_produk: 5999000,
            stok: 10,
            diskon_produk: 5,
          },
        },
        DELETE: {
          label: 'Hapus semua produk',
          description: 'Menghapus seluruh data produk tanpa perlu ID (khusus admin).',
        },
      },
    },
    {
      id: 'produk-detail',
      group: 'Produk',
      label: 'Produk berdasarkan ID',
      path: '/api/produk/{id_produk}',
      param: {
        name: 'id_produk',
        label: 'ID Produk',
        example: 'PRD001',
      },
      methods: {
        GET: {
          label: 'Ambil produk berdasarkan ID',
          description: 'Mengambil detail satu produk berdasarkan ID.',
        },
        PUT: {
          label: 'Ubah seluruh data produk',
          description: 'Mengganti seluruh data produk (khusus admin).',
          body: {
            id_merk: 'MRK001',
            id_kategori: 'KAT001',
            nama_produk: 'Samsung Galaxy A56',
            harga_produk: 5999000,
            stok: 10,
            diskon_produk: 5,
          },
        },
        PATCH: {
          label: 'Ubah sebagian data produk',
          description: 'Memperbarui sebagian field produk (khusus admin).',
          body: {
            stok: 8,
          },
        },
        DELETE: {
          label: 'Hapus produk',
          description: 'Menghapus produk berdasarkan ID (khusus admin).',
        },
      },
    },

    // --------------------------------------
    // KATEGORI
    // --------------------------------------
    {
      id: 'kategori-list',
      group: 'Kategori',
      label: 'Daftar Kategori',
      path: '/api/kategori',
      methods: {
        GET: {
          label: 'Ambil semua kategori',
          description: 'Mengambil seluruh data kategori produk.',
        },
        POST: {
          label: 'Tambah kategori',
          description: 'Menambahkan kategori produk baru (khusus admin).',
          body: {
            id_kategori: 'KAT006',
            nama_kategori: 'Audio',
          },
        },
        DELETE: {
          label: 'Hapus semua kategori',
          description: 'Menghapus seluruh data kategori tanpa perlu ID (khusus admin).',
        },
      },
    },
    {
      id: 'kategori-detail',
      group: 'Kategori',
      label: 'Kategori berdasarkan ID',
      path: '/api/kategori/{id_kategori}',
      param: {
        name: 'id_kategori',
        label: 'ID Kategori',
        example: 'KAT001',
      },
      methods: {
        GET: {
          label: 'Ambil kategori berdasarkan ID',
          description: 'Mengambil detail satu kategori berdasarkan ID.',
        },
        PUT: {
          label: 'Ubah nama kategori',
          description: 'Mengganti nama kategori (khusus admin).',
          body: {
            nama_kategori: 'Perangkat Audio',
          },
        },
        PATCH: {
          label: 'Ubah sebagian data kategori',
          description: 'Memperbarui sebagian data kategori (khusus admin).',
          body: {
            nama_kategori: 'Perangkat Audio',
          },
        },
        DELETE: {
          label: 'Hapus kategori',
          description: 'Menghapus kategori berdasarkan ID (khusus admin).',
        },
      },
    },

    // --------------------------------------
    // MERK
    // --------------------------------------
    {
      id: 'merk-list',
      group: 'Merk',
      label: 'Daftar Merk',
      path: '/api/merk',
      methods: {
        GET: {
          label: 'Ambil semua merk',
          description: 'Mengambil seluruh data merk produk.',
        },
        POST: {
          label: 'Tambah merk',
          description: 'Menambahkan merk produk baru (khusus admin).',
          body: {
            id_merk: 'MRK006',
            nama_merk: 'Sony',
          },
        },
        DELETE: {
          label: 'Hapus semua merk',
          description: 'Menghapus seluruh data merk tanpa perlu ID (khusus admin).',
        },
      },
    },
    {
      id: 'merk-detail',
      group: 'Merk',
      label: 'Merk berdasarkan ID',
      path: '/api/merk/{id_merk}',
      param: {
        name: 'id_merk',
        label: 'ID Merk',
        example: 'MRK001',
      },
      methods: {
        GET: {
          label: 'Ambil merk berdasarkan ID',
          description: 'Mengambil detail satu merk berdasarkan ID.',
        },
        PUT: {
          label: 'Ubah seluruh data merk',
          description: 'Mengganti seluruh data merk (khusus admin).',
          body: {
            id_merk: 'MRK001',
            nama_merk: 'Samsung',
          },
        },
        PATCH: {
          label: 'Ubah sebagian data merk',
          description: 'Memperbarui sebagian data merk (khusus admin).',
          body: {
            nama_merk: 'Sony Electronics',
          },
        },
        DELETE: {
          label: 'Hapus merk',
          description: 'Menghapus merk berdasarkan ID (khusus admin).',
        },
      },
    },

    // --------------------------------------
    // SUPPLIER
    // --------------------------------------
    {
      id: 'supplier-list',
      group: 'Supplier',
      label: 'Daftar Supplier',
      path: '/api/supplier',
      methods: {
        GET: {
          label: 'Ambil semua supplier',
          description: 'Mengambil seluruh data supplier (khusus admin).',
        },
        POST: {
          label: 'Tambah supplier',
          description: 'Menambahkan data supplier baru (khusus admin).',
          body: {
            id_supplier: 'SUP006',
            nama_supplier: 'PT Sumber Elektronik',
            alamat_supplier: 'Jl. Merdeka No. 10',
            no_telpon_supplier: '081234567892',
          },
        },
        DELETE: {
          label: 'Hapus semua supplier',
          description: 'Menghapus seluruh data supplier tanpa perlu ID (khusus admin).',
        },
      },
    },
    {
      id: 'supplier-detail',
      group: 'Supplier',
      label: 'Supplier berdasarkan ID',
      path: '/api/supplier/{id_supplier}',
      param: {
        name: 'id_supplier',
        label: 'ID Supplier',
        example: 'SUP001',
      },
      methods: {
        GET: {
          label: 'Ambil supplier berdasarkan ID',
          description: 'Mengambil detail satu supplier berdasarkan ID.',
        },
        PUT: {
          label: 'Ubah seluruh data supplier',
          description: 'Mengganti seluruh data supplier (khusus admin).',
          body: {
            nama_supplier: 'PT Sumber Elektronik',
            alamat_supplier: 'Jl. Merdeka No. 10',
            no_telpon_supplier: '081234567892',
          },
        },
        PATCH: {
          label: 'Ubah sebagian data supplier',
          description: 'Memperbarui sebagian data supplier (khusus admin).',
          body: {
            alamat_supplier: 'Jl. Pahlawan No. 20',
          },
        },
        DELETE: {
          label: 'Hapus supplier',
          description: 'Menghapus supplier berdasarkan ID (khusus admin).',
        },
      },
    },

    // --------------------------------------
    // SUPPLY
    // --------------------------------------
    {
      id: 'supply-list',
      group: 'Supply',
      label: 'Daftar Supply',
      path: '/api/supply',
      methods: {
        GET: {
          label: 'Ambil semua supply',
          description: 'Mengambil seluruh data supply (khusus admin).',
        },
        POST: {
          label: 'Tambah supply',
          description: 'Menambahkan data supply baru (khusus admin).',
          body: {
            id_supply: 'SUPPLY006',
            id_supplier: 'SUP001',
            tanggal_supply: '2026-10-29 09:00:00',
          },
        },
        DELETE: {
          label: 'Hapus semua supply',
          description: 'Menghapus seluruh data supply tanpa perlu ID (khusus admin).',
        },
      },
    },
    {
      id: 'supply-detail',
      group: 'Supply',
      label: 'Supply berdasarkan ID',
      path: '/api/supply/{id_supply}',
      param: {
        name: 'id_supply',
        label: 'ID Supply',
        example: 'SUPPLY001',
      },
      methods: {
        GET: {
          label: 'Ambil supply berdasarkan ID',
          description: 'Mengambil detail satu supply berdasarkan ID.',
        },
        PUT: {
          label: 'Ubah seluruh data supply',
          description: 'Mengganti seluruh data supply (khusus admin).',
          body: {
            id_supplier: 'SUP001',
            tanggal_supply: '2026-10-29 09:00:00',
          },
        },
        PATCH: {
          label: 'Ubah sebagian data supply',
          description: 'Memperbarui sebagian data supply (khusus admin).',
          body: {
            tanggal_supply: '2026-10-30 10:00:00',
          },
        },
        DELETE: {
          label: 'Hapus supply',
          description: 'Menghapus supply berdasarkan ID (khusus admin).',
        },
      },
    },

    // --------------------------------------
    // DETAIL SUPPLY
    // --------------------------------------
    {
      id: 'detail-supply-list',
      group: 'Detail Supply',
      label: 'Daftar Detail Supply',
      path: '/api/detail-supply/',
      methods: {
        GET: {
          label: 'Ambil semua detail supply',
          description: 'Mengambil seluruh data detail supply (khusus admin).',
        },
        POST: {
          label: 'Tambah detail supply',
          description: 'Menambahkan data detail supply baru (khusus admin).',
          body: {
            id_detail_supply: 'DS006',
            id_supply: 'SUPPLY001',
            id_produk: 'PRD001',
            jumlah_supply: 5,
          },
        },
        DELETE: {
          label: 'Hapus semua detail supply',
          description: 'Menghapus seluruh data detail supply tanpa perlu ID (khusus admin).',
        },
      },
    },
    {
      id: 'detail-supply-detail',
      group: 'Detail Supply',
      label: 'Detail Supply berdasarkan ID',
      path: '/api/detail-supply/{id_detail_supply}',
      param: {
        name: 'id_detail_supply',
        label: 'ID Detail Supply',
        example: 'DS001',
      },
      methods: {
        GET: {
          label: 'Ambil detail supply berdasarkan ID',
          description: 'Mengambil detail satu data detail supply.',
        },
        PUT: {
          label: 'Ubah seluruh data detail supply',
          description: 'Mengganti seluruh data detail supply (khusus admin).',
          body: {
            id_detail_supply: 'DS001',
            id_supply: 'SUPPLY001',
            id_produk: 'PRD001',
            jumlah_supply: 5,
          },
        },
        PATCH: {
          label: 'Ubah sebagian data detail supply',
          description: 'Memperbarui sebagian data detail supply (khusus admin).',
          body: {
            jumlah_supply: 6,
          },
        },
        DELETE: {
          label: 'Hapus detail supply',
          description: 'Menghapus detail supply berdasarkan ID (khusus admin).',
        },
      },
    },

    // --------------------------------------
    // UNIT PRODUK
    // --------------------------------------
    {
      id: 'unit-produk-list',
      group: 'Unit Produk',
      label: 'Daftar Unit Produk',
      path: '/api/unit_produk',
      methods: {
        GET: {
          label: 'Ambil semua unit produk',
          description: 'Mengambil seluruh data unit produk (khusus admin).',
        },
        POST: {
          label: 'Tambah unit produk',
          description: 'Menambahkan unit produk baru (khusus admin).',
          body: {
            kode_serial: 'SRL006',
            id_detail_supply: 'DS001',
            id_produk: 'PRD001',
            status: 'Tersedia',
          },
        },
        DELETE: {
          label: 'Hapus semua unit produk',
          description: 'Menghapus seluruh data unit produk tanpa perlu ID (khusus admin).',
        },
      },
    },
    {
      id: 'unit-produk-detail',
      group: 'Unit Produk',
      label: 'Unit Produk berdasarkan Kode Serial',
      path: '/api/unit_produk/{kode_serial}',
      param: {
        name: 'kode_serial',
        label: 'Kode Serial',
        example: 'SRL001',
      },
      methods: {
        GET: {
          label: 'Ambil unit produk berdasarkan kode serial',
          description: 'Mengambil detail unit produk berdasarkan kode serial.',
        },
        PUT: {
          label: 'Ubah seluruh data unit produk',
          description: 'Mengganti seluruh data unit produk (khusus admin).',
          body: {
            id_detail_supply: 'DS001',
            id_produk: 'PRD001',
            status: 'Tersedia',
          },
        },
        PATCH: {
          label: 'Ubah sebagian data unit produk',
          description: 'Memperbarui sebagian data unit produk (khusus admin).',
          body: {
            status: 'Terjual',
          },
        },
        DELETE: {
          label: 'Hapus unit produk',
          description: 'Menghapus unit produk berdasarkan kode serial (khusus admin).',
        },
      },
    },

    // --------------------------------------
    // PEMBELIAN
    // --------------------------------------
    {
      id: 'pembelian-list',
      group: 'Pembelian',
      label: 'Daftar Pembelian',
      path: '/api/pembelian',
      methods: {
        GET: {
          label: 'Ambil semua pembelian',
          description: 'Mengambil seluruh data transaksi pembelian.',
        },
        POST: {
          label: 'Buat pembelian',
          description: 'Membuat transaksi pembelian baru (khusus customer).',
          body: {
            id_pembelian: 'BL006',
            id_customer: 'CUS001',
            tanggal_pembelian: '2026-10-29 10:00:00',
            total_harga: 5499000,
            tipe_diskon: 0,
          },
        },
        DELETE: {
          label: 'Hapus semua pembelian',
          description: 'Menghapus seluruh data pembelian tanpa perlu ID (khusus admin).',
        },
      },
    },
    {
      id: 'pembelian-detail',
      group: 'Pembelian',
      label: 'Pembelian berdasarkan ID',
      path: '/api/pembelian/{id_pembelian}',
      param: {
        name: 'id_pembelian',
        label: 'ID Pembelian',
        example: 'BL001',
      },
      methods: {
        GET: {
          label: 'Ambil pembelian berdasarkan ID',
          description: 'Mengambil detail transaksi pembelian berdasarkan ID.',
        },
        PUT: {
          label: 'Ubah seluruh data pembelian',
          description: 'Mengganti seluruh data pembelian (khusus admin).',
          body: {
            id_customer: 'CUS001',
            tanggal_pembelian: '2026-10-29 10:00:00',
            total_harga: 5499000,
            tipe_diskon: 0,
          },
        },
        PATCH: {
          label: 'Ubah sebagian data pembelian',
          description: 'Memperbarui sebagian data pembelian (khusus admin).',
          body: {
            total_harga: 5399000,
          },
        },
        DELETE: {
          label: 'Hapus pembelian',
          description: 'Menghapus transaksi pembelian (khusus admin).',
        },
      },
    },

    // --------------------------------------
    // DETAIL PEMBELIAN
    // --------------------------------------
    {
      id: 'detail-pembelian-list',
      group: 'Detail Pembelian',
      label: 'Daftar Detail Pembelian',
      path: '/api/detail_pembelian',
      methods: {
        GET: {
          label: 'Ambil semua detail pembelian',
          description: 'Mengambil seluruh data detail pembelian.',
        },
        POST: {
          label: 'Buat detail pembelian',
          description: 'Membuat detail pembelian baru (khusus customer).',
          body: {
            id_detail_pembelian: 'DPB006',
            id_pembelian: 'BL001',
            kode_serial: 'SRL001',
            harga_beli: 5499000,
            jumlah_pembelian: 1,
            diskon_pembelian: 5,
          },
        },
        DELETE: {
          label: 'Hapus semua detail pembelian',
          description: 'Menghapus seluruh data detail pembelian tanpa perlu ID (khusus admin).',
        },
      },
    },
    {
      id: 'detail-pembelian-detail',
      group: 'Detail Pembelian',
      label: 'Detail Pembelian berdasarkan ID',
      path: '/api/detail_pembelian/{id_detail_pembelian}',
      param: {
        name: 'id_detail_pembelian',
        label: 'ID Detail Pembelian',
        example: 'DPB001',
      },
      methods: {
        GET: {
          label: 'Ambil detail pembelian berdasarkan ID',
          description: 'Mengambil detail pembelian berdasarkan ID.',
        },
        PUT: {
          label: 'Ubah seluruh data detail pembelian',
          description: 'Mengganti seluruh data detail pembelian (khusus admin).',
          body: {
            id_pembelian: 'BL001',
            kode_serial: 'SRL001',
            harga_beli: 5499000,
            jumlah_pembelian: 1,
            diskon_pembelian: 5,
          },
        },
        PATCH: {
          label: 'Ubah sebagian data detail pembelian',
          description: 'Memperbarui sebagian data detail pembelian (khusus admin).',
          body: {
            diskon_pembelian: 7,
          },
        },
        DELETE: {
          label: 'Hapus detail pembelian',
          description: 'Menghapus detail pembelian berdasarkan ID (khusus admin).',
        },
      },
    },

    // --------------------------------------
    // ACTIVITY LOG
    // --------------------------------------
    {
      id: 'activity-log-list',
      group: 'Activity Log',
      label: 'Daftar Activity Log',
      path: '/api/activity-logs',
      methods: {
        GET: {
          label: 'Ambil semua activity log',
          description: 'Mengambil seluruh riwayat aktivitas API (khusus admin).',
        },
        DELETE: {
          label: 'Hapus semua activity log',
          description: 'Menghapus seluruh riwayat aktivitas API tanpa perlu ID (khusus admin).',
        },
      },
    },
    {
      id: 'activity-log-user',
      group: 'Activity Log',
      label: 'Activity Log berdasarkan User',
      path: '/api/activity-logs/user/{id_user}',
      param: {
        name: 'id_user',
        label: 'ID Pengguna',
        example: 'USR001',
      },
      methods: {
        GET: {
          label: 'Ambil activity log berdasarkan user',
          description: 'Mengambil riwayat aktivitas API milik satu pengguna.',
        },
      },
    },
  ];

  // ======================================
  // AMBIL ELEMENT HTML
  // ======================================

  const corsForm = document.getElementById('corsForm');
  const endpointSelect = document.getElementById('endpoint');
  const methodSelect = document.getElementById('method');
  const methodHint = document.getElementById('methodHint');
  const endpointPreview = document.getElementById('endpointPreview');
  const endpointMethodBadge = document.getElementById('endpointMethodBadge');
  const resolvedEndpoint = document.getElementById('resolvedEndpoint');
  const endpointDescription = document.getElementById('endpointDescription');
  const paramGroup = document.getElementById('paramGroup');
  const paramLabel = document.getElementById('paramLabel');
  const pathParamInput = document.getElementById('pathParam');
  const paramHelp = document.getElementById('paramHelp');
  const bodyInput = document.getElementById('requestBody');
  const bodyGroup = document.getElementById('bodyGroup');
  const bodyHint = document.getElementById('bodyHint');
  const fillExampleButton = document.getElementById('fillExampleButton');
  const testButton = document.getElementById('testButton');
  const buttonLabel = document.getElementById('buttonLabel');
  const methodButtons = Array.from(
    document.querySelectorAll('#methodPicker .method-option'),
  );
  const requestTag = document.getElementById('requestTag');
  const frontendOrigin = document.getElementById('frontendOrigin');
  const resultBox = document.getElementById('result');
  const responseBox = document.getElementById('response');
  const httpStatus = document.getElementById('httpStatus');
  const responseTime = document.getElementById('responseTime');
  const responseTimeCard = document.getElementById('responseTimeCard');
  const usedMethod = document.getElementById('usedMethod');
  const copyResponseButton = document.getElementById('copyResponseButton');

  // ======================================
  // VALIDASI ELEMENT
  // ======================================

  const requiredElements = [
    corsForm,
    endpointSelect,
    methodSelect,
    methodHint,
    endpointPreview,
    endpointMethodBadge,
    resolvedEndpoint,
    endpointDescription,
    paramGroup,
    paramLabel,
    pathParamInput,
    paramHelp,
    bodyInput,
    bodyGroup,
    bodyHint,
    fillExampleButton,
    testButton,
    buttonLabel,
    resultBox,
    responseBox,
    httpStatus,
    responseTime,
    usedMethod,
    responseTimeCard,
    copyResponseButton,
  ];

  if (requiredElements.some((element) => !element)) {
    console.error(
      'Elemen HTML tidak ditemukan. Periksa ID pada dashboard.html.',
    );

    return;
  }

  // ======================================
  // INFORMASI FRONTEND ORIGIN
  // ======================================

  if (frontendOrigin) {
    frontendOrigin.textContent = window.location.origin;
  }

  // ======================================
  // HELPER ENDPOINT & METHOD
  // ======================================

  function getSelectedEndpoint() {
    return ENDPOINT_CATALOG.find(
      (endpoint) => endpoint.id === endpointSelect.value,
    );
  }

  function getSelectedMethodDefinition(endpoint, method) {
    if (!endpoint || !endpoint.methods) return null;

    return endpoint.methods[method] || null;
  }

  function getBodyExample(methodDefinition) {
    if (!methodDefinition || !methodDefinition.body) return '';

    return JSON.stringify(methodDefinition.body, null, 4);
  }

  function buildEndpointPath(endpoint, paramValue = '') {
    if (!endpoint.param) return endpoint.path;

    const placeholder = `{${endpoint.param.name}}`;
    const cleanValue = String(paramValue).trim();

    if (!cleanValue) return endpoint.path;

    return endpoint.path.replace(
      placeholder,
      encodeURIComponent(cleanValue),
    );
  }

  function buildFullUrl(endpoint, paramValue = '') {
    return `${API_BASE_URL}${buildEndpointPath(endpoint, paramValue)}`;
  }

  // ======================================
  // MENGISI DROPDOWN ENDPOINT
  // ======================================

  function populateEndpointOptions() {
    const groupedEndpoints = new Map();

    ENDPOINT_CATALOG.forEach((endpoint) => {
      if (!groupedEndpoints.has(endpoint.group)) {
        groupedEndpoints.set(endpoint.group, []);
      }

      groupedEndpoints.get(endpoint.group).push(endpoint);
    });

    endpointSelect.replaceChildren();

    groupedEndpoints.forEach((endpoints, groupName) => {
      const optgroup = document.createElement('optgroup');
      optgroup.label = groupName;

      endpoints.forEach((endpoint) => {
        const option = document.createElement('option');
        option.value = endpoint.id;
        option.textContent = `${endpoint.label} — ${endpoint.path}`;
        optgroup.appendChild(option);
      });

      endpointSelect.appendChild(optgroup);
    });
  }

  // ======================================
  // MENGISI DROPDOWN METHOD
  // ======================================

  function updateMethodPicker() {
    if (!methodButtons.length) return;

    const availableMethods = Array.from(methodSelect.options).map(
      (option) => option.value,
    );

    methodButtons.forEach((button) => {
      const method = button.dataset.method;
      const isAvailable = availableMethods.includes(method);
      const isActive = isAvailable && method === methodSelect.value;

      button.disabled = !isAvailable;
      button.classList.toggle('active', isActive);
      button.setAttribute('aria-pressed', String(isActive));
      button.title = isAvailable
        ? `Gunakan method ${method}`
        : `Method ${method} tidak tersedia untuk endpoint ini`;
    });
  }

  function populateMethodOptions(endpoint, preferredMethod = '') {
    methodSelect.replaceChildren();

    if (!endpoint) {
      updateMethodPicker();
      return;
    }

    const methodNames = Object.keys(endpoint.methods);

    methodNames.forEach((methodName) => {
      const methodDefinition = endpoint.methods[methodName];

      const option = document.createElement('option');
      option.value = methodName;
      option.textContent = `${methodName} — ${methodDefinition.label}`;

      methodSelect.appendChild(option);
    });

    if (methodNames.includes(preferredMethod)) {
      methodSelect.value = preferredMethod;
    } else {
      methodSelect.value = methodNames[0];
    }

    updateMethodPicker();
  }

  // ======================================
  // SINKRONISASI TAMPILAN REQUEST
  // ======================================

  function syncRequestUI(options = {}) {
    const { clearBody = false, clearParam = false } = options;

    const endpoint = getSelectedEndpoint();

    if (!endpoint) return;

    const method = methodSelect.value;
    const methodDefinition = getSelectedMethodDefinition(endpoint, method);
    const needsBody = ['POST', 'PUT', 'PATCH'].includes(method);

    updateMethodPicker();

    if (requestTag) {
      requestTag.textContent = endpoint.group || 'REST API';
    }

    testButton.dataset.method = method;

    // Path parameter
    if (endpoint.param) {
      paramGroup.hidden = false;
      paramLabel.textContent = `${endpoint.param.label} (${endpoint.param.name})`;
      pathParamInput.placeholder = `Contoh: ${endpoint.param.example}`;
      paramHelp.textContent = `Masukkan ${endpoint.param.label} untuk melengkapi URL. Contoh: ${endpoint.param.example}.`;

      if (clearParam) {
        pathParamInput.value = '';
      }
    } else {
      paramGroup.hidden = true;
      pathParamInput.value = '';
    }

    // Badge & preview endpoint
    endpointMethodBadge.textContent = method;
    endpointMethodBadge.className = `method-badge ${method.toLowerCase()}`;
    resolvedEndpoint.textContent = buildFullUrl(endpoint, pathParamInput.value);

    if (methodDefinition) {
      endpointDescription.textContent = methodDefinition.description;
      methodHint.textContent = `Method ${method} tersedia untuk endpoint ini.`;
    }

    // Request body
    bodyGroup.hidden = !needsBody;

    if (needsBody) {
      const bodyExample = getBodyExample(methodDefinition);

      bodyInput.placeholder =
        bodyExample ||
        '{\n  "field": "value"\n}';

      bodyHint.textContent = bodyExample
        ? `Format JSON untuk ${method} — ${methodDefinition.label}. Klik "Isi Contoh" untuk mengisi otomatis.`
        : 'Isi data JSON sesuai kebutuhan endpoint.';

      fillExampleButton.hidden = !bodyExample;

      if (clearBody) {
        bodyInput.value = '';
      }
    } else {
      bodyInput.value = '';
      fillExampleButton.hidden = true;
    }

    // Tampilan kartu preview mengikuti method
    endpointPreview.dataset.method = method;
  }

  // ======================================
  // MENAMPILKAN HASIL
  // ======================================

  function showResult(type, title, message) {
    resultBox.className = `result ${type}`;

    resultBox.replaceChildren();

    const indicator = document.createElement('div');
    indicator.className = 'result-indicator';

    const content = document.createElement('div');

    const heading = document.createElement('strong');
    heading.textContent = title;

    const paragraph = document.createElement('p');
    paragraph.textContent = message;

    content.append(heading, paragraph);
    resultBox.append(indicator, content);
  }

  // ======================================
  // LOADING
  // ======================================

  function showLoading(method) {
    showResult(
      'loading',
      'Pengujian Berlangsung',
      `Mengirim request ${method} ke backend API.`,
    );

    httpStatus.textContent = 'Menunggu...';
    httpStatus.className = '';

    responseTime.textContent = 'Menunggu...';
    responseTimeCard.style.display = '';

    usedMethod.textContent = method;

    responseBox.textContent = 'Menunggu respons backend...';
  }

  // ======================================
  // FORMAT RESPONSE
  // ======================================

  function formatResponse(data) {
    if (data === null || data === undefined) {
      return '(Respons kosong)';
    }

    if (typeof data === 'string') {
      return data || '(Respons kosong)';
    }

    return JSON.stringify(data, null, 4);
  }

  // ======================================
  // PENGUJIAN CORS
  // ======================================

  async function handleCorsRequest(event) {
    event.preventDefault();

    const endpoint = getSelectedEndpoint();
    const method = methodSelect.value;

    if (!endpoint) {
      showResult(
        'error',
        'Endpoint Tidak Ditemukan',
        'Silakan pilih endpoint yang tersedia pada dropdown.',
      );

      endpointSelect.focus();
      return;
    }

    // ======================================
    // VALIDASI PATH PARAMETER
    // ======================================

    if (endpoint.param && !pathParamInput.value.trim()) {
      showResult(
        'error',
        `${endpoint.param.label} Belum Diisi`,
        `Masukkan ${endpoint.param.label} terlebih dahulu, contoh: ${endpoint.param.example}.`,
      );

      pathParamInput.focus();
      return;
    }

    // ======================================
    // VALIDASI URL
    // ======================================

    let url;

    try {
      url = new URL(buildFullUrl(endpoint, pathParamInput.value));

      if (!['http:', 'https:'].includes(url.protocol)) {
        throw new Error('Protokol URL tidak valid.');
      }
    } catch (error) {
      showResult(
        'error',
        'URL Tidak Valid',
        'Endpoint yang dipilih tidak dapat dibentuk menjadi URL yang benar.',
      );

      endpointSelect.focus();
      return;
    }

    const methodDefinition = getSelectedMethodDefinition(endpoint, method);

    if (!methodDefinition) {
      showResult(
        'error',
        'Method Tidak Tersedia',
        'HTTP Method yang dipilih tidak tersedia untuk endpoint ini.',
      );

      methodSelect.focus();
      return;
    }

    // ======================================
    // AMBIL TOKEN JWT
    // ======================================

    const token = localStorage.getItem('access_token');

    if (!token) {
      showResult(
        'error',
        'Session Tidak Ditemukan',
        'Silakan login kembali untuk melakukan pengujian.',
      );

      return;
    }

    // ======================================
    // HEADER REQUEST
    // ======================================

    const headers = {
      Authorization: `Bearer ${token}`,
      'X-CORS-Test': 'true',
    };

    const options = {
      method: method,
      headers: headers,
    };

    // ======================================
    // REQUEST BODY
    // ======================================

    const needsBody = ['POST', 'PUT', 'PATCH'].includes(method);

    if (needsBody) {
      const bodyText = bodyInput.value.trim();

      if (!bodyText) {
        showResult(
          'error',
          'Request Body Kosong',
          'Masukkan data JSON terlebih dahulu atau klik tombol Isi Contoh.',
        );

        bodyInput.focus();
        return;
      }

      try {
        const parsedBody = JSON.parse(bodyText);

        if (
          parsedBody === null ||
          typeof parsedBody !== 'object' ||
          Array.isArray(parsedBody)
        ) {
          throw new Error('Body harus berupa objek JSON.');
        }

        headers['Content-Type'] = 'application/json';
        options.body = JSON.stringify(parsedBody);
      } catch (error) {
        showResult(
          'error',
          'Format JSON Tidak Valid',
          'Periksa kembali format JSON yang kamu masukkan.',
        );

        bodyInput.focus();
        return;
      }
    }

    // ======================================
    // MEMULAI PENGUJIAN
    // ======================================

    testButton.disabled = true;
    buttonLabel.textContent = 'Sedang Menguji...';

    showLoading(method);

    const startTime = performance.now();

    // ======================================
    // FETCH REQUEST
    // ======================================

    try {
      console.log('Mengirim CORS Request:', {
        endpoint: url.toString(),
        method: method,
        origin: window.location.origin,
      });

      const response = await fetch(url.toString(), options);

      // ======================================
      // HITUNG RESPONSE TIME
      // ======================================

      const duration = (performance.now() - startTime).toFixed(2);

      // ======================================
      // BACA RESPONSE
      // ======================================

      const responseText = await response.text();

      let responseData;

      try {
        responseData = responseText ? JSON.parse(responseText) : null;
      } catch {
        responseData = responseText;
      }

      // ======================================
      // TAMPILKAN RESPONSE
      // ======================================

      httpStatus.textContent = `${response.status} ${response.statusText}`;
      httpStatus.className = response.ok ? 'success' : 'error';

      responseTime.textContent = `${duration} ms`;
      responseTimeCard.style.display = '';

      usedMethod.textContent = method;

      responseBox.textContent = formatResponse(responseData);

      // ======================================
      // ANALISIS HASIL CORS
      // ======================================

      if (response.status === 401) {
        showResult(
          'error',
          'SESSION TELAH BERAKHIR',
          'Token JWT tidak valid atau sudah kedaluwarsa. Silakan login kembali.',
        );

        // Tampilkan popup session expired
        if (typeof window.logoutExpiredSession === 'function') {
          window.logoutExpiredSession(
            'Token JWT tidak valid atau sudah kedaluwarsa. Silakan login kembali.',
          );
        }
      } else if (response.status === 403) {
        showResult(
          'warning',
          'AKSES DITOLAK',
          'Token dikenali, tetapi pengguna tidak memiliki hak akses untuk melakukan tindakan ini.',
        );
      } else if (response.ok) {
        showResult(
          'success',
          'REQUEST BERHASIL',
          `Browser berhasil membaca response API. HTTP Status: ${response.status}.`,
        );
      } else {
        showResult(
          'warning',
          'REQUEST TERKIRIM - API ERROR',
          `Response backend berhasil dibaca, tetapi API mengembalikan HTTP ${response.status}.`,
        );
      }

      console.log('Response API:', {
        status: response.status,
        duration: duration,
        data: responseData,
      });
    } catch (error) {
      // ======================================
      // FETCH / CORS ERROR
      // ======================================

      console.error('CORS Request Error:', error);

      httpStatus.textContent = 'Tidak tersedia';
      httpStatus.className = 'error';

      // Sembunyikan Response Time
      responseTime.textContent = '';
      responseTimeCard.style.display = 'none';

      usedMethod.textContent = method;

      responseBox.textContent = `
REQUEST GAGAL

Detail Request

HTTP Method  : ${method}
Endpoint     : ${url.toString()}
Origin       : ${window.location.origin}
Error Code   : FETCH_ERROR
Error Message: ${error.message || 'Failed to fetch'}
HTTP Status  : Tidak tersedia
            `.trim();

      showResult(
        'error',
        'Request Gagal atau Diblokir Browser',
        'Browser tidak dapat membaca response. Periksa konfigurasi CORS, preflight OPTIONS, koneksi backend, dan URL melalui DevTools.',
      );
    } finally {
      // ======================================
      // KEMBALIKAN TOMBOL
      // ======================================

      testButton.disabled = false;
      buttonLabel.textContent = 'Kirim Request';
    }
  }

  // ======================================
  // COPY RESPONSE
  // ======================================

  copyResponseButton.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(responseBox.textContent);

      copyResponseButton.textContent = 'Tersalin!';

      setTimeout(() => {
        copyResponseButton.textContent = 'Salin Response';
      }, 1500);
    } catch (error) {
      console.error('Gagal menyalin response:', error);

      alert('Tidak dapat menyalin response.');
    }
  });

  // ======================================
  // EVENT LISTENERS
  // ======================================

  endpointSelect.addEventListener('change', () => {
    const endpoint = getSelectedEndpoint();

    populateMethodOptions(endpoint);
    syncRequestUI({ clearBody: true, clearParam: true });
  });

  methodButtons.forEach((button) => {
    button.addEventListener('click', () => {
      const nextMethod = button.dataset.method;

      if (button.disabled || !nextMethod) return;
      if (methodSelect.value === nextMethod) return;

      methodSelect.value = nextMethod;
      methodSelect.dispatchEvent(new Event('change'));
    });
  });

  methodSelect.addEventListener('change', () => {
    syncRequestUI({ clearBody: true });
  });

  pathParamInput.addEventListener('input', () => {
    syncRequestUI();
  });

  fillExampleButton.addEventListener('click', () => {
    const endpoint = getSelectedEndpoint();
    const method = methodSelect.value;
    const methodDefinition = getSelectedMethodDefinition(endpoint, method);
    const bodyExample = getBodyExample(methodDefinition);

    if (bodyExample) {
      bodyInput.value = bodyExample;
      bodyInput.focus();
    }
  });

  corsForm.addEventListener('submit', handleCorsRequest);

  // ======================================
  // INITIALIZATION
  // ======================================

  populateEndpointOptions();

  const defaultEndpoint =
    ENDPOINT_CATALOG.find((endpoint) => endpoint.id === 'produk-list') ||
    ENDPOINT_CATALOG[0];

  endpointSelect.value = defaultEndpoint.id;

  populateMethodOptions(defaultEndpoint, 'GET');
  syncRequestUI();

  console.log('CORS Testing Dashboard berhasil dimuat.');
});
