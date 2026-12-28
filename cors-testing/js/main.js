import {
  API_URL,
  METHODS_WITH_ID,
  METHODS_WITH_BODY,
  METHOD_INFO,
  BODY_EXAMPLES,
} from './config.js?v=3';

import { sendRequest } from './api.js?v=3';

import { extractProducts, renderProducts, showEmptyState } from './produk.js?v=3';

import {
  setStatus,
  showLoading,
  showHttpResponse,
  showFetchError,
  copyResponse,
} from './response.js?v=3';

// =====================================
// INITIALIZATION
// =====================================

document.addEventListener('DOMContentLoaded', () => {
  console.log('Memulai ElectroShop API Client...');

  // =====================================
  // AMBIL ELEMENT HTML
  // =====================================

  const requestForm = document.getElementById('requestForm');

  const apiEndpoint = document.getElementById('apiEndpoint');
  const frontendOrigin = document.getElementById('frontendOrigin');

  const methodSelect = document.getElementById('httpMethod');
  const methodPicker = document.getElementById('methodPicker');
  const methodDescription = document.getElementById('methodDescription');
  const sendButton = document.getElementById('sendRequestBtn');

  const endpointPreview = document.getElementById('endpointPreview');
  const endpointMethodBadge = document.getElementById('endpointMethodBadge');
  const requestUrl = document.getElementById('requestUrl');
  const endpointDescription = document.getElementById('endpointDescription');

  const productIdGroup = document.getElementById('productIdGroup');
  const productIdInput = document.getElementById('productId');

  const requestBodyGroup = document.getElementById('requestBodyGroup');
  const requestBodyInput = document.getElementById('requestBody');
  const requestBodyHint = document.getElementById('requestBodyHint');
  const fillExampleBtn = document.getElementById('fillExampleBtn');

  const jwtTokenInput = document.getElementById('jwtToken');
  const toggleTokenBtn = document.getElementById('toggleTokenBtn');

  const requestFeedback = document.getElementById('requestFeedback');

  const connectionStatus = document.getElementById('connectionStatus');
  const statusDot = document.getElementById('statusDot');

  const resultBanner = document.getElementById('resultBanner');
  const resultTitle = document.getElementById('resultTitle');
  const resultMessage = document.getElementById('resultMessage');

  const productContainer = document.getElementById('productContainer');
  const productCount = document.getElementById('productCount');
  const reloadProductsBtn = document.getElementById('reloadProductsBtn');

  const responseOutput = document.getElementById('responseOutput');
  const httpStatus = document.getElementById('httpStatus');

  const responseMethod = document.getElementById('responseMethod');
  const responseTime = document.getElementById('responseTime');

  const copyResponseBtn = document.getElementById('copyResponseBtn');

  // =====================================
  // VALIDASI ELEMENT HTML
  // =====================================

  const requiredElements = [
    requestForm,
    methodSelect,
    methodPicker,
    sendButton,
    endpointPreview,
    endpointMethodBadge,
    requestUrl,
    endpointDescription,
    methodDescription,
    productIdGroup,
    productIdInput,
    requestBodyGroup,
    requestBodyInput,
    requestBodyHint,
    fillExampleBtn,
    jwtTokenInput,
    toggleTokenBtn,
    requestFeedback,
    connectionStatus,
    statusDot,
    resultBanner,
    resultTitle,
    resultMessage,
    responseOutput,
    httpStatus,
    responseMethod,
    responseTime,
    productContainer,
    productCount,
    reloadProductsBtn,
  ];

  if (requiredElements.some((element) => element === null)) {
    console.error('Inisialisasi gagal. Periksa ID elemen pada cors_test.html.');
    return;
  }

  const methodButtons = Array.from(
    methodPicker.querySelectorAll('.method-option'),
  );

  // =====================================
  // INFORMASI API
  // =====================================

  if (apiEndpoint) {
    apiEndpoint.textContent = API_URL;
  }

  if (frontendOrigin) {
    frontendOrigin.textContent = window.location.origin;
  }

  // =====================================
  // HELPER
  // =====================================

  function getBodyExample(method) {
    const example = BODY_EXAMPLES[method];

    return example ? JSON.stringify(example, null, 2) : '';
  }

  function setFeedback(message, type = 'error') {
    if (!message) {
      requestFeedback.textContent = '';
      requestFeedback.className = 'feedback hidden';
      return;
    }

    requestFeedback.textContent = message;
    requestFeedback.className = `feedback ${type}`;
  }

  function setResultBanner(type, title, message) {
    resultBanner.className = `result-banner ${type}`;
    resultTitle.textContent = title;
    resultMessage.textContent = message;
  }

  // =====================================
  // SINKRONISASI TAMPILAN REQUEST
  // =====================================

  function updateMethodButtons() {
    methodButtons.forEach((button) => {
      const active = button.dataset.method === methodSelect.value;

      button.classList.toggle('active', active);
      button.setAttribute('aria-pressed', String(active));
    });
  }

  function updateEndpointPreview() {
    const method = methodSelect.value;
    const info = METHOD_INFO[method] || { description: '' };
    const productId = productIdInput.value.trim();

    let url = API_URL;

    if (METHODS_WITH_ID.includes(method)) {
      url += '/' + (productId ? encodeURIComponent(productId) : '{id_produk}');
    }

    requestUrl.textContent = url;

    endpointMethodBadge.textContent = method;
    endpointMethodBadge.className = `method-badge ${method.toLowerCase()}`;

    endpointPreview.dataset.method = method;
    endpointDescription.textContent = info.description || '';

    sendButton.dataset.method = method;
  }

  function updateMethodForm() {
    const method = methodSelect.value;

    const needsId = METHODS_WITH_ID.includes(method);
    const needsBody = METHODS_WITH_BODY.includes(method);

    productIdGroup.classList.toggle('hidden', !needsId);
    requestBodyGroup.classList.toggle('hidden', !needsBody);

    methodDescription.textContent = (METHOD_INFO[method] || {}).short || '';

    productIdInput.value = '';
    requestBodyInput.value = '';

    if (needsBody) {
      requestBodyInput.placeholder =
        getBodyExample(method) || '{\n  "field": "value"\n}';

      requestBodyHint.textContent = `Format JSON untuk ${method}. Klik "Isi Contoh" untuk mengisi otomatis.`;

      fillExampleBtn.hidden = false;
    } else {
      fillExampleBtn.hidden = true;
    }

    updateMethodButtons();
    updateEndpointPreview();
    setFeedback('');
  }

  // =====================================
  // KIRIM REQUEST API
  // =====================================

  async function handleSendRequest() {
    if (sendButton.disabled) return;

    console.log('Tombol Kirim Request berhasil diklik.');

    const method = methodSelect.value;
    const productId = productIdInput.value.trim();
    const token = jwtTokenInput.value.trim();

    // VALIDASI ID PRODUK

    if (METHODS_WITH_ID.includes(method) && !productId) {
      const message = 'Masukkan ID produk terlebih dahulu, contoh: PRD001.';

      setFeedback(message);
      setResultBanner('error', 'Validasi gagal', message);
      productIdInput.focus();
      return;
    }

    // VALIDASI REQUEST BODY

    let body;

    if (METHODS_WITH_BODY.includes(method)) {
      const requestText = requestBodyInput.value.trim();

      if (!requestText) {
        const message =
          'Request Body masih kosong. Masukkan JSON atau klik tombol "Isi Contoh".';

        setFeedback(message);
        setResultBanner('error', 'Validasi gagal', message);
        requestBodyInput.focus();
        return;
      }

      try {
        body = JSON.parse(requestText);

        if (body === null || typeof body !== 'object' || Array.isArray(body)) {
          throw new Error('Body harus berupa objek JSON.');
        }
      } catch (error) {
        const message =
          'Format JSON tidak valid. Periksa kembali Request Body.';

        setFeedback(message);
        setResultBanner('error', 'Validasi gagal', message);
        requestBodyInput.focus();
        console.error('JSON Error:', error);
        return;
      }
    }

    setFeedback('');

    // LOADING

    sendButton.disabled = true;
    sendButton.textContent = 'Mengirim Request...';

    setStatus(
      'loading',
      'Request sedang dikirim ke backend.',
      connectionStatus,
      statusDot,
    );

    showLoading(
      method,
      responseOutput,
      httpStatus,
      responseMethod,
      responseTime,
    );

    setResultBanner(
      'loading',
      'Mengirim request...',
      `${method} sedang dikirim ke ${API_URL}.`,
    );

    const startTime = performance.now();

    // PROSES REQUEST

    try {
      console.log('Mengirim request:', {
        method,
        productId,
        endpoint: API_URL,
      });

      const result = await sendRequest({
        method,
        productId,
        token,
        body,
      });

      console.log('Response backend:', result);

      // TAMPILKAN RESPONSE

      showHttpResponse(result, responseOutput, httpStatus, responseTime);

      // RESPONSE BERHASIL

      if (result.success) {
        setStatus(
          'success',
          `Request berhasil (HTTP ${result.status}).`,
          connectionStatus,
          statusDot,
        );

        setResultBanner(
          'success',
          'Request berhasil',
          `${method} mendapat respons HTTP ${result.status} dalam ${result.duration} ms.`,
        );

        if (method === 'GET') {
          const products = extractProducts(result.data);

          if (products !== null) {
            renderProducts(products, productContainer, productCount);
          } else {
            showEmptyState(
              'Format Data Tidak Dikenali',
              'Struktur response bukan daftar produk yang dikenali.',
              productContainer,
              productCount,
            );
          }
        } else if (method === 'POST') {
          showEmptyState(
            'Produk Berhasil Ditambahkan',
            'Gunakan GET untuk melihat daftar produk terbaru.',
            productContainer,
            productCount,
          );
        } else if (method === 'PUT') {
          showEmptyState(
            'Produk Berhasil Diperbarui',
            'Gunakan GET untuk melihat perubahan.',
            productContainer,
            productCount,
          );
        } else if (method === 'PATCH') {
          showEmptyState(
            'Produk Berhasil Diubah',
            'Gunakan GET untuk melihat perubahan.',
            productContainer,
            productCount,
          );
        } else if (method === 'DELETE') {
          showEmptyState(
            'Produk Berhasil Dihapus',
            'Request DELETE berhasil diproses backend.',
            productContainer,
            productCount,
          );
        }
      } else {
        setStatus(
          'error',
          `Server memberikan HTTP ${result.status}.`,
          connectionStatus,
          statusDot,
        );

        let bannerType = 'warning';
        let bannerTitle = 'Request tidak berhasil';
        let bannerMessage = `Backend memberikan HTTP ${result.status}. Periksa Response Body untuk detailnya.`;

        if (result.status === 401) {
          bannerType = 'error';
          bannerTitle = 'Autentikasi diperlukan';
          bannerMessage =
            'Token JWT tidak ada, tidak valid, atau sudah kedaluwarsa. Tempel token terbaru pada langkah 3.';
        } else if (result.status === 403) {
          bannerType = 'error';
          bannerTitle = 'Akses ditolak';
          bannerMessage =
            'Token dikenali, tetapi akun tidak memiliki hak akses untuk action ini (khusus admin).';
        } else if (result.status === 404) {
          bannerTitle = 'Data tidak ditemukan';
          bannerMessage =
            'Endpoint atau ID produk tidak ditemukan. Periksa kembali ID yang dimasukkan.';
        }

        setResultBanner(bannerType, bannerTitle, bannerMessage);

        showEmptyState(
          'Request Tidak Berhasil',
          `Backend memberikan HTTP ${result.status}.`,
          productContainer,
          productCount,
        );
      }
    } catch (error) {
      console.error('Request gagal:', error);

      const duration = Math.round(performance.now() - startTime);

      let endpoint = API_URL;

      if (METHODS_WITH_ID.includes(method)) {
        endpoint += '/' + encodeURIComponent(productId);
      }

      showFetchError(
        error,
        method,
        endpoint,
        duration,
        responseOutput,
        httpStatus,
        responseTime,
      );

      setStatus(
        'error',
        'Browser gagal mengambil response dari backend.',
        connectionStatus,
        statusDot,
      );

      setResultBanner(
        'error',
        'Request diblokir CORS',
        `Origin ${window.location.origin} tidak diizinkan oleh backend. Browser memblokir pembacaan response karena kebijakan CORS.`,
      );

      showEmptyState(
        'Gagal Mengambil Response',
        'Periksa konfigurasi CORS dan koneksi API.',
        productContainer,
        productCount,
      );
    } finally {
      sendButton.disabled = false;
      sendButton.textContent = 'Kirim Request →';

      console.log('Proses request selesai.');
    }
  }

  // =====================================
  // COPY RESPONSE
  // =====================================

  if (copyResponseBtn) {
    copyResponseBtn.addEventListener('click', () => {
      copyResponse(responseOutput, copyResponseBtn);
    });
  }

  // =====================================
  // EVENT LISTENERS
  // =====================================

  methodButtons.forEach((button) => {
    button.addEventListener('click', () => {
      const nextMethod = button.dataset.method;

      if (!nextMethod || methodSelect.value === nextMethod) return;

      methodSelect.value = nextMethod;
      updateMethodForm();
    });
  });

  methodSelect.addEventListener('change', updateMethodForm);

  productIdInput.addEventListener('input', updateEndpointPreview);

  fillExampleBtn.addEventListener('click', () => {
    const example = getBodyExample(methodSelect.value);

    if (!example) return;

    requestBodyInput.value = example;
    requestBodyInput.focus();
    setFeedback('');
  });

  toggleTokenBtn.addEventListener('click', () => {
    const showToken = jwtTokenInput.type === 'password';

    jwtTokenInput.type = showToken ? 'text' : 'password';
    toggleTokenBtn.textContent = showToken ? 'Sembunyikan' : 'Tampilkan';
    toggleTokenBtn.setAttribute('aria-pressed', String(showToken));
  });

  requestForm.addEventListener('submit', (event) => {
    event.preventDefault();
    handleSendRequest();
  });

  reloadProductsBtn.addEventListener('click', () => {
    if (sendButton.disabled) return;

    if (methodSelect.value !== 'GET') {
      methodSelect.value = 'GET';
      updateMethodForm();
    }

    handleSendRequest();
  });

  // =====================================
  // INITIALIZATION
  // =====================================

  updateMethodForm();

  console.log('ElectroShop API Client berhasil dimuat.');
});
