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
  messageBox.textContent = message;
  messageBox.className = `message ${type}`;
}

// =====================================
// REGISTER FORM
// =====================================

registerForm.addEventListener('submit', async function (event) {
  event.preventDefault();

  // Mengambil data form
  const nama_user = document.getElementById('nama_user').value.trim();
  const email = document.getElementById('email').value.trim();
  const no_telepon = document.getElementById('no_telepon').value.trim();

  const password = document.getElementById('password').value;

  const konfirmasi_password = document.getElementById(
    'konfirmasi_password',
  ).value;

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

  // Validasi panjang password
  if (password.length < 8) {
    showMessage('Password minimal 8 karakter.', 'error');
    return;
  }

  // Validasi maksimal 72 byte untuk bcrypt
  if (new TextEncoder().encode(password).length > 72) {
    showMessage('Password maksimal 72 byte.', 'error');
    return;
  }

  // Validasi konfirmasi password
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

  try {
    registerButton.disabled = true;
    registerButton.textContent = 'Memproses...';

    messageBox.className = 'message';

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

    // Kembalikan ikon mata ke kondisi tersembunyi
    document.querySelectorAll('.toggle-password').forEach((button) => {
      const targetId = button.dataset.target;
      const passwordInput = document.getElementById(targetId);

      passwordInput.type = 'password';

      button.setAttribute('aria-label', 'Tampilkan password');
      button.setAttribute('aria-pressed', 'false');

      button.innerHTML = '<i data-lucide="eye"></i>';
    });

    if (window.lucide) {
      lucide.createIcons();
    }

    // Arahkan ke halaman login setelah 2 detik
    setTimeout(() => {
      window.location.href = '/';
    }, 2000);
  } catch (error) {
    showMessage(error.message, 'error');
  } finally {
    registerButton.disabled = false;
    registerButton.textContent = 'Daftar Sekarang';
  }
});

// =====================================
// TOGGLE PASSWORD VISIBILITY
// =====================================

const eyeOpen = `
    <svg class="eye-icon" viewBox="0 0 24 24"
        fill="none" stroke="currentColor"
        stroke-width="2" stroke-linecap="round"
        stroke-linejoin="round">
        <path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/>
        <circle cx="12" cy="12" r="3"/>
    </svg>
`;

const eyeClosed = `
    <svg class="eye-icon" viewBox="0 0 24 24"
        fill="none" stroke="currentColor"
        stroke-width="2" stroke-linecap="round"
        stroke-linejoin="round">
        <path d="M3 3l18 18"/>
        <path d="M10.6 10.6a2 2 0 002.8 2.8"/>
        <path d="M9.9 5.2A11 11 0 0112 5c6.4 0 10 7 10 7a13 13 0 01-3.1 3.8"/>
        <path d="M6.2 6.2C3.5 8 2 12 2 12s3.6 7 10 7c1.5 0 2.8-.3 4-.9"/>
    </svg>
`;

document.querySelectorAll('.toggle-password').forEach((button) => {
  button.addEventListener('click', function () {
    const targetId = this.dataset.target;
    const passwordInput = document.getElementById(targetId);

    if (!passwordInput) return;

    const isHidden = passwordInput.type === 'password';

    // Tampilkan atau sembunyikan password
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
});
