// =====================================
// UPDATE STATUS KONEKSI
// =====================================

export function setStatus(type, message, connectionStatus, statusDot) {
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
// MENAMPILKAN LOADING
// =====================================

export function showLoading(
  method,
  responseOutput,
  httpStatus,
  responseMethod,
  responseTime,
) {
  httpStatus.textContent = 'Processing...';

  httpStatus.className = 'loading';

  responseOutput.textContent = 'Mengirim request ke backend API...';

  if (responseMethod) {
    responseMethod.textContent = method;
  }

  if (responseTime) {
    responseTime.textContent = 'Menghitung...';
  }
}

// =====================================
// MENAMPILKAN HTTP RESPONSE
// =====================================

export function showHttpResponse(
  result,
  responseOutput,
  httpStatus,
  responseTime,
) {
  const details = {
    request: {
      method: result.method,
      endpoint: result.endpoint,
      origin: result.origin,
    },

    response: {
      status: result.status,
      status_text: result.statusText,
      success: result.success,
      duration_ms: result.duration,
      data: result.data,
    },
  };

  responseOutput.textContent = JSON.stringify(details, null, 2);

  httpStatus.textContent = `HTTP ${result.status} ${result.statusText}`;

  httpStatus.className = result.success ? 'success' : 'error';

  if (responseTime) {
    responseTime.textContent = `${result.duration} ms`;
  }
}

// =====================================
// MENAMPILKAN FETCH ERROR
// =====================================

export function showFetchError(
  error,
  method,
  endpoint,
  duration,
  responseOutput,
  httpStatus,
  responseTime,
) {
  httpStatus.textContent = 'Fetch Failed';

  httpStatus.className = 'error';

  if (responseTime) {
    responseTime.textContent = `${duration} ms`;
  }

  responseOutput.textContent = `REQUEST GAGAL / DIBLOKIR BROWSER

Kemungkinan penyebab: origin belum diizinkan backend (CORS) atau backend tidak aktif.

Detail Request

HTTP Method  : ${method}
Endpoint     : ${endpoint}
Origin       : ${window.location.origin}
Error Code   : FETCH_ERROR
Error Message: ${error.message || 'Failed to fetch'}
HTTP Status  : Tidak tersedia (response tidak dapat dibaca browser)`;

  console.error('API Request Error:', error);
}

// =====================================
// COPY RESPONSE
// =====================================

export async function copyResponse(responseOutput, copyResponseBtn) {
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
}
