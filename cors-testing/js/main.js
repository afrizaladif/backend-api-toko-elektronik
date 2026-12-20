import { API_URL, METHODS_WITH_ID, METHODS_WITH_BODY } from './config.js';

import { sendRequest } from './api.js';

import { extractProducts, renderProducts, showEmptyState } from './produk.js';

import {
  setStatus,
  showLoading,
  showHttpResponse,
  showFetchError,
  copyResponse,
} from './response.js';

// =====================================
// INITIALIZATION
// =====================================

document.addEventListener('DOMContentLoaded', () => {
  console.log('Memulai ElectroShop API Client...');

  // =====================================
  // AMBIL ELEMENT HTML
  // =====================================

  const apiEndpoint = document.getElementById('apiEndpoint');
  const frontendOrigin = document.getElementById('frontendOrigin');

  const methodSelect = document.getElementById('httpMethod');
  const sendButton = document.getElementById('sendRequestBtn');

  const productIdGroup = document.getElementById('productIdGroup');
  const productIdInput = document.getElementById('productId');

  const requestBodyGroup = document.getElementById('requestBodyGroup');
  const requestBodyInput = document.getElementById('requestBody');

  const jwtTokenInput = document.getElementById('jwtToken');

  const connectionStatus = document.getElementById('connectionStatus');
  const statusDot = document.getElementById('statusDot');

  const productContainer = document.getElementById('productContainer');
  const productCount = document.getElementById('productCount');

  const responseOutput = document.getElementById('responseOutput');
  const httpStatus = document.getElementById('httpStatus');

  const responseMethod = document.getElementById('responseMethod');
  const responseTime = document.getElementById('responseTime');

  const copyResponseBtn = document.getElementById('copyResponseBtn');

  // =====================================
  // VALIDASI ELEMENT HTML
  // =====================================

  const requiredElements = [
    methodSelect,
    sendButton,
    productIdGroup,
    productIdInput,
    requestBodyGroup,
    requestBodyInput,
    jwtTokenInput,
    connectionStatus,
    statusDot,
    responseOutput,
    httpStatus,
    responseMethod,
    responseTime,
    productContainer,
    productCount,
  ];

  if (requiredElements.some((element) => element === null)) {
    console.error('Inisialisasi gagal. Periksa ID elemen pada cors_test.html.');
    return;
  }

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
  // UPDATE FORM BERDASARKAN METHOD
  // =====================================

  function updateMethodForm() {
    const method = methodSelect.value;

    const needsId = METHODS_WITH_ID.includes(method);
    const needsBody = METHODS_WITH_BODY.includes(method);

    productIdGroup.classList.toggle('hidden', !needsId);
    requestBodyGroup.classList.toggle('hidden', !needsBody);

    if (method === 'POST') {
      requestBodyInput.placeholder = `{
  "nama_produk": "Laptop",
  "harga_jual": 8500000
}`;
    } else if (method === 'PUT') {
      requestBodyInput.placeholder = `{
  "nama_produk": "Laptop Gaming",
  "harga_jual": 9500000
}`;
    } else if (method === 'PATCH') {
      requestBodyInput.placeholder = `{
  "harga_jual": 9000000
}`;
    }

    productIdInput.value = '';
    requestBodyInput.value = '';
  }

  // =====================================
  // KIRIM REQUEST API
  // =====================================

  async function handleSendRequest() {
    console.log('Tombol Kirim Request berhasil diklik.');

    const method = methodSelect.value;
    const productId = productIdInput.value.trim();
    const token = jwtTokenInput.value.trim();

    // VALIDASI ID PRODUK

    if (METHODS_WITH_ID.includes(method) && !productId) {
      alert('Silakan masukkan ID produk terlebih dahulu.');
      productIdInput.focus();
      return;
    }

    // VALIDASI REQUEST BODY

    let body;

    if (METHODS_WITH_BODY.includes(method)) {
      const requestText = requestBodyInput.value.trim();

      if (!requestText) {
        alert('Silakan masukkan Request Body dalam format JSON.');
        requestBodyInput.focus();
        return;
      }

      try {
        body = JSON.parse(requestText);

        if (body === null || typeof body !== 'object' || Array.isArray(body)) {
          alert('Request Body harus berupa objek JSON.');
          requestBodyInput.focus();
          return;
        }
      } catch (error) {
        alert('Format JSON tidak valid. Periksa kembali Request Body.');
        requestBodyInput.focus();
        console.error('JSON Error:', error);
        return;
      }
    }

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
          'Request berhasil diterima.',
          connectionStatus,
          statusDot,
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

  methodSelect.addEventListener('change', updateMethodForm);

  sendButton.addEventListener('click', handleSendRequest);

  // =====================================
  // INITIALIZATION
  // =====================================

  updateMethodForm();

  console.log('ElectroShop API Client berhasil dimuat.');
});
