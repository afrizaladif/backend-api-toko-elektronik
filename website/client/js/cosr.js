// ================================
// AUTENTIKASI DAN PROTEKSI DASHBOARD
// ================================

const token = localStorage.getItem('access_token');

// Jika belum login, kembali ke halaman login
if (!token) {
  window.location.replace('login.html');
}

// Menampilkan informasi pengguna
document.getElementById('userEmail').textContent =
  localStorage.getItem('user_email') || 'Pengguna';

document.getElementById('frontendOrigin').textContent = window.location.origin;

// ================================
// ELEMEN HTML
// ================================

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

// ================================
// LOGOUT
// ================================

document.getElementById('logoutButton').addEventListener('click', () => {
  localStorage.removeItem('access_token');
  localStorage.removeItem('user_email');

  window.location.replace('login.html');
});

// ================================
// PENGATURAN REQUEST BODY
// ================================

function updateBodyVisibility() {
  const method = methodInput.value;

  bodyGroup.style.display = ['POST', 'PUT', 'PATCH'].includes(method)
    ? 'block'
    : 'none';
}

methodInput.addEventListener('change', updateBodyVisibility);

updateBodyVisibility();

// ================================
// MENAMPILKAN HASIL
// ================================

function showResult(type, title, message) {
  resultBox.className = `result ${type}`;

  resultBox.replaceChildren();

  const heading = document.createElement('strong');
  heading.textContent = title;

  const paragraph = document.createElement('p');
  paragraph.textContent = message;

  resultBox.append(heading, paragraph);
}

// ================================
// PENGUJIAN CORS
// ================================

corsForm.addEventListener('submit', async (event) => {
  event.preventDefault();

  const endpoint = endpointInput.value.trim();
  const method = methodInput.value;

  let url;

  // Validasi URL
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

  // Menyiapkan header request
  const headers = {
    Authorization: `Bearer ${token}`,
    'X-CORS-Test': 'true',
  };

  const options = {
    method: method,
    headers: headers,
  };

  // Menambahkan body untuk POST, PUT, PATCH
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

  // Memulai pengujian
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
      // Jika bukan JSON, tampilkan sebagai teks biasa.
    }

    // Menampilkan informasi respons
    httpStatus.textContent = `${response.status} ${response.statusText}`;

    responseTime.textContent = `${duration} ms`;

    responseBox.textContent = formattedResponse || '(Respons kosong)';

    // Analisis hasil CORS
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
