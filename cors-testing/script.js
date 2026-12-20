document.addEventListener('DOMContentLoaded', () => {
  // =====================================
  // KONFIGURASI API
  // =====================================

  const API_URL = 'http://127.0.0.1:5000/api/produk';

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
  // VALIDASI ELEMENT
  // =====================================

  const requiredElements = [
    methodSelect,
    sendButton,
    productIdGroup,
    productIdInput,
    requestBodyGroup,
    requestBodyInput,
    jwtTokenInput,
    responseOutput,
    httpStatus,
    productContainer,
    productCount,
  ];

  if (requiredElements.some((element) => !element)) {
    console.error(
      'Ada element HTML yang belum ditemukan. Periksa ID pada cors_test.html.',
    );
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

    const needsId = ['PUT', 'PATCH', 'DELETE'].includes(method);
    const needsBody = ['POST', 'PUT', 'PATCH'].includes(method);

    productIdGroup.classList.toggle('hidden', !needsId);
    requestBodyGroup.classList.toggle('hidden', !needsBody);

    // Ubah placeholder sesuai kebutuhan
    if (method === 'POST') {
      requestBodyInput.placeholder = `{
    "nama_produk": "Laptop",
    "harga_jual": 8500000
}`;
    }

    if (method === 'PUT') {
      requestBodyInput.placeholder = `{
    "nama_produk": "Laptop Gaming",
    "harga_jual": 9500000
}`;
    }

    if (method === 'PATCH') {
      requestBodyInput.placeholder = `{
    "harga_jual": 9000000
}`;
    }

    // Reset input ID saat berganti metode
    productIdInput.value = '';

    // Reset body ketika berganti metode
    requestBodyInput.value = '';
  }

  // =====================================
  // UPDATE STATUS KONEKSI
  // =====================================

  function setStatus(type, message) {
    if (connectionStatus) {
      connectionStatus.textContent = message;
    }

    if (statusDot) {
      statusDot.className = 'status-dot';

      if (type) {
        statusDot.classList.add(type);
      }
    }
  }

  // =====================================
  // FORMAT HARGA
  // =====================================

  function formatPrice(value) {
    if (value === undefined || value === null || value === '') {
      return 'Harga tidak tersedia';
    }

    const number = Number(value);

    if (!Number.isFinite(number)) {
      return String(value);
    }

    return new Intl.NumberFormat('id-ID', {
      style: 'currency',
      currency: 'IDR',
      maximumFractionDigits: 0,
    }).format(number);
  }

  // =====================================
  // MENGAMBIL ARRAY PRODUK
  // =====================================

  function extractProducts(data) {
    if (Array.isArray(data)) {
      return data;
    }

    if (!data || typeof data !== 'object') {
      return null;
    }

    if (Array.isArray(data.data)) {
      return data.data;
    }

    if (Array.isArray(data.produk)) {
      return data.produk;
    }

    if (Array.isArray(data.products)) {
      return data.products;
    }

    // Beberapa API mengembalikan satu objek produk
    if (data.id_produk || data.nama_produk || data.kode_produk) {
      return [data];
    }

    return null;
  }

  // =====================================
  // RENDER DAFTAR PRODUK
  // =====================================

  function renderProducts(products) {
    productContainer.innerHTML = '';

    productCount.textContent = `${products.length} Produk`;

    if (products.length === 0) {
      productContainer.innerHTML = `
                <div class="empty-state">
                    <div class="empty-icon">▦</div>
                    <h3>Produk Tidak Ditemukan</h3>
                    <p>Belum terdapat data produk dari backend.</p>
                </div>
            `;

      return;
    }

    products.forEach((product, index) => {
      const name =
        product.nama_produk ??
        product.nama ??
        product.name ??
        product.nama_barang ??
        `Produk ${index + 1}`;

      const description =
        product.deskripsi ??
        product.description ??
        product.keterangan ??
        `ID Produk: ${product.id_produk ?? product.id ?? '-'}`;

      const price = product.harga_jual ?? product.harga ?? product.price;

      const card = document.createElement('article');
      card.className = 'product-card';

      const icon = document.createElement('div');
      icon.className = 'product-icon';
      icon.textContent = '▣';

      const title = document.createElement('h3');
      title.textContent = name;

      const detail = document.createElement('p');
      detail.textContent = description;

      const priceElement = document.createElement('span');
      priceElement.className = 'product-price';
      priceElement.textContent = formatPrice(price);

      card.append(icon, title, detail, priceElement);

      productContainer.appendChild(card);
    });
  }

  // =====================================
  // EMPTY STATE
  // =====================================

  function showEmptyState(title, message) {
    productContainer.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">!</div>
                <h3>${title}</h3>
                <p>${message}</p>
            </div>
        `;

    productCount.textContent = '0 Produk';
  }

  // =====================================
  // KIRIM REQUEST API
  // =====================================

  async function sendRequest() {
    const method = methodSelect.value;
    const productId = productIdInput.value.trim();
    const token = jwtTokenInput.value.trim();

    let endpoint = API_URL;

    // =====================================
    // VALIDASI ID PRODUK
    // =====================================

    if (['PUT', 'PATCH', 'DELETE'].includes(method) && !productId) {
      alert('Silakan masukkan ID produk terlebih dahulu.');

      productIdInput.focus();

      return;
    }

    // =====================================
    // MENENTUKAN ENDPOINT
    // =====================================

    if (['PUT', 'PATCH', 'DELETE'].includes(method)) {
      endpoint += '/' + encodeURIComponent(productId);
    }

    // =====================================
    // REQUEST HEADERS
    // =====================================

    const headers = {
      Accept: 'application/json',
    };

    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    // =====================================
    // REQUEST OPTIONS
    // =====================================

    const options = {
      method: method,
      headers: headers,
    };

    // =====================================
    // REQUEST BODY
    // =====================================

    if (['POST', 'PUT', 'PATCH'].includes(method)) {
      let body;

      try {
        body = JSON.parse(requestBodyInput.value);
      } catch (error) {
        alert('Format JSON tidak valid. Periksa kembali Request Body.');

        requestBodyInput.focus();

        return;
      }

      headers['Content-Type'] = 'application/json';

      options.body = JSON.stringify(body);
    }

    // =====================================
    // MULAI REQUEST
    // =====================================

    sendButton.disabled = true;
    sendButton.textContent = 'Mengirim Request...';

    setStatus('loading', 'Request sedang dikirim ke backend.');

    httpStatus.textContent = 'Processing...';
    httpStatus.className = 'loading';

    responseOutput.textContent = 'Mengirim request ke backend API...';

    if (responseMethod) {
      responseMethod.textContent = method;
    }

    if (responseTime) {
      responseTime.textContent = 'Menghitung...';
    }

    const startTime = performance.now();

    try {
      // =====================================
      // FETCH API
      // =====================================

      const response = await fetch(endpoint, options);

      const duration = Math.round(performance.now() - startTime);

      const responseText = await response.text();

      let data;

      try {
        data = responseText ? JSON.parse(responseText) : null;
      } catch {
        data = responseText;
      }

      // =====================================
      // RESPONSE DETAILS
      // =====================================

      const result = {
        request: {
          method: method,
          endpoint: endpoint,
          origin: window.location.origin,
        },

        response: {
          status: response.status,
          status_text: response.statusText,
          success: response.ok,
          duration_ms: duration,
          data: data,
        },
      };

      responseOutput.textContent = JSON.stringify(result, null, 2);

      httpStatus.textContent = `HTTP ${response.status} ${response.statusText}`;

      httpStatus.className = response.ok ? 'success' : 'error';

      if (responseTime) {
        responseTime.textContent = `${duration} ms`;
      }

      // =====================================
      // RESPONSE BERHASIL
      // =====================================

      if (response.ok) {
        setStatus('success', 'Request berhasil diterima.');

        // GET: tampilkan produk
        if (method === 'GET') {
          const products = extractProducts(data);

          if (products !== null) {
            renderProducts(products);
          } else {
            showEmptyState(
              'Format Data Tidak Dikenali',
              'Request berhasil, tetapi struktur response bukan daftar produk yang dikenali. Periksa JSON Response Details.',
            );
          }
        }

        // POST: produk berhasil ditambahkan
        else if (method === 'POST') {
          showEmptyState(
            'Produk Berhasil Ditambahkan',
            'Request POST berhasil. Gunakan GET untuk melihat daftar produk terbaru.',
          );
        }

        // PUT: produk berhasil diperbarui
        else if (method === 'PUT') {
          showEmptyState(
            'Produk Berhasil Diperbarui',
            'Request PUT berhasil. Gunakan GET untuk melihat perubahan.',
          );
        }

        // PATCH: produk berhasil diperbarui sebagian
        else if (method === 'PATCH') {
          showEmptyState(
            'Produk Berhasil Diubah',
            'Request PATCH berhasil. Gunakan GET untuk melihat perubahan.',
          );
        }

        // DELETE: produk berhasil dihapus
        else if (method === 'DELETE') {
          showEmptyState(
            'Produk Berhasil Dihapus',
            'Request DELETE berhasil diproses oleh backend.',
          );
        }
      }

      // =====================================
      // RESPONSE GAGAL
      // =====================================
      else {
        setStatus('error', `Server memberikan HTTP ${response.status}.`);

        showEmptyState(
          'Request Tidak Berhasil',
          `Backend memberikan HTTP ${response.status}. Periksa response untuk mengetahui penyebabnya.`,
        );
      }
    } catch (error) {
      // =====================================
      // FETCH / CORS ERROR
      // =====================================

      const duration = Math.round(performance.now() - startTime);

      httpStatus.textContent = 'Fetch Failed';
      httpStatus.className = 'error';

      setStatus('error', 'Browser gagal mengambil response dari backend.');

      if (responseTime) {
        responseTime.textContent = `${duration} ms`;
      }

      responseOutput.textContent = `REQUEST GAGAL

Method  : ${method}
Endpoint: ${endpoint}
Origin  : ${window.location.origin}

Pesan browser:
${error.message}

`;

      showEmptyState(
        'Gagal Mengambil Response',
        'Browser tidak dapat membaca response dari backend. Periksa konfigurasi CORS dan koneksi API.',
      );

      console.error('API Request Error:', error);
    } finally {
      sendButton.disabled = false;
      sendButton.textContent = 'Kirim Request →';
    }
  }

  // =====================================
  // COPY RESPONSE
  // =====================================

  if (copyResponseBtn) {
    copyResponseBtn.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(responseOutput.textContent);

        copyResponseBtn.textContent = 'Tersalin!';

        setTimeout(() => {
          copyResponseBtn.textContent = 'Salin Response';
        }, 1500);
      } catch (error) {
        console.error('Gagal menyalin response:', error);

        alert('Tidak dapat menyalin response.');
      }
    });
  }

  // =====================================
  // EVENT LISTENERS
  // =====================================

  methodSelect.addEventListener('change', updateMethodForm);

  sendButton.addEventListener('click', sendRequest);

  // =====================================
  // INITIALIZATION
  // =====================================

  updateMethodForm();

  console.log('ElectroShop API Client berhasil dimuat.');
});
