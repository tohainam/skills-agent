// ─── Main App Module ────────────────────────────────
const App = {
  _allTestCases: [],
  _toastTimer: null,

  async init() {
    // Init modules
    Sidebar.init((id) => this.selectTestCase(id));
    Detail.init();
    Stats.init();
    Search.init();
    this._initResize();
    this._initRefreshBtn();
    this._initExportBtn();
    this._initThemeToggle();
    this._initFileWatcher();

    // Load data
    await this.loadData();
  },

  async loadData() {
    try {
      const testCases = await API.getTestCases();
      this._allTestCases = testCases;
      Search.setData(testCases);
      Sidebar.render(testCases);
    } catch (err) {
      this.showToast('Failed to load test cases: ' + err.message, 'error');
    }
  },

  async selectTestCase(id) {
    try {
      const tc = await API.getTestCase(id);
      Detail.show(tc);
    } catch (err) {
      this.showToast(err.message, 'error');
    }
  },

  async refreshSidebar() {
    await this.loadData();
  },

  // ─── Toast ──────────────────────────────────────────

  showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    const msg = document.getElementById('toastMessage');

    clearTimeout(this._toastTimer);

    msg.textContent = message;
    toast.className = 'toast ' + type;

    this._toastTimer = setTimeout(() => {
      toast.classList.add('hidden');
    }, 3000);
  },

  // ─── Theme Toggle ──────────────────────────────────

  _initThemeToggle() {
    const btn = document.getElementById('btnTheme');
    const saved = localStorage.getItem('tc-hub-theme');
    if (saved) {
      document.documentElement.setAttribute('data-theme', saved);
    }

    btn.addEventListener('click', () => {
      const current = document.documentElement.getAttribute('data-theme');
      const next = current === 'light' ? 'dark' : 'light';

      if (next === 'dark') {
        document.documentElement.removeAttribute('data-theme');
      } else {
        document.documentElement.setAttribute('data-theme', next);
      }

      localStorage.setItem('tc-hub-theme', next);
    });
  },

  // ─── Resize Handle ─────────────────────────────────

  _initResize() {
    const handle = document.getElementById('resizeHandle');
    const sidebar = document.getElementById('sidebar');
    let startX, startW;

    handle.addEventListener('mousedown', (e) => {
      startX = e.clientX;
      startW = sidebar.offsetWidth;
      handle.classList.add('resizing');
      document.body.style.cursor = 'col-resize';
      document.body.style.userSelect = 'none';

      const onMove = (e) => {
        const diff = e.clientX - startX;
        const totalW = document.querySelector('.main-layout').offsetWidth;
        const newW = Math.min(Math.max(startW + diff, 200), totalW * 0.7);
        sidebar.style.width = newW + 'px';
      };

      const onUp = () => {
        handle.classList.remove('resizing');
        document.body.style.cursor = '';
        document.body.style.userSelect = '';
        document.removeEventListener('mousemove', onMove);
        document.removeEventListener('mouseup', onUp);
      };

      document.addEventListener('mousemove', onMove);
      document.addEventListener('mouseup', onUp);
    });
  },

  // ─── Export Button ─────────────────────────────────

  _initExportBtn() {
    const btn = document.getElementById('btnExport');
    const dropdown = document.getElementById('exportDropdown');

    btn.addEventListener('click', (e) => {
      e.stopPropagation();
      dropdown.classList.toggle('hidden');
    });

    // Close dropdown when clicking outside
    document.addEventListener('click', () => {
      dropdown.classList.add('hidden');
    });

    dropdown.addEventListener('click', (e) => {
      e.stopPropagation();
      const item = e.target.closest('.export-dropdown-item');
      if (!item) return;

      const action = item.dataset.action;
      const params = {};

      if (action === 'filtered') {
        const priority = document.getElementById('filterPriority').value;
        if (priority) params.priority = priority;
        // Check if a module is contextually selected from sidebar
        const activeItem = document.querySelector('.tc-item.active');
        if (activeItem) {
          const group = activeItem.closest('.module-group');
          if (group) params.module = group.dataset.module;
        }
      } else if (action === 'no-images') {
        params.images = 'false';
      }

      API.exportExcel(params);
      dropdown.classList.add('hidden');
    });
  },

  // ─── Refresh Button ────────────────────────────────

  _initRefreshBtn() {
    document.getElementById('btnRefresh').addEventListener('click', async () => {
      await this.loadData();
      this.showToast('Refreshed', 'success');
    });
  },

  // ─── File Watcher (SSE) ───────────────────────────

  _initFileWatcher() {
    this._connectSSE();
  },

  _connectSSE() {
    const eventSource = new EventSource('/api/events');

    eventSource.onmessage = async (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.type === 'file-change') {
          // Reload sidebar data
          await this.loadData();

          // Reload current detail if affected
          if (Detail._current) {
            try {
              const tc = await API.getTestCase(Detail._current.id);
              Detail.show(tc);
            } catch { /* file may have been deleted */ }
          }

          this.showToast('Files updated', 'success');
        }
      } catch { /* ignore parse errors */ }
    };

    eventSource.onerror = () => {
      eventSource.close();
      // Reconnect after 3s
      setTimeout(() => this._connectSSE(), 3000);
    };
  },
};

// ─── Boot ───────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => App.init());
