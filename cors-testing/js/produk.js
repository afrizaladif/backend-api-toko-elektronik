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
  productContainer.replaceChildren();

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
    const productId = product.id_produk ?? product.id ?? '-';

    const name =
      product.nama_produk ??
      product.nama ??
      product.name ??
      product.nama_barang ??
      `Produk ${index + 1}`;

    const description =
      product.deskripsi ?? product.description ?? product.keterangan ?? '';

    const price =
      product.harga_produk ??
      product.harga_jual ??
      product.harga ??
      product.price;

    const stock = product.stok ?? product.stock;

    const discount = product.diskon_produk ?? product.diskon ?? product.discount;

    const brand = product.nama_merk ?? product.id_merk ?? product.merk;

    const category =
      product.nama_kategori ?? product.id_kategori ?? product.kategori;

    // Card produk
    const card = document.createElement('article');
    card.className = 'product-card';

    // Baris atas: ikon & ID
    const cardTop = document.createElement('div');
    cardTop.className = 'product-card-top';

    const icon = document.createElement('div');
    icon.className = 'product-icon';
    icon.setAttribute('aria-hidden', 'true');
    icon.textContent = '▣';

    const idBadge = document.createElement('span');
    idBadge.className = 'product-id';
    idBadge.textContent = productId;

    cardTop.append(icon, idBadge);

    // Nama produk
    const title = document.createElement('h3');
    title.textContent = name;

    // Deskripsi / info tambahan
    const metaParts = [];

    if (brand) metaParts.push(`Merk: ${brand}`);
    if (category) metaParts.push(`Kategori: ${category}`);

    const descriptionText = description || metaParts.join(' · ');

    // Harga produk
    const priceElement = document.createElement('span');
    priceElement.className = 'product-price';
    priceElement.textContent = formatPrice(price);

    // Meta chips
    const meta = document.createElement('div');
    meta.className = 'product-meta';

    if (stock !== undefined && stock !== null && stock !== '') {
      const stockChip = document.createElement('span');
      stockChip.className = 'meta-chip';
      if (Number(stock) <= 0) stockChip.classList.add('stock-out');
      stockChip.textContent = Number(stock) <= 0 ? 'Stok habis' : `Stok: ${stock}`;
      meta.appendChild(stockChip);
    }

    if (discount !== undefined && discount !== null && discount !== '') {
      const discountChip = document.createElement('span');
      discountChip.className = 'meta-chip discount';
      discountChip.textContent = `Diskon ${discount}%`;
      meta.appendChild(discountChip);
    }

    // Gabungkan elemen
    card.append(cardTop, title);

    if (descriptionText) {
      const detail = document.createElement('p');
      detail.textContent = descriptionText;
      card.appendChild(detail);
    }

    if (meta.childElementCount > 0) {
      card.appendChild(meta);
    }

    card.appendChild(priceElement);

    productContainer.appendChild(card);
  });
}

// =====================================
// EMPTY STATE
// =====================================

export function showEmptyState(title, message, productContainer, productCount) {
  productContainer.replaceChildren();

  const wrapper = document.createElement('div');
  wrapper.className = 'empty-state';

  const icon = document.createElement('div');
  icon.className = 'empty-icon';
  icon.setAttribute('aria-hidden', 'true');
  icon.textContent = '▦';

  const heading = document.createElement('h3');
  heading.textContent = title;

  const paragraph = document.createElement('p');
  paragraph.textContent = message;

  wrapper.append(icon, heading, paragraph);
  productContainer.appendChild(wrapper);

  productCount.textContent = '0 Produk';
}
