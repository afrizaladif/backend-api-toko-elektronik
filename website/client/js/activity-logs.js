document.addEventListener('DOMContentLoaded', () => {
  // ======================================
  // KONFIGURASI API
  // ======================================

  const API_BASE_URL = 'http://127.0.0.1:5000';
  const LOGS_API = `${API_BASE_URL}/api/activity-logs`;
  const PAGE_SIZE = 10;

  // ======================================
  // ELEMEN HTML
  // ======================================

  const refreshLogsButton = document.getElementById('refreshLogsButton');
  const refreshLogsLabel = document.getElementById('refreshLogsLabel');
  const deleteAllLogsButton = document.getElementById('deleteAllLogsButton');

  const accessDenied = document.getElementById('accessDenied');
  const logsContent = document.getElementById('logsContent');

  const statTotal = document.getElementById('statTotal');
  const statSuccess = document.getElementById('statSuccess');
  const statWarning = document.getElementById('statWarning');
  const statError = document.getElementById('statError');

  const logSummary = document.getElementById('logSummary');
  const searchLogs = document.getElementById('searchLogs');
  const filterUserId = document.getElementById('filterUserId');
  const filterRole = document.getElementById('filterRole');
  const filterMethod = document.getElementById('filterMethod');
  const filterLevel = document.getElementById('filterLevel');
  const filterStatus = document.getElementById('filterStatus');

  const logsState = document.getElementById('logsState');
  const logsStateTitle = document.getElementById('logsStateTitle');
  const logsStateDescription = document.getElementById('logsStateDescription');
  const logsTableWrapper = document.getElementById('logsTableWrapper');
  const logsTableBody = document.getElementById('logsTableBody');

  const logsPagination = document.getElementById('logsPagination');
  const paginationInfo = document.getElementById('paginationInfo');
  const prevPageButton = document.getElementById('prevPageButton');
  const nextPageButton = document.getElementById('nextPageButton');

  const logDetailModal = document.getElementById('logDetailModal');
  const closeDetailModal = document.getElementById('closeDetailModal');
  const closeDetailButton = document.getElementById('closeDetailButton');

  const detailIdLog = document.getElementById('detailIdLog');
  const detailWaktu = document.getElementById('detailWaktu');
  const detailAktivitas = document.getElementById('detailAktivitas');
  const detailEndpoint = document.getElementById('detailEndpoint');
  const detailMethod = document.getElementById('detailMethod');
  const detailStatus = document.getElementById('detailStatus');
  const detailLevel = document.getElementById('detailLevel');
  const detailDuration = document.getElementById('detailDuration');
  const detailUser = document.getElementById('detailUser');
  const detailRole = document.getElementById('detailRole');
  const detailIp = document.getElementById('detailIp');
  const detailErrorRow = document.getElementById('detailErrorRow');
  const detailError = document.getElementById('detailError');

  const deleteLogsModal = document.getElementById('deleteLogsModal');
  const cancelDeleteLogs = document.getElementById('cancelDeleteLogs');
  const confirmDeleteLogs = document.getElementById('confirmDeleteLogs');

  const logsToast = document.getElementById('logsToast');

  // ======================================
  // VALIDASI ELEMEN
  // ======================================

  const requiredElements = [
    refreshLogsButton,
    refreshLogsLabel,
    deleteAllLogsButton,
    accessDenied,
    logsContent,
    statTotal,
    statSuccess,
    statWarning,
    statError,
    logSummary,
    searchLogs,
    filterUserId,
    filterRole,
    filterMethod,
    filterLevel,
    filterStatus,
    logsState,
    logsStateTitle,
    logsStateDescription,
    logsTableWrapper,
    logsTableBody,
    logsPagination,
    paginationInfo,
    prevPageButton,
    nextPageButton,
    logDetailModal,
    closeDetailModal,
    closeDetailButton,
    deleteLogsModal,
    cancelDeleteLogs,
    confirmDeleteLogs,
    logsToast,
  ];

  if (requiredElements.some((element) => !element)) {
    console.error(
      'Elemen HTML activity log tidak ditemukan. Periksa activity-logs.html.',
    );
    return;
  }

  // ======================================
  // STATE
  // ======================================

  const state = {
    logs: [],
    filteredLogs: [],
    page: 1,
    loading: false,
    deleting: false,
  };

  let toastTimer = null;

  // ======================================
  // HELPER ROLE & TOKEN
  // ======================================

  function getStoredUser() {
    try {
      const storedUser = localStorage.getItem('user');
      if (!storedUser) return null;

      const userData = JSON.parse(storedUser);
      return userData.user || userData.data || userData;
    } catch (error) {
      console.error('Gagal membaca data pengguna:', error);
      return null;
    }
  }

  function isAdmin() {
    const user = getStoredUser();
    return Boolean(user && user.role === 'admin');
  }

  function getAccessToken() {
    return localStorage.getItem('access_token');
  }

  function handleSessionExpired(message) {
    if (typeof window.logoutExpiredSession === 'function') {
      window.logoutExpiredSession(message);
    } else {
      window.location.replace('/');
    }
  }

  // ======================================
  // HELPER FORMAT
  // ======================================

  function escapeHtml(value) {
    return String(value ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function parseDate(value) {
    if (!value) return null;

    const date = new Date(String(value).replace(' ', 'T'));
    return Number.isNaN(date.getTime()) ? null : date;
  }

  function formatDateTime(value) {
    const date = parseDate(value);

    if (!date) {
      return { date: value || '-', time: '' };
    }

    return {
      date: date.toLocaleDateString('id-ID', {
        day: '2-digit',
        month: 'short',
        year: 'numeric',
      }),
      time: date
        .toLocaleTimeString('id-ID', {
          hour: '2-digit',
          minute: '2-digit',
          second: '2-digit',
        })
        .replace(/\./g, ':'),
    };
  }

  function formatFullDateTime(value) {
    const date = parseDate(value);

    if (!date) return value || '-';

    return date.toLocaleString('id-ID', {
      dateStyle: 'long',
      timeStyle: 'medium',
    });
  }

  function formatDuration(value) {
    if (value === null || value === undefined || value === '') return '-';

    const seconds = Number(value);

    if (Number.isNaN(seconds)) return '-';

    if (seconds < 1) {
      const milliseconds = seconds * 1000;
      const digits = milliseconds < 10 ? 2 : 1;
      return `${milliseconds.toFixed(digits)} ms`;
    }

    return `${seconds.toFixed(3)} s`;
  }

  function getMethodClass(method) {
    const normalized = String(method || '').toUpperCase();
    const allowed = ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'];

    return allowed.includes(normalized) ? normalized.toLowerCase() : 'other';
  }

  function getStatusClass(statusCode) {
    const code = Number(statusCode);

    if (code >= 200 && code < 300) return 'success';
    if (code >= 300 && code < 400) return 'redirect';
    if (code >= 400 && code < 500) return 'warning';
    if (code >= 500) return 'error';
    return 'other';
  }

  function getLevelClass(level) {
    const normalized = String(level || '').toUpperCase();

    if (normalized === 'INFO') return 'info';
    if (normalized === 'WARNING') return 'warning';
    if (normalized === 'ERROR') return 'error';
    return 'other';
  }

  // ======================================
  // STATE TAMPILAN
  // ======================================

  function showState(type, title, description) {
    logsState.className = `logs-state ${type}`.trim();
    logsStateTitle.textContent = title;
    logsStateDescription.textContent = description;
    logsState.hidden = false;
    logsTableWrapper.hidden = true;
    logsPagination.hidden = true;
  }

  function showToast(message, type = '') {
    logsToast.textContent = message;
    logsToast.className = `logs-toast ${type}`.trim();
    logsToast.hidden = false;

    if (toastTimer) {
      clearTimeout(toastTimer);
    }

    toastTimer = setTimeout(() => {
      logsToast.hidden = true;
    }, 4000);
  }

  function showAccessDenied() {
    logsContent.hidden = true;
    accessDenied.hidden = false;
    refreshLogsButton.hidden = true;
    deleteAllLogsButton.hidden = true;
  }

  // ======================================
  // STATISTIK
  // ======================================

  function renderStats() {
    const total = state.logs.length;
    let success = 0;
    let warning = 0;
    let error = 0;

    state.logs.forEach((log) => {
      const statusClass = getStatusClass(log.status_code);

      if (statusClass === 'success' || statusClass === 'redirect') {
        success += 1;
      } else if (statusClass === 'warning') {
        warning += 1;
      } else if (statusClass === 'error') {
        error += 1;
      }
    });

    statTotal.textContent = total;
    statSuccess.textContent = success;
    statWarning.textContent = warning;
    statError.textContent = error;
  }

  // ======================================
  // FILTER
  // ======================================

  function applyFilters() {
    const query = searchLogs.value.trim().toLowerCase();
    const userId = filterUserId.value.trim().toLowerCase();
    const role = filterRole.value.trim().toLowerCase();
    const method = filterMethod.value.toUpperCase();
    const level = filterLevel.value.toUpperCase();
    const statusGroup = filterStatus.value;

    state.filteredLogs = state.logs.filter((log) => {
      if (userId && !String(log.id_user || '').toLowerCase().includes(userId)) {
        return false;
      }

      if (role && String(log.role || '').toLowerCase() !== role) {
        return false;
      }

      if (method && String(log.method || '').toUpperCase() !== method) {
        return false;
      }

      if (level && String(log.level || '').toUpperCase() !== level) {
        return false;
      }

      if (statusGroup) {
        const statusDigit = String(log.status_code ?? '')[0];
        if (`${statusDigit}xx` !== statusGroup) {
          return false;
        }
      }

      if (!query) return true;

      const haystack = [
        log.id_log,
        log.id_user,
        log.role,
        log.aktivitas,
        log.endpoint,
        log.method,
        log.level,
        log.status_code,
        log.ip_address,
        log.error_message,
      ]
        .join(' ')
        .toLowerCase();

      return haystack.includes(query);
    });

    state.page = 1;
    renderTable();
  }

  // ======================================
  // RENDER TABEL
  // ======================================

  function renderTable() {
    const total = state.filteredLogs.length;
    const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));

    if (state.page > totalPages) {
      state.page = totalPages;
    }

    if (total === 0) {
      logsTableBody.replaceChildren();

      if (state.logs.length === 0) {
        logSummary.textContent = 'Belum ada activity log yang tercatat.';
        showState(
          '',
          'Belum ada activity log',
          'Aktivitas API akan otomatis muncul di halaman ini setelah ada request.',
        );
      } else {
        logSummary.textContent =
          'Tidak ada log yang sesuai dengan pencarian atau filter.';
        showState(
          '',
          'Log tidak ditemukan',
          'Coba ubah kata kunci pencarian atau reset filter yang dipilih.',
        );
      }

      return;
    }

    const startIndex = (state.page - 1) * PAGE_SIZE;
    const endIndex = Math.min(startIndex + PAGE_SIZE, total);
    const pageLogs = state.filteredLogs.slice(startIndex, endIndex);

    logsState.hidden = true;
    logsTableWrapper.hidden = false;
    logsPagination.hidden = false;

    logSummary.textContent =
      state.filteredLogs.length === state.logs.length
        ? `${state.logs.length} aktivitas tercatat, diurutkan dari yang terbaru.`
        : `Menampilkan ${state.filteredLogs.length} dari ${state.logs.length} aktivitas.`;

    logsTableBody.innerHTML = pageLogs
      .map((log, index) => {
        const dateTime = formatDateTime(log.created_at);
        const method = String(log.method || '-').toUpperCase();
        const statusClass = getStatusClass(log.status_code);
        const level = String(log.level || '-').toUpperCase();
        const levelClass = getLevelClass(log.level);
        const dataIndex = startIndex + index;
        const errorMessage = log.error_message
          ? `<span class="activity-error" title="${escapeHtml(
              log.error_message,
            )}">${escapeHtml(log.error_message)}</span>`
          : '';

        return `
          <tr>
            <td class="time-cell">
              <span class="time-date">${escapeHtml(dateTime.date)}</span>
              <span class="time-hour">${escapeHtml(dateTime.time)}</span>
            </td>
            <td class="activity-cell">
              <strong>${escapeHtml(log.aktivitas || '-')}</strong>
              ${errorMessage}
            </td>
            <td class="endpoint-cell">
              <div class="endpoint-line">
                <span class="method-pill ${getMethodClass(method)}">${escapeHtml(
                  method,
                )}</span>
                <span class="endpoint-path">${escapeHtml(log.endpoint || '-')}</span>
              </div>
            </td>
            <td class="user-cell">${escapeHtml(log.id_user || '-')}</td>
            <td class="role-cell">
              <span class="role-badge ${escapeHtml(
                String(log.role || '').toLowerCase(),
              )}">${escapeHtml(log.role || '-')}</span>
            </td>
            <td>
              <span class="status-badge ${statusClass}">${escapeHtml(
                log.status_code ?? '-',
              )}</span>
            </td>
            <td>
              <span class="level-badge ${levelClass}">${escapeHtml(level)}</span>
            </td>
            <td class="duration-cell">${escapeHtml(
              formatDuration(log.execution_time),
            )}</td>
            <td class="text-right">
              <button
                type="button"
                class="detail-button"
                data-log-index="${dataIndex}"
              >
                Lihat
              </button>
            </td>
          </tr>
        `;
      })
      .join('');

    paginationInfo.textContent = `Menampilkan ${startIndex + 1}–${endIndex} dari ${total} log`;

    prevPageButton.disabled = state.page <= 1;
    nextPageButton.disabled = state.page >= totalPages;
  }

  // ======================================
  // AMBIL DATA ACTIVITY LOG
  // ======================================

  async function fetchLogs() {
    if (state.loading) return;

    state.loading = true;
    refreshLogsButton.disabled = true;
    refreshLogsLabel.textContent = 'Memuat...';

    if (state.logs.length === 0) {
      showState(
        'loading',
        'Memuat activity log...',
        'Mengambil data terbaru dari backend API.',
      );
    }

    try {
      const token = getAccessToken();

      const response = await fetch(LOGS_API, {
        method: 'GET',
        headers: {
          Accept: 'application/json',
          Authorization: `Bearer ${token || ''}`,
          'X-CORS-Test': 'true',
        },
        cache: 'no-store',
      });

      if (response.status === 401) {
        handleSessionExpired(
          'Sesi login telah berakhir. Silakan login kembali.',
        );
        return;
      }

      if (response.status === 403) {
        showAccessDenied();
        return;
      }

      const responseText = await response.text();
      let data;

      try {
        data = JSON.parse(responseText);
      } catch {
        throw new Error('Respons backend bukan JSON yang valid.');
      }

      if (!response.ok) {
        throw new Error(
          data.message ||
            data.error ||
            `Gagal memuat activity log (HTTP ${response.status}).`,
        );
      }

      state.logs = Array.isArray(data.data) ? data.data : [];
      renderStats();
      applyFilters();
    } catch (error) {
      console.error('Fetch activity log error:', error);

      logSummary.textContent = 'Gagal memuat activity log.';
      showState(
        'error',
        'Gagal memuat activity log',
        error.message || 'Terjadi kesalahan saat menghubungi backend API.',
      );
      showToast(
        error.message || 'Terjadi kesalahan saat menghubungi backend API.',
        'error',
      );
    } finally {
      state.loading = false;
      refreshLogsButton.disabled = false;
      refreshLogsLabel.textContent = 'Muat Ulang';
    }
  }

  // ======================================
  // DETAIL LOG
  // ======================================

  function openDetail(log) {
    detailIdLog.textContent = log.id_log || '-';
    detailWaktu.textContent = formatFullDateTime(log.created_at);
    detailAktivitas.textContent = log.aktivitas || '-';
    detailEndpoint.textContent = log.endpoint || '-';
    detailMethod.textContent = log.method || '-';
    detailStatus.textContent = log.status_code ?? '-';
    detailLevel.textContent = log.level || '-';
    detailDuration.textContent = formatDuration(log.execution_time);
    detailUser.textContent = log.id_user || '-';
    detailRole.textContent = log.role || '-';
    detailIp.textContent = log.ip_address || '-';

    if (log.error_message) {
      detailError.textContent = log.error_message;
      detailErrorRow.hidden = false;
    } else {
      detailError.textContent = '-';
      detailErrorRow.hidden = true;
    }

    logDetailModal.hidden = false;
  }

  function closeDetail() {
    logDetailModal.hidden = true;
  }

  // ======================================
  // HAPUS SEMUA LOG
  // ======================================

  function openDeleteModal() {
    if (state.deleting) return;
    deleteLogsModal.hidden = false;
  }

  function closeDeleteModal() {
    if (state.deleting) return;
    deleteLogsModal.hidden = true;
  }

  async function deleteAllLogs() {
    if (state.deleting) return;

    state.deleting = true;
    confirmDeleteLogs.disabled = true;
    cancelDeleteLogs.disabled = true;
    confirmDeleteLogs.textContent = 'Menghapus...';

    try {
      const token = getAccessToken();

      const response = await fetch(LOGS_API, {
        method: 'DELETE',
        headers: {
          Accept: 'application/json',
          Authorization: `Bearer ${token || ''}`,
          'X-CORS-Test': 'true',
        },
      });

      if (response.status === 401) {
        deleteLogsModal.hidden = true;
        handleSessionExpired(
          'Sesi login telah berakhir. Silakan login kembali.',
        );
        return;
      }

      if (response.status === 403) {
        deleteLogsModal.hidden = true;
        showAccessDenied();
        return;
      }

      const responseText = await response.text();
      let data;

      try {
        data = JSON.parse(responseText);
      } catch {
        throw new Error('Respons backend bukan JSON yang valid.');
      }

      if (!response.ok) {
        throw new Error(
          data.message ||
            data.error ||
            `Gagal menghapus activity log (HTTP ${response.status}).`,
        );
      }

      deleteLogsModal.hidden = true;
      showToast(data.message || 'Semua activity log berhasil dihapus.', 'success');

      state.logs = [];
      renderStats();
      await fetchLogs();
    } catch (error) {
      console.error('Delete activity log error:', error);
      deleteLogsModal.hidden = true;
      showToast(
        error.message || 'Terjadi kesalahan saat menghapus activity log.',
        'error',
      );
    } finally {
      state.deleting = false;
      confirmDeleteLogs.disabled = false;
      cancelDeleteLogs.disabled = false;
      confirmDeleteLogs.textContent = 'Ya, Hapus Semua';
    }
  }

  // ======================================
  // EVENT LISTENER
  // ======================================

  refreshLogsButton.addEventListener('click', fetchLogs);
  deleteAllLogsButton.addEventListener('click', openDeleteModal);
  cancelDeleteLogs.addEventListener('click', closeDeleteModal);
  confirmDeleteLogs.addEventListener('click', deleteAllLogs);

  deleteLogsModal.addEventListener('click', (event) => {
    if (event.target === deleteLogsModal) {
      closeDeleteModal();
    }
  });

  closeDetailModal.addEventListener('click', closeDetail);
  closeDetailButton.addEventListener('click', closeDetail);

  logDetailModal.addEventListener('click', (event) => {
    if (event.target === logDetailModal) {
      closeDetail();
    }
  });

  document.addEventListener('keydown', (event) => {
    if (event.key !== 'Escape') return;

    if (!logDetailModal.hidden) {
      closeDetail();
    }

    if (!deleteLogsModal.hidden) {
      closeDeleteModal();
    }
  });

  logsTableBody.addEventListener('click', (event) => {
    const button = event.target.closest('.detail-button');
    if (!button) return;

    const index = Number(button.dataset.logIndex);
    const log = state.filteredLogs[index];

    if (log) {
      openDetail(log);
    }
  });

  searchLogs.addEventListener('input', applyFilters);
  filterUserId.addEventListener('input', applyFilters);
  filterRole.addEventListener('change', applyFilters);
  filterMethod.addEventListener('change', applyFilters);
  filterLevel.addEventListener('change', applyFilters);
  filterStatus.addEventListener('change', applyFilters);

  prevPageButton.addEventListener('click', () => {
    if (state.page <= 1) return;
    state.page -= 1;
    renderTable();
  });

  nextPageButton.addEventListener('click', () => {
    const totalPages = Math.max(
      1,
      Math.ceil(state.filteredLogs.length / PAGE_SIZE),
    );

    if (state.page >= totalPages) return;
    state.page += 1;
    renderTable();
  });

  // ======================================
  // INISIALISASI
  // ======================================

  if (!isAdmin()) {
    showAccessDenied();
    return;
  }

  fetchLogs();
});
