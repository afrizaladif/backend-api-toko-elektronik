// ======================================
// KONFIGURASI API
// ======================================

const API_BASE_URL = 'http://127.0.0.1:5000';

const DASHBOARD_URL = '/dashboard';
const LOGIN_URL = '/';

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
    window.location.replace(DASHBOARD_URL);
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
      // ======================================
      // REQUEST LOGIN KE BACKEND
      // ======================================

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
        throw new Error('JWT tidak ditemukan pada respons backend.');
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

      // Redirect ke route Flask
      window.location.replace(DASHBOARD_URL);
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
      // Aktifkan kembali tombol jika masih di halaman login
      if (!localStorage.getItem('access_token')) {
        loginButton.disabled = false;
        loginButton.textContent = 'Login ke Dashboard';
      }
    }
  });
}

// ======================================
// TOGGLE PASSWORD VISIBILITY
// ======================================

const passwordInput = document.getElementById('password');
const togglePassword = document.getElementById('togglePassword');
const eyeIcon = document.getElementById('eyeIcon');

// Ikon mata terbuka
const eyeOpen = `
<svg xmlns="http://www.w3.org/2000/svg"
     width="20" height="20"
     viewBox="0 0 24 24"
     fill="none"
     stroke="currentColor"
     stroke-width="2"
     stroke-linecap="round"
     stroke-linejoin="round">
  <path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7-10-7-10-7Z"/>
  <circle cx="12" cy="12" r="3"/>
</svg>
`;

// Ikon mata tertutup
const eyeClosed = `
<svg xmlns="http://www.w3.org/2000/svg"
     width="20" height="20"
     viewBox="0 0 24 24"
     fill="none"
     stroke="currentColor"
     stroke-width="2"
     stroke-linecap="round"
     stroke-linejoin="round">
  <path d="m3 3 18 18"/>
  <path d="M10.6 10.6a2 2 0 0 0 2.8 2.8"/>
  <path d="M9.9 5.2A10.8 10.8 0 0 1 12 5c6.4 0 10 7 10 7a15.5 15.5 0 0 1-3 3.8"/>
  <path d="M6.2 6.2A16 16 0 0 0 2 12s3.6 7 10 7c1.4 0 2.7-.3 3.8-.8"/>
</svg>
`;

if (passwordInput && togglePassword) {
  togglePassword.addEventListener('click', function () {
    const isHidden = passwordInput.type === 'password';

    // Ubah tipe input
    passwordInput.type = isHidden ? 'text' : 'password';

    // Ganti ikon
    this.innerHTML = isHidden ? eyeClosed : eyeOpen;

    // Update accessibility
    this.setAttribute(
      'aria-label',
      isHidden ? 'Sembunyikan password' : 'Tampilkan password',
    );

    this.setAttribute('aria-pressed', String(isHidden));
  });
}
