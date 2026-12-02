const endpointInput = document.getElementById('endpoint');
const tokenInput = document.getElementById('token');
const testButton = document.getElementById('testButton');
const resultBox = document.getElementById('result');
const responseBox = document.getElementById('response');

function showResult(type, title, message) {
  resultBox.className = `result ${type}`;
  resultBox.replaceChildren();

  const heading = document.createElement('strong');
  heading.textContent = title;

  const paragraph = document.createElement('p');
  paragraph.textContent = message;

  resultBox.append(heading, paragraph);
}

testButton.addEventListener('click', async () => {
  const endpoint = endpointInput.value.trim();
  const token = tokenInput.value.trim();

  if (!endpoint) {
    showResult(
      'error',
      'URL belum diisi',
      'Masukkan URL endpoint API terlebih dahulu.',
    );
    return;
  }

  const headers = {
    'X-CORS-Test': 'true',
  };

  if (token) {
    headers['Authorization'] = token.startsWith('Bearer ')
      ? token
      : `Bearer ${token}`;
  }

  testButton.disabled = true;
  testButton.textContent = 'Sedang menguji...';

  showResult(
    'neutral',
    'Pengujian berlangsung',
    'Browser sedang mengirim request ke backend.',
  );

  responseBox.textContent = 'Menunggu respons...';

  try {
    const response = await fetch(endpoint, {
      method: 'GET',
      headers: headers,
    });

    const responseText = await response.text();
    let formattedResponse = responseText;

    try {
      formattedResponse = JSON.stringify(JSON.parse(responseText), null, 2);
    } catch {
      // Tampilkan respons sebagai teks biasa jika bukan JSON.
    }

    responseBox.textContent = formattedResponse || '(Respons kosong)';

    if (response.status === 401 || response.status === 403) {
      showResult(
        'warning',
        'CORS BERHASIL — autentikasi ditolak',
        `Browser berhasil membaca respons backend. HTTP Status: ${response.status}. Periksa token atau hak akses endpoint.`,
      );
    } else if (response.ok) {
      showResult(
        'success',
        'CORS BERHASIL',
        `Browser berhasil menerima respons backend. HTTP Status: ${response.status}.`,
      );
    } else {
      showResult(
        'warning',
        'CORS BERHASIL — API mengembalikan error',
        `Browser berhasil membaca respons backend. HTTP Status: ${response.status}. Periksa respons API di bawah.`,
      );
    }
  } catch (error) {
    responseBox.textContent = error.message;

    showResult(
      'error',
      'Request gagal atau diblokir browser',
      'Kemungkinan CORS belum mengizinkan origin ini, preflight OPTIONS gagal, backend tidak berjalan, atau URL endpoint salah. Periksa Console dan Network pada DevTools.',
    );
  } finally {
    testButton.disabled = false;
    testButton.textContent = 'Mulai Pengujian CORS';
  }
});
