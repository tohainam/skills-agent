// ─── Detail View Module ─────────────────────────────
const Detail = {
  _current: null,
  _originalData: null,

  init() {
    this._initTabs();
    this._initTagsEditor();
    this._initFormHandlers();
    this._initCopyButton();
    this._initExportButton();
    this._initPreviewToggles();
  },

  show(tc) {
    this._current = tc;
    this._originalData = JSON.parse(JSON.stringify(tc));

    // Hide dashboard if showing, restore sidebar
    if (Stats._visible) {
      document.getElementById('sidebar').classList.remove('hidden');
      document.getElementById('resizeHandle').classList.remove('hidden');
      document.getElementById('dashboardView').classList.add('hidden');
      document.getElementById('btnDashboard').classList.remove('active');
      Stats._visible = false;
    }

    document.getElementById('emptyState').classList.add('hidden');
    document.getElementById('detailView').classList.remove('hidden');

    // Header
    document.getElementById('detailId').textContent = tc.id;
    document.getElementById('detailTitle').textContent = tc.title;

    const priorityEl = document.getElementById('detailPriority');
    priorityEl.textContent = tc.priority;
    priorityEl.className = `detail-badge priority-badge ${(tc.priority || '').toLowerCase()}`;

    document.getElementById('detailModule').textContent = `Module: ${tc._module}`;
    document.getElementById('detailFile').textContent = tc._file;

    // Metadata tab
    this._fillMetadataForm(tc);

    // Content tab (render wiki images at top, then sections)
    this._renderWikiImages(tc.wiki_images || []);
    this._fillContentTab(tc);

    // Raw tab
    this._fillRawTab(tc);
  },

  hide() {
    document.getElementById('emptyState').classList.remove('hidden');
    document.getElementById('detailView').classList.add('hidden');
    this._current = null;
  },

  // ─── Tabs ───────────────────────────────────────────

  _initTabs() {
    document.querySelectorAll('.tab-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.tab-btn').forEach((b) => b.classList.remove('active'));
        document.querySelectorAll('.tab-panel').forEach((p) => p.classList.remove('active'));

        btn.classList.add('active');
        const tabId = 'tab' + btn.dataset.tab.charAt(0).toUpperCase() + btn.dataset.tab.slice(1);
        document.getElementById(tabId).classList.add('active');
      });
    });
  },

  // ─── Metadata Form ─────────────────────────────────

  _fillMetadataForm(tc) {
    document.getElementById('editTitle').value = tc.title || '';
    document.getElementById('editPriority').value = tc.priority || 'P0';
    document.getElementById('editSeverity').value = tc.severity || '';
    document.getElementById('editAutomation').value = tc.automation_status || 'manual';
    document.getElementById('editEstimated').value = tc.estimated_time || '';
    document.getElementById('editVersion').value = tc.version || '';

    // Tags
    this._renderTags(tc.tags || []);

    // Preconditions
    this._renderListEditor('preconditionsEditor', tc.preconditions || []);

    // Postconditions
    this._renderListEditor('postconditionsEditor', tc.postconditions || []);

    // Source files (read-only)
    const sfList = document.getElementById('sourceFilesList');
    sfList.innerHTML = (tc.source_files || [])
      .map((f) => `<div class="source-file">${this._escapeHtml(f)}</div>`)
      .join('');

    // Wiki sources (read-only)
    this._renderWikiSources(tc.wiki_sources || []);
  },

  // ─── Wiki Sources ─────────────────────────────────

  _renderWikiSources(sources) {
    const group = document.getElementById('wikiSourcesGroup');
    const list = document.getElementById('wikiSourcesList');

    if (!sources.length) {
      group.style.display = 'none';
      return;
    }

    group.style.display = '';
    list.innerHTML = sources.map((ws) => {
      const title = this._escapeHtml(ws.title || `Page ${ws.page_id}`);
      const spaceKey = ws.space_key ? `<span class="wiki-source-space">${this._escapeHtml(ws.space_key)}</span>` : '';
      const version = ws.version ? `<span class="wiki-source-version">v${ws.version}</span>` : '';
      const sections = (ws.sections || []).map(s => `<span class="wiki-source-section">${this._escapeHtml(s)}</span>`).join('');
      const url = ws.url || '';
      const titleHtml = url
        ? `<a href="${this._escapeHtml(url)}" target="_blank" rel="noopener" class="wiki-source-link">${title}</a>`
        : `<span class="wiki-source-title">${title}</span>`;

      return `
        <div class="wiki-source-card">
          <div class="wiki-source-header">
            <svg class="wiki-source-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M4 19.5A2.5 2.5 0 016.5 17H20"/>
              <path d="M6.5 2H20v20H6.5A2.5 2.5 0 014 19.5v-15A2.5 2.5 0 016.5 2z"/>
            </svg>
            ${titleHtml}
            ${spaceKey}
            ${version}
          </div>
          ${sections ? `<div class="wiki-source-sections">${sections}</div>` : ''}
        </div>
      `;
    }).join('');
  },

  // ─── Wiki Images ──────────────────────────────────

  _renderWikiImages(images) {
    const group = document.getElementById('wikiImagesGroup');
    const list = document.getElementById('wikiImagesList');

    if (!images.length) {
      group.style.display = 'none';
      return;
    }

    group.style.display = '';
    list.innerHTML = images.map((img, idx) => {
      const imgPath = img.path || '';
      // Strip _assets/ prefix since /assets/ route already maps to _assets/ directory
      const cleanPath = imgPath.replace(/^_assets\//, '');
      const src = imgPath.startsWith('/') ? imgPath : `/assets/${cleanPath}`;
      const desc = this._escapeHtml(img.description || imgPath.split('/').pop() || 'Image');
      const hasOcr = img.ocr_text && img.ocr_text.trim();

      return `
        <div class="wiki-image-card">
          <div class="wiki-image-thumb" data-src="${this._escapeHtml(src)}" data-caption="${desc}" title="${desc}">
            <img src="${this._escapeHtml(src)}" alt="${desc}" loading="lazy">
            <span class="wiki-image-label">${desc}</span>
          </div>
          ${hasOcr ? `
            <button type="button" class="wiki-image-ocr-toggle" data-idx="${idx}">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                <circle cx="12" cy="12" r="3"/>
              </svg>
              OCR <span class="ocr-toggle-arrow">&#9660;</span>
            </button>
            <div class="wiki-image-ocr-text hidden" data-idx="${idx}">
              <pre>${this._escapeHtml(img.ocr_text)}</pre>
            </div>
          ` : ''}
        </div>
      `;
    }).join('');

    // Attach lightbox click handlers
    list.querySelectorAll('.wiki-image-thumb').forEach((thumb) => {
      thumb.addEventListener('click', () => {
        this._openLightbox(thumb.dataset.src, thumb.dataset.caption);
      });
    });

    // Attach OCR toggle handlers
    list.querySelectorAll('.wiki-image-ocr-toggle').forEach((btn) => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const idx = btn.dataset.idx;
        const textEl = list.querySelector(`.wiki-image-ocr-text[data-idx="${idx}"]`);
        const isOpen = !textEl.classList.contains('hidden');
        textEl.classList.toggle('hidden');
        btn.classList.toggle('active', !isOpen);
        btn.querySelector('.ocr-toggle-arrow').innerHTML = isOpen ? '&#9660;' : '&#9650;';
      });
    });
  },

  _openLightbox(src, caption) {
    const lightbox = document.getElementById('lightbox');
    const img = document.getElementById('lightboxImg');
    const cap = document.getElementById('lightboxCaption');

    img.src = src;
    cap.textContent = caption || '';
    lightbox.classList.remove('hidden');

    // Close handlers
    const close = () => lightbox.classList.add('hidden');
    document.getElementById('lightboxClose').onclick = close;
    document.querySelector('.lightbox-backdrop').onclick = close;

    const onKey = (e) => {
      if (e.key === 'Escape') { close(); document.removeEventListener('keydown', onKey); }
    };
    document.addEventListener('keydown', onKey);
  },

  // ─── Tags Editor ───────────────────────────────────

  _initTagsEditor() {
    const input = document.getElementById('tagInput');
    const editor = document.querySelector('.tags-editor');

    editor.addEventListener('click', () => input.focus());

    input.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ',') {
        e.preventDefault();
        const val = input.value.trim().replace(/,/g, '');
        if (val && this._current) {
          const tags = this._getCurrentTags();
          if (!tags.includes(val)) {
            tags.push(val);
            this._renderTags(tags);
          }
          input.value = '';
        }
      } else if (e.key === 'Backspace' && !input.value) {
        const tags = this._getCurrentTags();
        if (tags.length > 0) {
          tags.pop();
          this._renderTags(tags);
        }
      }
    });
  },

  _renderTags(tags) {
    const list = document.getElementById('tagsList');
    list.innerHTML = tags
      .map(
        (tag) => `
      <span class="tag-chip">
        ${this._escapeHtml(tag)}
        <span class="tag-remove" data-tag="${this._escapeHtml(tag)}">&times;</span>
      </span>
    `
      )
      .join('');

    list.querySelectorAll('.tag-remove').forEach((btn) => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const tagToRemove = btn.dataset.tag;
        const currentTags = this._getCurrentTags().filter((t) => t !== tagToRemove);
        this._renderTags(currentTags);
      });
    });
  },

  _getCurrentTags() {
    return Array.from(document.querySelectorAll('#tagsList .tag-chip')).map((el) =>
      el.textContent.replace('×', '').trim()
    );
  },

  // ─── List Editor (preconditions/postconditions) ────

  _renderListEditor(containerId, items) {
    const container = document.getElementById(containerId);
    container.innerHTML = '';

    items.forEach((item, index) => {
      const div = document.createElement('div');
      div.className = 'list-item';
      div.innerHTML = `
        <input type="text" value="${this._escapeHtml(item)}" data-index="${index}">
        <button type="button" class="list-item-remove" title="Remove">&times;</button>
      `;

      div.querySelector('.list-item-remove').addEventListener('click', () => {
        div.remove();
      });

      container.appendChild(div);
    });

    const addBtn = document.createElement('button');
    addBtn.type = 'button';
    addBtn.className = 'list-add-btn';
    addBtn.textContent = '+ Add item';
    addBtn.addEventListener('click', () => {
      const div = document.createElement('div');
      div.className = 'list-item';
      div.innerHTML = `
        <input type="text" value="" placeholder="New condition...">
        <button type="button" class="list-item-remove" title="Remove">&times;</button>
      `;
      div.querySelector('.list-item-remove').addEventListener('click', () => div.remove());
      container.insertBefore(div, addBtn);
      div.querySelector('input').focus();
    });

    container.appendChild(addBtn);
  },

  _getListValues(containerId) {
    return Array.from(document.querySelectorAll(`#${containerId} .list-item input`))
      .map((input) => input.value.trim())
      .filter(Boolean);
  },

  // ─── Content Tab (overridden below with markdown support) ─

  // ─── Raw Tab ───────────────────────────────────────

  _fillRawTab(tc) {
    const fm = Object.entries(tc)
      .filter(([k]) => !k.startsWith('_'))
      .map(([k, v]) => `${k}: ${JSON.stringify(v)}`)
      .join('\n');

    document.getElementById('rawPreview').textContent =
      `---\n${fm}\n---\n${tc._rawContent || ''}`;
  },

  // ─── Form Handlers ────────────────────────────────

  _initFormHandlers() {
    document.getElementById('metadataForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      await this._saveMetadata();
    });

    document.getElementById('btnResetMeta').addEventListener('click', () => {
      if (this._originalData) this._fillMetadataForm(this._originalData);
    });

    document.getElementById('btnSaveContent').addEventListener('click', async () => {
      await this._saveContent();
    });

    document.getElementById('btnResetContent').addEventListener('click', () => {
      if (this._originalData) this._fillContentTab(this._originalData);
    });
  },

  async _saveMetadata() {
    if (!this._current) return;

    const data = {
      title: document.getElementById('editTitle').value.trim(),
      priority: document.getElementById('editPriority').value,
      severity: document.getElementById('editSeverity').value || undefined,
      automation_status: document.getElementById('editAutomation').value,
      estimated_time: document.getElementById('editEstimated').value.trim() || undefined,
      version: document.getElementById('editVersion').value.trim() || undefined,
      tags: this._getCurrentTags(),
      preconditions: this._getListValues('preconditionsEditor'),
      postconditions: this._getListValues('postconditionsEditor'),
    };

    Object.keys(data).forEach((k) => data[k] === undefined && delete data[k]);

    try {
      const updated = await API.updateTestCase(this._current.id, data);
      this._current = updated;
      this._originalData = JSON.parse(JSON.stringify(updated));
      this.show(updated);
      App.showToast('Metadata saved successfully', 'success');
      App.refreshSidebar();
    } catch (err) {
      App.showToast(err.message, 'error');
    }
  },

  async _saveContent() {
    if (!this._current) return;

    const data = {
      _sections: {
        Description: document.getElementById('editDescription').value,
        'Assert (Expected Results)': document.getElementById('editAssert').value,
        Notes: document.getElementById('editNotes').value,
      },
    };

    try {
      const updated = await API.updateTestCase(this._current.id, data);
      this._current = updated;
      this._originalData = JSON.parse(JSON.stringify(updated));
      this.show(updated);
      App.showToast('Content saved successfully', 'success');
    } catch (err) {
      App.showToast(err.message, 'error');
    }
  },

  // ─── Copy ID Button ──────────────────────────────

  _initCopyButton() {
    const btn = document.getElementById('btnCopyId');
    btn.addEventListener('click', () => {
      const id = document.getElementById('detailId').textContent;
      if (!id) return;
      navigator.clipboard.writeText(id).then(() => {
        btn.classList.add('copied');
        setTimeout(() => btn.classList.remove('copied'), 1500);
      });
    });
  },

  // ─── Export CSV Button ─────────────────────────────

  _initExportButton() {
    document.getElementById('btnExportExcel').addEventListener('click', () => {
      if (!this._current) return;
      API.exportExcelById(this._current.id);
    });
  },

  // ─── Markdown Preview Toggles ──────────────────────

  _initPreviewToggles() {
    this._previewStates = {};
  },

  _fillContentTab(tc) {
    const sections = tc._sections || {};

    document.getElementById('editDescription').value = sections['Description'] || '';

    // Render read-only sections with markdown if marked is available
    const arrangeEl = document.getElementById('previewArrange');
    const actEl = document.getElementById('previewAct');
    const arrangeContent = sections['Arrange (Preconditions & Test Data)'] || '(empty)';
    const actContent = sections['Act (Test Steps)'] || '(empty)';

    if (typeof marked !== 'undefined') {
      arrangeEl.innerHTML = marked.parse(arrangeContent);
      arrangeEl.classList.add('section-md-preview');
      actEl.innerHTML = marked.parse(actContent);
      actEl.classList.add('section-md-preview');
    } else {
      arrangeEl.textContent = arrangeContent;
      actEl.textContent = actContent;
    }

    document.getElementById('editAssert').value = sections['Assert (Expected Results)'] || '';
    document.getElementById('editNotes').value = sections['Notes'] || '';

    // Setup preview toggles for editable sections
    this._setupToggle('Description', 'editDescription');
    this._setupToggle('Assert', 'editAssert');
    this._setupToggle('Notes', 'editNotes');
  },

  _setupToggle(name, textareaId) {
    const textarea = document.getElementById(textareaId);
    const section = textarea.closest('.content-section');
    const titleEl = section.querySelector('.section-title');

    // Remove existing toggle button if present
    const existingBtn = titleEl.querySelector('.section-toggle-btn');
    if (existingBtn) existingBtn.remove();

    // Only add toggle if marked.js is available
    if (typeof marked === 'undefined') return;

    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'section-toggle-btn';
    btn.textContent = 'Preview';
    titleEl.appendChild(btn);

    // Remove existing preview div if present
    const existingPreview = section.querySelector('.section-md-preview');
    if (existingPreview) existingPreview.remove();

    const previewDiv = document.createElement('div');
    previewDiv.className = 'section-md-preview hidden';
    textarea.after(previewDiv);

    // Reset to edit mode
    textarea.classList.remove('hidden');
    btn.classList.remove('active');
    btn.textContent = 'Preview';

    btn.addEventListener('click', () => {
      const isPreview = btn.classList.toggle('active');
      if (isPreview) {
        previewDiv.innerHTML = marked.parse(textarea.value || '(empty)');
        textarea.classList.add('hidden');
        previewDiv.classList.remove('hidden');
        btn.textContent = 'Edit';
      } else {
        textarea.classList.remove('hidden');
        previewDiv.classList.add('hidden');
        btn.textContent = 'Preview';
      }
    });
  },

  _escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  },
};
