// ─── Search & Filter Module ─────────────────────────
const Search = {
  _allTestCases: [],
  _debounceTimer: null,

  init() {
    const searchInput = document.getElementById('globalSearch');
    const filterPriority = document.getElementById('filterPriority');

    // Search with debounce
    searchInput.addEventListener('input', () => {
      clearTimeout(this._debounceTimer);
      this._debounceTimer = setTimeout(() => this._applyFilters(), 200);
    });

    // Filter & Sort
    filterPriority.addEventListener('change', () => this._applyFilters());
    document.getElementById('sortOrder').addEventListener('change', () => this._applyFilters());

    // Keyboard shortcut: / to focus search
    document.addEventListener('keydown', (e) => {
      if (e.key === '/' && document.activeElement.tagName !== 'INPUT' &&
          document.activeElement.tagName !== 'TEXTAREA' &&
          document.activeElement.tagName !== 'SELECT') {
        e.preventDefault();
        searchInput.focus();
      }
      if (e.key === 'Escape' && document.activeElement === searchInput) {
        searchInput.value = '';
        searchInput.blur();
        this._applyFilters();
      }
    });
  },

  setData(testCases) {
    this._allTestCases = testCases;
  },

  _applyFilters() {
    const query = document.getElementById('globalSearch').value.toLowerCase().trim();
    const priority = document.getElementById('filterPriority').value;
    const sortOrder = document.getElementById('sortOrder')?.value || 'default';

    let filtered = this._allTestCases;

    // Text search
    if (query) {
      filtered = filtered.filter((tc) => {
        const wikiTitles = (tc.wiki_sources || []).map(ws => ws.title || '');
        const searchable = [
          tc.id, tc.title, tc._module,
          ...(tc.tags || []),
          ...(tc.preconditions || []),
          ...wikiTitles,
        ].join(' ').toLowerCase();
        return searchable.includes(query);
      });
    }

    // Priority filter
    if (priority) {
      filtered = filtered.filter((tc) => tc.priority === priority);
    }

    // Sort
    if (sortOrder !== 'default') {
      filtered = [...filtered].sort((a, b) => {
        switch (sortOrder) {
          case 'name-asc':
            return (a.title || '').localeCompare(b.title || '');
          case 'priority':
            return (a.priority || 'P3').localeCompare(b.priority || 'P3');
          case 'module':
            return (a._module || '').localeCompare(b._module || '');
          default:
            return 0;
        }
      });
    }

    // Set highlight query before rendering
    Sidebar.setHighlight(query);
    Sidebar.filter(filtered);
  },
};
