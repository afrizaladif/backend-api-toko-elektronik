const endpointInput = document.getElementById('endpoint');
const tokenInput = document.getElementById('token');
const testButton = document.getElementById('testButton');

const resultBox = document.getElementById('result');
const responseBox = document.getElementById('response');

const httpStatus = document.getElementById('httpStatus');
const responseTime = document.getElementById('responseTime');
const originBox = document.getElementById('origin');

// Menampilkan hasil pengujian
function showResult(type, title, message) {
  resultBox.className = `result ${type}`;
  resultBox.replaceChildren();

  const heading = document.createElement('strong');
  heading.textContent = title;

  const paragraph = document.createElement('p');
  paragraph.textContent = message;

  resultBox.append(heading, paragraph);
}

// Mengatur ulang informasi hasil
function resetResult() {
  httpStatus.textContent = '-';
  responseTime.textContent = '-';
  responseBox.textContent = 'Menunggu respons...';
}

// Memulai pengujian CORS
testButton.addEventListener('click', async () => {
  const endpoint = endpointInput.value.trim();
  const token = tokenInput.value.trim();

  // Validasi URL
  let url;

  try {
    url = new URL(endpoint);

    if (!['http:', 'https:'].includes(url.protocol)) {
      throw new Error('URL harus menggunakan HTTP atau HTTPS.');
    }
  } catch {
    showResult(
      'error',
      'URL tidak valid',
      'Masukkan URL endpoint API dengan format yang benar.',
    );
    return;
  }

  // Menampilkan origin website
  originBox.textContent = window.location.origin;

  // Menyiapkan header request
  const headers = {
    'X-CORS-Test': 'true',
  };

  // Menambahkan JWT jika tersedia
  if (token) {
    headers['Authorization'] = token.startsWith('Bearer ')
      ? token
      : `Bearer ${token}`;
  }

  // Menonaktifkan tombol selama pengujian
  testButton.disabled = true;
  testButton.textContent = 'Sedang menguji...';

  resetResult();

  showResult(
    'neutral',
    'Pengujian berlangsung',
    'Browser sedang mengirim request ke backend API.',
  );

  // Menghitung waktu request
  const startTime = performance.now();

  try {
    const response = await fetch(endpoint, {
      method: 'GET',
      headers: headers,
    });

    const endTime = performance.now();

    // Menghitung waktu respons
    const duration = (endTime - startTime).toFixed(2);

    responseTime.textContent = `${duration} ms`;

    httpStatus.textContent = `${response.status} ${response.statusText}`;

    // Membaca respons backend
    const responseText = await response.text();

    let formattedResponse = responseText;

    try {
      formattedResponse = JSON.stringify(JSON.parse(responseText), null, 2);
    } catch {
      // Respons bukan JSON, tampilkan sebagai teks.
    }

    responseBox.textContent = formattedResponse || '(Respons kosong)';

    // Membedakan status HTTP dan keberhasilan CORS
    if (response.status === 401 || response.status === 403) {
      showResult(
        'warning',
        'CORS BERHASIL - Autentikasi Ditolak',
        `Browser berhasil membaca respons backend.
                HTTP Status: ${response.status}.
                Periksa JWT atau hak akses pengguna.`,
      );
    } else if (response.ok) {
      showResult(
        'success',
        'CORS BERHASIL',
        `Browser berhasil membaca respons backend.
                HTTP Status: ${response.status}.`,
      );
    } else {
      showResult(
        'warning',
        'CORS BERHASIL - API Mengembalikan Error',
        `Browser berhasil membaca respons backend.
                HTTP Status: ${response.status}.
                Periksa response body untuk mengetahui penyebabnya.`,
      );
    }
  } catch (error) {
    const endTime = performance.now();

    responseTime.textContent = `${(endTime - startTime).toFixed(2)} ms`;

    httpStatus.textContent = 'Tidak tersedia';

    responseBox.textContent = error.message;

    showResult(
      'error',
      'Request Gagal atau Diblokir Browser',
      'Respons tidak dapat dibaca oleh JavaScript. Kemungkinan penyebabnya adalah CORS, preflight OPTIONS gagal, backend tidak berjalan, atau URL salah. Periksa Console dan Network pada DevTools.',
    );
  } finally {
    // Mengaktifkan kembali tombol
    testButton.disabled = false;
    testButton.textContent = 'Mulai Pengujian CORS';
  }
});
