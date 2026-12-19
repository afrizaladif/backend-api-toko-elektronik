// ======================================
// AUTENTIKASI DAN PROTEKSI DASHBOARD
// ======================================

const token = localStorage.getItem('access_token');

// Jika belum login, kembali ke halaman login
if (!token) {
  window.location.replace('/');
} else {
  // ======================================
  // INFORMASI PENGGUNA
  // ======================================

  const userNameElement = document.getElementById('userName');

  const storedUser = localStorage.getItem('user');

  if (storedUser && userNameElement) {
    try {
      const user = JSON.parse(storedUser);

      userNameElement.textContent = user.nama || 'Pengguna';
    } catch (error) {
      console.error('Gagal membaca data pengguna:', error);
    }
  }

  // ======================================
  // ELEMEN HTML
  // ======================================

  const corsForm = document.getElementById('corsForm');

  const endpointInput = document.getElementById('endpoint');
  const methodInput = document.getElementById('method');
  const bodyInput = document.getElementById('requestBody');
  const bodyGroup = document.getElementById('bodyGroup');

  const testButton = document.getElementById('testButton');

  const resultBox = document.getElementById('result');
  const responseBox = document.getElementById('response');

  const httpStatus = document.getElementById('httpStatus');
  const responseTime = document.getElementById('responseTime');
  const usedMethod = document.getElementById('usedMethod');

  // ======================================
  // LOGOUT
  // ======================================

  const logoutButton = document.getElementById('logoutButton');

  if (logoutButton) {
    logoutButton.addEventListener('click', function (event) {
      event.preventDefault();

      console.log('Proses Logout dimulai.');

      // Hapus JWT Token
      localStorage.removeItem('access_token');

      // Hapus informasi pengguna
      localStorage.removeItem('user_email');

      // Hapus session jika digunakan
      sessionStorage.removeItem('access_token');

      // Kembali ke halaman Login
      window.location.replace('/');
    });
  } else {
    console.error('Tombol Logout tidak ditemukan.');
  }

  // ======================================
  // PENGATURAN REQUEST BODY
  // ======================================

  function updateBodyVisibility() {
    if (!methodInput || !bodyGroup) {
      return;
    }

    const method = methodInput.value;

    bodyGroup.style.display = ['POST', 'PUT', 'PATCH'].includes(method)
      ? 'block'
      : 'none';
  }

  if (methodInput) {
    methodInput.addEventListener('change', updateBodyVisibility);

    updateBodyVisibility();
  }

  // ======================================
  // MENAMPILKAN HASIL
  // ======================================

  function showResult(type, title, message) {
    if (!resultBox) {
      return;
    }

    resultBox.className = `result ${type}`;

    resultBox.replaceChildren();

    const heading = document.createElement('strong');
    heading.textContent = title;

    const paragraph = document.createElement('p');
    paragraph.textContent = message;

    resultBox.append(heading, paragraph);
  }

  // ======================================
  // PENGUJIAN CORS
  // ======================================

  if (corsForm) {
    corsForm.addEventListener('submit', async function (event) {
      event.preventDefault();

      const endpoint = endpointInput.value.trim();
      const method = methodInput.value;

      let url;

      // ======================================
      // VALIDASI URL
      // ======================================

      try {
        url = new URL(endpoint);

        if (!['http:', 'https:'].includes(url.protocol)) {
          throw new Error();
        }
      } catch {
        showResult(
          'error',
          'URL tidak valid',
          'Masukkan URL endpoint API yang benar.',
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

      if (['POST', 'PUT', 'PATCH'].includes(method)) {
        const bodyText = bodyInput.value.trim();

        if (!bodyText) {
          showResult(
            'error',
            'Request Body kosong',
            'Masukkan data JSON terlebih dahulu.',
          );

          return;
        }

        try {
          JSON.parse(bodyText);
        } catch {
          showResult(
            'error',
            'Format JSON tidak valid',
            'Periksa kembali format JSON yang kamu masukkan.',
          );

          return;
        }

        headers['Content-Type'] = 'application/json';

        options.body = bodyText;
      }

      // ======================================
      // MEMULAI PENGUJIAN
      // ======================================

      testButton.disabled = true;
      testButton.textContent = 'Sedang menguji...';

      httpStatus.textContent = 'Menunggu...';
      responseTime.textContent = 'Menunggu...';
      usedMethod.textContent = method;

      responseBox.textContent = 'Menunggu respons backend...';

      showResult(
        'neutral',
        'Pengujian berlangsung',
        `Mengirim request ${method} ke ${url.origin}.`,
      );

      const startTime = performance.now();

      try {
        // Mengirim request ke backend
        const response = await fetch(url.toString(), options);

        const duration = (performance.now() - startTime).toFixed(2);

        // Membaca response
        const responseText = await response.text();

        let formattedResponse = responseText;

        try {
          formattedResponse = JSON.stringify(JSON.parse(responseText), null, 2);
        } catch {
          // Tampilkan teks biasa jika bukan JSON
        }

        // ======================================
        // MENAMPILKAN RESPONSE
        // ======================================

        httpStatus.textContent = `${response.status} ${response.statusText}`;

        responseTime.textContent = `${duration} ms`;

        responseBox.textContent = formattedResponse || '(Respons kosong)';

        // ======================================
        // ANALISIS HASIL CORS
        // ======================================

        if (response.status === 401 || response.status === 403) {
          showResult(
            'warning',
            'CORS BERHASIL - Akses Ditolak',
            `Browser berhasil membaca respons HTTP ${response.status}. Periksa JWT atau hak akses pengguna.`,
          );
        } else if (response.ok) {
          showResult(
            'success',
            'CORS BERHASIL',
            `Browser berhasil membaca respons API. HTTP Status: ${response.status}.`,
          );
        } else {
          showResult(
            'warning',
            'CORS BERHASIL - API ERROR',
            `Respons backend berhasil dibaca, tetapi API mengembalikan HTTP ${response.status}.`,
          );
        }
      } catch (error) {
        const duration = (performance.now() - startTime).toFixed(2);

        httpStatus.textContent = 'Tidak tersedia';
        responseTime.textContent = `${duration} ms`;

        responseBox.textContent = error.message;

        showResult(
          'error',
          'Request Gagal atau Diblokir Browser',
          'Browser tidak dapat membaca respons. Kemungkinan CORS, preflight OPTIONS, koneksi backend, atau URL bermasalah. Periksa Console dan Network pada DevTools.',
        );
      } finally {
        testButton.disabled = false;

        testButton.textContent = 'Mulai Pengujian CORS';
      }
    });
  }
}

console.log('CORS Testing Dashboard berhasil diinisialisasi.');
