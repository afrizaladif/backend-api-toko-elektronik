// =====================================
// REGISTER ELEMENTS
// =====================================

const registerForm = document.getElementById('registerForm');
const registerButton = document.getElementById('registerButton');
const messageBox = document.getElementById('message');

// =====================================
// SHOW MESSAGE
// =====================================

function showMessage(message, type) {
  if (!messageBox) return;

  messageBox.className = `message ${type}`;
  messageBox.textContent = String(message);
}

// =====================================
// MEMBUAT IKON SVG SECARA AMAN
// =====================================

function createEyeIcon(isHidden) {
  const namespace = 'http://www.w3.org/2000/svg';

  const svg = document.createElementNS(namespace, 'svg');

  svg.setAttribute('class', 'eye-icon');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('fill', 'none');
  svg.setAttribute('stroke', 'currentColor');
  svg.setAttribute('stroke-width', '2');
  svg.setAttribute('stroke-linecap', 'round');
  svg.setAttribute('stroke-linejoin', 'round');

  const elements = isHidden
    ? [
        [
          'path',
          {
            d: 'M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z',
          },
        ],
        ['circle', { cx: '12', cy: '12', r: '3' }],
      ]
    : [
        ['path', { d: 'M3 3l18 18' }],
        ['path', { d: 'M10.6 10.6a2 2 0 002.8 2.8' }],
        [
          'path',
          {
            d: 'M9.9 5.2A11 11 0 0112 5c6.4 0 10 7 10 7a13 13 0 01-3.1 3.8',
          },
        ],
        [
          'path',
          {
            d: 'M6.2 6.2C3.5 8 2 12 2 12s3.6 7 10 7c1.5 0 2.8-.3 4-.9',
          },
        ],
      ];

  elements.forEach(([tag, attributes]) => {
    const element = document.createElementNS(namespace, tag);

    Object.entries(attributes).forEach(([key, value]) => {
      element.setAttribute(key, value);
    });

    svg.appendChild(element);
  });

  return svg;
}

// =====================================
// RESET TOGGLE PASSWORD
// =====================================

function resetPasswordToggles() {
  document.querySelectorAll('.toggle-password').forEach((button) => {
    const targetId = button.dataset.target;
    const passwordInput = document.getElementById(targetId);

    if (!passwordInput) return;

    passwordInput.type = 'password';

    button.setAttribute('aria-label', 'Tampilkan password');
    button.setAttribute('aria-pressed', 'false');

    button.replaceChildren(createEyeIcon(false));
  });
}

// =====================================
// REGISTER FORM
// =====================================

if (!registerForm || !registerButton || !messageBox) {
  console.error('Elemen registrasi tidak ditemukan. Periksa register.html.');
} else {
  registerForm.addEventListener('submit', async function (event) {
    event.preventDefault();

    // =====================================
    // MENGAMBIL DATA FORM
    // =====================================

    const namaInput = document.getElementById('nama_user');
    const emailInput = document.getElementById('email');
    const teleponInput = document.getElementById('no_telepon');
    const passwordInput = document.getElementById('password');
    const konfirmasiInput = document.getElementById('konfirmasi_password');

    if (
      !namaInput ||
      !emailInput ||
      !teleponInput ||
      !passwordInput ||
      !konfirmasiInput
    ) {
      showMessage('Form registrasi tidak lengkap.', 'error');
      return;
    }

    const nama_user = namaInput.value.trim();
    const email = emailInput.value.trim();
    const no_telepon = teleponInput.value.trim();

    const password = passwordInput.value;
    const konfirmasi_password = konfirmasiInput.value;

    // =====================================
    // VALIDASI INPUT
    // =====================================

    if (
      !nama_user ||
      !email ||
      !no_telepon ||
      !password ||
      !konfirmasi_password
    ) {
      showMessage('Semua kolom wajib diisi.', 'error');
      return;
    }

    // =====================================
    // VALIDASI PASSWORD
    // =====================================

    if (password.length < 8) {
      showMessage('Password minimal 8 karakter.', 'error');
      return;
    }

    // Maksimal 72 byte untuk bcrypt
    if (new TextEncoder().encode(password).length > 72) {
      showMessage('Password maksimal 72 byte.', 'error');
      return;
    }

    // =====================================
    // VALIDASI KONFIRMASI PASSWORD
    // =====================================

    if (password !== konfirmasi_password) {
      showMessage('Konfirmasi password tidak sesuai.', 'error');
      return;
    }

    // =====================================
    // DATA REGISTER
    // =====================================

    const data = {
      nama_user,
      email,
      no_telepon,
      password,
      konfirmasi_password,
    };

    // =====================================
    // KIRIM REQUEST KE BACKEND
    // =====================================

    registerButton.disabled = true;
    registerButton.textContent = 'Memproses...';

    messageBox.className = 'message';

    try {
      const response = await fetch('/api/register', {
        method: 'POST',

        headers: {
          'Content-Type': 'application/json',
        },

        body: JSON.stringify(data),
      });

      // =====================================
      // MEMBACA RESPONSE SERVER
      // =====================================

      let result;

      try {
        result = await response.json();
      } catch {
        throw new Error('Server memberikan respons yang tidak valid.');
      }

      // =====================================
      // PENANGANAN RESPONSE ERROR
      // =====================================

      if (!response.ok) {
        throw new Error(result.message || 'Registrasi gagal.');
      }

      // =====================================
      // REGISTER BERHASIL
      // =====================================

      showMessage(
        result.message || 'Registrasi berhasil! Silakan login.',
        'success',
      );

      registerForm.reset();

      // Kembalikan semua password ke kondisi tersembunyi
      resetPasswordToggles();

      // =====================================
      // REDIRECT KE HALAMAN LOGIN
      // =====================================

      setTimeout(() => {
        window.location.href = '/';
      }, 2000);
    } catch (error) {
      console.error('Register Error:', error);

      showMessage(
        error.message || 'Terjadi kesalahan saat registrasi.',
        'error',
      );
    } finally {
      registerButton.disabled = false;
      registerButton.textContent = 'Daftar Sekarang';
    }
  });
}

// =====================================
// TOGGLE PASSWORD VISIBILITY
// =====================================

document.querySelectorAll('.toggle-password').forEach((button) => {
  button.addEventListener('click', function () {
    const targetId = this.dataset.target;
    const passwordInput = document.getElementById(targetId);

    if (!passwordInput) return;

    const isHidden = passwordInput.type === 'password';

    // Tampilkan atau sembunyikan password
    passwordInput.type = isHidden ? 'text' : 'password';

    // Ganti ikon tanpa menggunakan innerHTML
    this.replaceChildren(createEyeIcon(isHidden));

    // Update accessibility
    this.setAttribute(
      'aria-label',
      isHidden ? 'Sembunyikan password' : 'Tampilkan password',
    );

    this.setAttribute('aria-pressed', String(isHidden));
  });
});

// =====================================
// INISIALISASI IKON PASSWORD
// =====================================

resetPasswordToggles();

// =====================================
// INISIALISASI LUCIDE
// Dipindahkan dari inline script di register.html agar patuh CSP
// (script-src 'self').
// =====================================

document.addEventListener('DOMContentLoaded', function () {
  if (window.lucide) {
    window.lucide.createIcons();
  }
});
