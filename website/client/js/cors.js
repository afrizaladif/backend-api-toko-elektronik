document.addEventListener('DOMContentLoaded', () => {
  // ======================================
  // AMBIL ELEMENT HTML
  // ======================================

  const corsForm = document.getElementById('corsForm');

  const endpointInput = document.getElementById('endpoint');

  const methodInput = document.getElementById('method');

  const bodyInput = document.getElementById('requestBody');

  const bodyGroup = document.getElementById('bodyGroup');

  const testButton = document.getElementById('testButton');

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
    endpointInput,
    methodInput,
    bodyInput,
    bodyGroup,
    testButton,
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
  // PENGATURAN REQUEST BODY
  // ======================================

  function updateBodyVisibility() {
    const method = methodInput.value;

    const needsBody = ['POST', 'PUT', 'PATCH'].includes(method);

    bodyGroup.style.display = needsBody ? 'block' : 'none';

    if (method === 'POST') {
      bodyInput.placeholder = `{
    "nama_produk": "Laptop",
    "harga_jual": 10000000
}`;
    } else if (method === 'PUT') {
      bodyInput.placeholder = `{
    "nama_produk": "Laptop Gaming",
    "harga_jual": 12000000
}`;
    } else if (method === 'PATCH') {
      bodyInput.placeholder = `{
    "harga_jual": 11000000
}`;
    }

    bodyInput.value = '';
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

    const endpoint = endpointInput.value.trim();

    const method = methodInput.value;

    // ======================================
    // VALIDASI URL
    // ======================================

    let url;

    try {
      url = new URL(endpoint);

      if (!['http:', 'https:'].includes(url.protocol)) {
        throw new Error('Protokol URL tidak valid.');
      }
    } catch (error) {
      showResult(
        'error',
        'URL Tidak Valid',
        'Masukkan URL endpoint API yang benar.',
      );

      endpointInput.focus();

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
          'Masukkan data JSON terlebih dahulu.',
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

    const buttonText = testButton.querySelector('span');

    if (buttonText) {
      buttonText.textContent = 'Sedang Menguji...';
    }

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
        if (typeof window.handleExpiredSession === 'function') {
          window.handleExpiredSession();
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
          'CORS BERHASIL',
          `Browser berhasil membaca response API. HTTP Status: ${response.status}.`,
        );
      } else {
        showResult(
          'warning',
          'CORS BERHASIL - API ERROR',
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

      if (buttonText) {
        buttonText.textContent = 'Mulai Pengujian CORS';
      }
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

  methodInput.addEventListener('change', updateBodyVisibility);

  corsForm.addEventListener('submit', handleCorsRequest);

  // ======================================
  // INITIALIZATION
  // ======================================

  updateBodyVisibility();

  console.log('CORS Testing Dashboard berhasil dimuat.');
});
