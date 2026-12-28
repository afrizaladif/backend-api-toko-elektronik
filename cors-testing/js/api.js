import { API_URL, METHODS_WITH_ID, METHODS_WITH_BODY } from './config.js?v=3';

// =====================================
// KIRIM REQUEST API
// =====================================

export async function sendRequest({ method, productId, token, body }) {
  let endpoint = API_URL;

  // =====================================
  // MENENTUKAN ENDPOINT
  // =====================================

  if (METHODS_WITH_ID.includes(method)) {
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

  if (METHODS_WITH_BODY.includes(method)) {
    headers['Content-Type'] = 'application/json';

    options.body = JSON.stringify(body);
  }

  // =====================================
  // FETCH API
  // =====================================

  const startTime = performance.now();

  const response = await fetch(endpoint, options);

  const duration = Math.round(performance.now() - startTime);

  // =====================================
  // AMBIL RESPONSE
  // =====================================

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

  return {
    method: method,
    endpoint: endpoint,
    origin: window.location.origin,

    status: response.status,
    statusText: response.statusText,
    success: response.ok,

    duration: duration,
    data: data,
  };
}
