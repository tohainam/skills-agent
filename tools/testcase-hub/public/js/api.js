// ─── API Client ─────────────────────────────────────
const API = {
  async getTestCases() {
    const res = await fetch('/api/test-cases');
    if (!res.ok) throw new Error('Failed to fetch test cases');
    return res.json();
  },

  async getTestCase(id) {
    const res = await fetch(`/api/test-cases/${encodeURIComponent(id)}`);
    if (!res.ok) throw new Error(`Failed to fetch test case ${id}`);
    return res.json();
  },

  async updateTestCase(id, data) {
    const res = await fetch(`/api/test-cases/${encodeURIComponent(id)}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.error || 'Failed to update test case');
    }
    return res.json();
  },

  async getStats() {
    const res = await fetch('/api/stats');
    if (!res.ok) throw new Error('Failed to fetch stats');
    return res.json();
  },

  async getSuites() {
    const res = await fetch('/api/suites');
    if (!res.ok) throw new Error('Failed to fetch suites');
    return res.json();
  },

  exportExcel(params = {}) {
    const query = new URLSearchParams(params).toString();
    const url = '/api/export/excel' + (query ? '?' + query : '');
    this._triggerDownload(url);
  },

  exportExcelById(id) {
    this._triggerDownload(`/api/export/excel/${encodeURIComponent(id)}`);
  },

  _triggerDownload(url) {
    const a = document.createElement('a');
    a.href = url;
    a.style.display = 'none';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
  },
};
