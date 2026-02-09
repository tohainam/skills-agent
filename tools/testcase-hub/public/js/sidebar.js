// ─── Sidebar Module ─────────────────────────────────
const Sidebar = {
  _testCases: [],
  _activeId: null,
  _onSelect: null,
  _highlightQuery: '',
  _focusedIndex: -1,

  init(onSelect) {
    this._onSelect = onSelect;
    this._initKeyboardNav();
  },

  setHighlight(query) {
    this._highlightQuery = query.trim().toLowerCase();
  },

  render(testCases) {
    this._testCases = testCases;
    const tree = document.getElementById('sidebarTree');
    const countEl = document.getElementById('sidebarCount');

    countEl.textContent = testCases.length;

    // Group by module
    const groups = {};
    for (const tc of testCases) {
      const mod = tc._module || 'uncategorized';
      if (!groups[mod]) groups[mod] = [];
      groups[mod].push(tc);
    }

    tree.innerHTML = '';

    for (const [moduleName, items] of Object.entries(groups).sort()) {
      const group = document.createElement('div');
      group.className = 'module-group';
      group.dataset.module = moduleName;

      group.innerHTML = `
        <div class="module-header">
          <svg class="module-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M6 9l6 6 6-6"/>
          </svg>
          <span class="module-name">${this._escapeHtml(moduleName)}</span>
          <span class="module-count">${items.length}</span>
        </div>
        <div class="module-items">
          ${items.map((tc) => this._renderItem(tc)).join('')}
        </div>
      `;

      // Toggle collapse
      const header = group.querySelector('.module-header');
      header.addEventListener('click', () => {
        group.classList.toggle('collapsed');
      });

      tree.appendChild(group);
    }

    // Attach click handlers to items
    tree.querySelectorAll('.tc-item').forEach((el) => {
      el.addEventListener('click', () => {
        const id = el.dataset.id;
        this.setActive(id);
        if (this._onSelect) this._onSelect(id);
      });
    });
  },

  _renderItem(tc) {
    const priority = (tc.priority || 'P3').toLowerCase();
    const id = tc.id || 'Unknown';
    const title = tc.title || 'Untitled';

    const wikiIcon = (tc.wiki_sources && tc.wiki_sources.length > 0)
      ? `<svg class="tc-item-wiki" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" title="Wiki-linked">
           <path d="M4 19.5A2.5 2.5 0 016.5 17H20"/>
           <path d="M6.5 2H20v20H6.5A2.5 2.5 0 014 19.5v-15A2.5 2.5 0 016.5 2z"/>
         </svg>`
      : '';

    return `
      <div class="tc-item" data-id="${this._escapeHtml(id)}">
        <span class="tc-item-priority ${priority}"></span>
        <span class="tc-item-id">${this._highlightText(this._escapeHtml(id))}</span>
        <span class="tc-item-title" title="${this._escapeHtml(title)}">${this._highlightText(this._escapeHtml(title))}</span>
        ${wikiIcon}
      </div>
    `;
  },

  _highlightText(text) {
    if (!this._highlightQuery) return text;
    const escaped = this._highlightQuery.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const regex = new RegExp(`(${escaped})`, 'gi');
    return text.replace(regex, '<mark>$1</mark>');
  },

  setActive(id) {
    this._activeId = id;
    document.querySelectorAll('.tc-item').forEach((el) => {
      el.classList.toggle('active', el.dataset.id === id);
    });
  },

  filter(testCases) {
    this.render(testCases);
    this._focusedIndex = -1;
    // Re-apply active state
    if (this._activeId) {
      this.setActive(this._activeId);
    }
  },

  // ─── Keyboard Navigation ──────────────────────────

  _initKeyboardNav() {
    document.addEventListener('keydown', (e) => {
      // Only respond if no input/textarea/select is focused
      const tag = document.activeElement.tagName;
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;

      const items = this._getVisibleItems();
      if (!items.length) return;

      if (e.key === 'ArrowDown' || e.key === 'j') {
        e.preventDefault();
        this._focusedIndex = Math.min(this._focusedIndex + 1, items.length - 1);
        this._applyFocus(items);
      } else if (e.key === 'ArrowUp' || e.key === 'k') {
        e.preventDefault();
        this._focusedIndex = Math.max(this._focusedIndex - 1, 0);
        this._applyFocus(items);
      } else if (e.key === 'Enter' && this._focusedIndex >= 0) {
        e.preventDefault();
        const item = items[this._focusedIndex];
        if (item) {
          const id = item.dataset.id;
          this.setActive(id);
          if (this._onSelect) this._onSelect(id);
        }
      }
    });
  },

  _getVisibleItems() {
    return Array.from(
      document.querySelectorAll('.module-group:not(.collapsed) .tc-item')
    );
  },

  _applyFocus(items) {
    // Clear previous focus
    document.querySelectorAll('.tc-item.focused').forEach((el) => el.classList.remove('focused'));

    if (this._focusedIndex >= 0 && this._focusedIndex < items.length) {
      const item = items[this._focusedIndex];
      item.classList.add('focused');

      // Auto-expand parent group if collapsed
      const group = item.closest('.module-group');
      if (group && group.classList.contains('collapsed')) {
        group.classList.remove('collapsed');
      }

      // Scroll into view
      item.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    }
  },

  _escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  },
};
