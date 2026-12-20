// =====================================
// FORMAT HARGA
// =====================================

export function formatPrice(value) {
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

export function extractProducts(data) {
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

  // Jika API mengembalikan satu objek produk
  if (data.id_produk || data.nama_produk || data.kode_produk) {
    return [data];
  }

  return null;
}

// =====================================
// RENDER DAFTAR PRODUK
// =====================================

export function renderProducts(products, productContainer, productCount) {
  productContainer.innerHTML = '';

  productCount.textContent = `${products.length} Produk`;

  if (products.length === 0) {
    showEmptyState(
      'Produk Tidak Ditemukan',
      'Belum terdapat data produk dari backend.',
      productContainer,
      productCount,
    );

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

    // Card produk
    const card = document.createElement('article');

    card.className = 'product-card';

    // Icon produk
    const icon = document.createElement('div');

    icon.className = 'product-icon';

    icon.textContent = '▣';

    // Nama produk
    const title = document.createElement('h3');

    title.textContent = name;

    // Deskripsi produk
    const detail = document.createElement('p');

    detail.textContent = description;

    // Harga produk
    const priceElement = document.createElement('span');

    priceElement.className = 'product-price';

    priceElement.textContent = formatPrice(price);

    // Gabungkan elemen
    card.append(icon, title, detail, priceElement);

    productContainer.appendChild(card);
  });
}

// =====================================
// EMPTY STATE
// =====================================

export function showEmptyState(title, message, productContainer, productCount) {
  productContainer.innerHTML = `
        <div class="empty-state">
            <div class="empty-icon">!</div>
            <h3>${title}</h3>
            <p>${message}</p>
        </div>
    `;

  productCount.textContent = '0 Produk';
}
