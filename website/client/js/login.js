// ======================================
// KONFIGURASI API
// ======================================

const API_BASE_URL = 'http://127.0.0.1:5000';

// ======================================
// ELEMEN HTML
// ======================================

const loginForm = document.getElementById('loginForm');
const loginButton = document.getElementById('loginButton');
const loginMessage = document.getElementById('loginMessage');

// ======================================
// VALIDASI ELEMEN HALAMAN
// ======================================

if (!loginForm || !loginButton || !loginMessage) {
  console.error('Elemen login tidak ditemukan. Periksa kembali login.html.');
} else {
  // ======================================
  // CEK STATUS LOGIN
  // ======================================

  const existingToken = localStorage.getItem('access_token');

  if (existingToken) {
    window.location.replace('dashboard.html');
  }

  // ======================================
  // MENAMPILKAN PESAN
  // ======================================

  function showMessage(type, message) {
    loginMessage.className = `message ${type}`;
    loginMessage.textContent = message;
  }

  // ======================================
  // PROSES LOGIN
  // ======================================

  loginForm.addEventListener('submit', async (event) => {
    event.preventDefault();

    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value;

    // Validasi input
    if (!email || !password) {
      showMessage('error', 'Email dan password wajib diisi.');
      return;
    }

    // Mengubah status tombol
    loginButton.disabled = true;
    loginButton.textContent = 'Sedang login...';

    loginMessage.className = 'message hidden';

    try {
      // Mengirim request login ke backend
      const response = await fetch(`${API_BASE_URL}/api/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CORS-Test': 'true',
        },
        body: JSON.stringify({
          email: email,
          password: password,
        }),
      });

      // ======================================
      // MEMBACA RESPONS BACKEND
      // ======================================

      const responseText = await response.text();

      let data;

      try {
        data = JSON.parse(responseText);
      } catch {
        throw new Error('Respons backend bukan JSON yang valid.');
      }

      // Memeriksa status HTTP
      if (!response.ok) {
        throw new Error(
          data.message ||
            data.error ||
            `Login gagal. HTTP Status: ${response.status}`,
        );
      }

      // ======================================
      // MENGAMBIL JWT TOKEN
      // ======================================

      const token =
        data.access_token ||
        data.token ||
        data.accessToken ||
        data.data?.access_token ||
        data.data?.token;

      if (!token || typeof token !== 'string') {
        throw new Error(
          'Login berhasil, tetapi JWT tidak ditemukan pada respons backend. Periksa format JSON dari endpoint /api/login.',
        );
      }

      // ======================================
      // MENYIMPAN TOKEN
      // ======================================

      localStorage.setItem('access_token', token);

      // Mengambil informasi pengguna
      const user = data.user || data.data?.user || {};

      localStorage.setItem('user_email', user.email || email);

      // ======================================
      // LOGIN BERHASIL
      // ======================================

      showMessage('success', 'Login berhasil! Mengarahkan ke dashboard...');

      loginButton.textContent = 'Login Berhasil';

      // Mengarahkan ke dashboard
      setTimeout(() => {
        window.location.replace('dashboard.html');
      }, 700);
    } catch (error) {
      // ======================================
      // MENANGANI ERROR
      // ======================================

      console.error('Login Error:', error);

      showMessage(
        'error',
        error.message || 'Terjadi kesalahan saat menghubungi backend.',
      );
    } finally {
      // Mengaktifkan kembali tombol jika masih di halaman login
      if (!localStorage.getItem('access_token')) {
        loginButton.disabled = false;
        loginButton.textContent = 'Login ke Dashboard';
      }
    }
  });
}
