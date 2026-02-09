// ─── Dashboard Module ───────────────────────────────
const Stats = {
  _visible: false,

  init() {
    const btn = document.getElementById('btnDashboard');
    btn.addEventListener('click', () => this.toggle());
  },

  toggle() {
    this._visible = !this._visible;
    const dashboard = document.getElementById('dashboardView');
    const emptyState = document.getElementById('emptyState');
    const detailView = document.getElementById('detailView');
    const btn = document.getElementById('btnDashboard');

    const sidebar = document.getElementById('sidebar');
    const resizeHandle = document.getElementById('resizeHandle');

    if (this._visible) {
      // Full screen: hide sidebar + resize handle
      sidebar.classList.add('hidden');
      resizeHandle.classList.add('hidden');
      dashboard.classList.remove('hidden');
      emptyState.classList.add('hidden');
      detailView.classList.add('hidden');
      btn.classList.add('active');
      this.refresh();
    } else {
      // Restore sidebar + resize handle
      sidebar.classList.remove('hidden');
      resizeHandle.classList.remove('hidden');
      dashboard.classList.add('hidden');
      btn.classList.remove('active');
      // Show empty state if no test case was selected
      if (!Detail._current) {
        emptyState.classList.remove('hidden');
      } else {
        detailView.classList.remove('hidden');
      }
    }
  },

  async refresh() {
    try {
      const [stats, testCases] = await Promise.all([
        API.getStats(),
        API.getTestCases(),
      ]);

      this._render(stats, testCases);
    } catch (err) {
      console.error('Failed to load dashboard:', err);
    }
  },

  _render(stats, testCases) {
    const container = document.getElementById('dashboardView');

    // Compute tag frequency
    const tagFreq = {};
    for (const tc of testCases) {
      for (const tag of (tc.tags || [])) {
        tagFreq[tag] = (tagFreq[tag] || 0) + 1;
      }
    }
    const sortedTags = Object.entries(tagFreq).sort((a, b) => b[1] - a[1]);

    // Compute module details
    const moduleDetails = {};
    for (const tc of testCases) {
      const mod = tc._module || 'uncategorized';
      if (!moduleDetails[mod]) moduleDetails[mod] = { total: 0, P0: 0, P1: 0, P2: 0, P3: 0 };
      moduleDetails[mod].total++;
      const p = tc.priority || 'P3';
      if (moduleDetails[mod][p] !== undefined) moduleDetails[mod][p]++;
    }

    const maxModule = Math.max(...Object.values(stats.byModule));

    container.innerHTML = `
      <!-- Header -->
      <div class="dashboard-header">
        <h2>Dashboard</h2>
        <span class="dash-subtitle">${stats.total} test cases across ${Object.keys(stats.byModule).length} modules</span>
      </div>

      <!-- Summary Cards -->
      <div class="dash-summary">
        <div class="dash-card card-total">
          <span class="dash-card-value">${stats.total}</span>
          <span class="dash-card-label">Total E2E Tests</span>
        </div>
        <div class="dash-card card-p0">
          <span class="dash-card-value">${stats.byPriority.P0 || 0}</span>
          <span class="dash-card-label">P0 Critical</span>
        </div>
        <div class="dash-card card-p1">
          <span class="dash-card-value">${stats.byPriority.P1 || 0}</span>
          <span class="dash-card-label">P1 High</span>
        </div>
        <div class="dash-card card-p2">
          <span class="dash-card-value">${stats.byPriority.P2 || 0}</span>
          <span class="dash-card-label">P2 Medium</span>
        </div>
        <div class="dash-card card-p3">
          <span class="dash-card-value">${stats.byPriority.P3 || 0}</span>
          <span class="dash-card-label">P3 Low</span>
        </div>
        ${stats.wikiLinked ? `
        <div class="dash-card card-wiki">
          <span class="dash-card-value">${stats.wikiLinked}</span>
          <span class="dash-card-label">Wiki-Linked</span>
        </div>` : ''}
      </div>

      <!-- Grid: Priority + Modules -->
      <div class="dash-grid">
        <!-- Priority Distribution -->
        <div class="dash-section">
          <div class="dash-section-title">Priority Distribution</div>
          <div class="priority-bars">
            ${['P0', 'P1', 'P2', 'P3'].map(p => {
              const count = stats.byPriority[p] || 0;
              const pct = stats.total ? Math.round((count / stats.total) * 100) : 0;
              return `
                <div class="priority-bar-row">
                  <span class="priority-bar-label" style="color: var(--${p === 'P0' ? 'success' : p === 'P1' ? 'warning' : p === 'P2' ? 'accent' : 'text-dim'})">${p}</span>
                  <div class="priority-bar-track">
                    <div class="priority-bar-fill ${p.toLowerCase()}" style="width: ${pct}%"></div>
                  </div>
                  <span class="priority-bar-count">${count} (${pct}%)</span>
                </div>
              `;
            }).join('')}
          </div>
        </div>

        <!-- Module Breakdown -->
        <div class="dash-section">
          <div class="dash-section-title">Module Breakdown</div>
          <table class="module-table">
            <thead>
              <tr><th>Module</th><th>Distribution</th><th>Count</th></tr>
            </thead>
            <tbody>
              ${Object.entries(moduleDetails).sort((a, b) => b[1].total - a[1].total).map(([name, data]) => {
                const pct = maxModule ? Math.round((data.total / maxModule) * 100) : 0;
                return `
                  <tr>
                    <td>${this._escapeHtml(name)}</td>
                    <td class="module-bar-cell">
                      <div class="module-bar-track">
                        <div class="module-bar-fill" style="width: ${pct}%"></div>
                      </div>
                    </td>
                    <td>${data.total}</td>
                  </tr>
                `;
              }).join('')}
            </tbody>
          </table>
        </div>

        <!-- Automation Status -->
        <div class="dash-section">
          <div class="dash-section-title">Automation Status</div>
          <div class="automation-rows">
            ${[
              { key: 'manual', label: 'Manual' },
              { key: 'automated', label: 'Automated' },
              { key: 'to_be_automated', label: 'To Be Automated' },
            ].map(item => {
              const count = stats.byAutomation[item.key] || 0;
              const pct = stats.total ? Math.round((count / stats.total) * 100) : 0;
              return `
                <div class="automation-row">
                  <span class="automation-dot ${item.key}"></span>
                  <span class="automation-label">${item.label}</span>
                  <span class="automation-count">${count}</span>
                  <span class="automation-pct">${pct}%</span>
                </div>
              `;
            }).join('')}
          </div>
        </div>

        ${Object.keys(stats.byWikiPage || {}).length > 0 ? `
        <!-- Wiki Pages -->
        <div class="dash-section">
          <div class="dash-section-title">Wiki Sources (${Object.keys(stats.byWikiPage).length} pages)</div>
          <div class="wiki-pages-list">
            ${Object.entries(stats.byWikiPage).map(([pageId, info]) => `
              <div class="wiki-page-row">
                <svg class="wiki-page-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M4 19.5A2.5 2.5 0 016.5 17H20"/>
                  <path d="M6.5 2H20v20H6.5A2.5 2.5 0 014 19.5v-15A2.5 2.5 0 016.5 2z"/>
                </svg>
                <span class="wiki-page-title">${this._escapeHtml(info.title)}</span>
                <span class="wiki-page-count">${info.count} TC${info.count !== 1 ? 's' : ''}</span>
              </div>
            `).join('')}
          </div>
        </div>` : ''}

        <!-- Tag Cloud -->
        <div class="dash-section">
          <div class="dash-section-title">Tags (${sortedTags.length})</div>
          <div class="tag-cloud">
            ${sortedTags.map(([tag, count]) => `
              <span class="tag-cloud-item">
                ${this._escapeHtml(tag)}
                <span class="tag-cloud-count">${count}</span>
              </span>
            `).join('')}
            ${sortedTags.length === 0 ? '<span style="color: var(--text-dim); font-size: 13px;">No tags found</span>' : ''}
          </div>
        </div>
      </div>
    `;
  },

  _escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  },
};
