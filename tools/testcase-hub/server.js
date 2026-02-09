const express = require('express');
const path = require('path');
const fs = require('fs');
const matter = require('gray-matter');
const { glob } = require('glob');
const chokidar = require('chokidar');
const ExcelJS = require('exceljs');

const app = express();
const PORT = 3456;

// Resolve test-cases directory relative to project root (2 levels up from tools/testcase-hub)
const PROJECT_ROOT = path.resolve(__dirname, '..', '..');
const TEST_CASES_DIR = path.join(PROJECT_ROOT, 'test-cases');

app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));

// Serve wiki assets (downloaded images from Confluence)
const ASSETS_DIR = path.join(TEST_CASES_DIR, '_assets');
app.use('/assets', express.static(ASSETS_DIR));

// ─── Helpers ────────────────────────────────────────────

function parseTestCaseFile(filePath) {
  const raw = fs.readFileSync(filePath, 'utf-8');
  const { data: frontmatter, content } = matter(raw);

  // Extract body sections
  const sections = parseBodySections(content);

  // Derive module from directory name
  const relPath = path.relative(TEST_CASES_DIR, filePath);
  const module = path.dirname(relPath);

  // Inject OCR text for wiki images (read from .txt sidecar files)
  if (Array.isArray(frontmatter.wiki_images)) {
    frontmatter.wiki_images = frontmatter.wiki_images.map((img) => {
      if (!img.path) return img;
      const cleanPath = img.path.replace(/^_assets\//, '');
      const txtPath = path.join(ASSETS_DIR, cleanPath + '.txt');
      if (fs.existsSync(txtPath)) {
        return { ...img, ocr_text: fs.readFileSync(txtPath, 'utf-8') };
      }
      return img;
    });
  }

  return {
    ...frontmatter,
    _file: path.basename(filePath),
    _path: relPath,
    _module: module === '.' ? 'uncategorized' : module,
    _sections: sections,
    _rawContent: content,
  };
}

function parseBodySections(content) {
  const sections = {};
  const lines = content.split('\n');
  let currentSection = null;
  let currentLines = [];

  for (const line of lines) {
    const headerMatch = line.match(/^## (.+)/);
    if (headerMatch) {
      if (currentSection) {
        sections[currentSection] = currentLines.join('\n').trim();
      }
      currentSection = headerMatch[1].trim();
      currentLines = [];
    } else if (currentSection) {
      currentLines.push(line);
    }
  }
  if (currentSection) {
    sections[currentSection] = currentLines.join('\n').trim();
  }

  return sections;
}

function rebuildMarkdown(frontmatter, sections, rawContent) {
  // Rebuild body from sections while preserving order from original
  const lines = rawContent.split('\n');
  const result = [];
  let currentSection = null;
  let skipUntilNextHeader = false;
  const updatedSections = { ...sections };

  for (const line of lines) {
    const headerMatch = line.match(/^## (.+)/);
    if (headerMatch) {
      const sectionName = headerMatch[1].trim();
      if (currentSection && skipUntilNextHeader) {
        // We were skipping a replaced section, now write the new content
      }
      result.push(line);
      currentSection = sectionName;
      if (updatedSections[sectionName] !== undefined) {
        result.push('');
        result.push(updatedSections[sectionName]);
        delete updatedSections[sectionName];
        skipUntilNextHeader = true;
      } else {
        skipUntilNextHeader = false;
      }
    } else if (!skipUntilNextHeader) {
      result.push(line);
    }
  }

  const body = result.join('\n');
  return matter.stringify(body, frontmatter);
}

// ─── Excel Export Helpers ────────────────────────────────

const EXCEL_COLUMNS = [
  { header: 'ID', key: 'id', width: 16 },
  { header: 'Title', key: 'title', width: 45 },
  { header: 'Module', key: 'module', width: 18 },
  { header: 'Suite', key: 'suite', width: 14 },
  { header: 'Priority', key: 'priority', width: 10 },
  { header: 'Severity', key: 'severity', width: 12 },
  { header: 'Tags', key: 'tags', width: 28 },
  { header: 'Automation', key: 'automation_status', width: 16 },
  { header: 'Est. Time', key: 'estimated_time', width: 12 },
  { header: 'Version', key: 'version', width: 10 },
  { header: 'Created', key: 'created_date', width: 13 },
  { header: 'Preconditions', key: 'preconditions', width: 40 },
  { header: 'Description', key: 'description', width: 50 },
  { header: 'Arrange', key: 'arrange', width: 50 },
  { header: 'Act (Steps)', key: 'act', width: 50 },
  { header: 'Assert', key: 'assert', width: 50 },
  { header: 'Edge Cases', key: 'edge_cases', width: 40 },
  { header: 'Notes', key: 'notes', width: 40 },
  { header: 'Screenshots', key: 'wiki_images_count', width: 13 },
];

const PRIORITY_FILLS = {
  P0: { type: 'pattern', pattern: 'solid', fgColor: { argb: 'FFDCFCE7' } },
  P1: { type: 'pattern', pattern: 'solid', fgColor: { argb: 'FFFFF7CD' } },
  P2: { type: 'pattern', pattern: 'solid', fgColor: { argb: 'FFDBEAFE' } },
  P3: { type: 'pattern', pattern: 'solid', fgColor: { argb: 'FFF1F5F9' } },
};

function tcToRow(tc) {
  const s = tc._sections || {};
  return {
    id: tc.id || '',
    title: tc.title || '',
    module: tc._module || '',
    suite: tc.suite || '',
    priority: tc.priority || '',
    severity: tc.severity || '',
    tags: (tc.tags || []).join('; '),
    automation_status: tc.automation_status || '',
    estimated_time: tc.estimated_time || '',
    version: tc.version || '',
    created_date: tc.created_date || '',
    preconditions: (tc.preconditions || []).join('\n'),
    description: s['Description'] || '',
    arrange: s['Arrange (Preconditions & Test Data)'] || '',
    act: s['Act (Test Steps)'] || '',
    assert: s['Assert (Expected Results)'] || '',
    edge_cases: s['Edge Cases to Consider'] || '',
    notes: s['Notes'] || '',
    wiki_images_count: Array.isArray(tc.wiki_images) ? tc.wiki_images.length : 0,
  };
}

async function generateExcel(testCases, includeImages) {
  const workbook = new ExcelJS.Workbook();
  workbook.creator = 'TestCase Hub';
  workbook.created = new Date();

  const ws = workbook.addWorksheet('Test Cases');

  // Determine how many screenshot pairs (image + info) needed
  let maxImages = 0;
  if (includeImages) {
    for (const tc of testCases) {
      const count = Array.isArray(tc.wiki_images) ? tc.wiki_images.length : 0;
      if (count > maxImages) maxImages = count;
    }
  }

  // Build columns: base + pairs of (image, info) per screenshot
  const columns = [...EXCEL_COLUMNS];
  const imgStartCol = EXCEL_COLUMNS.length; // 0-indexed
  for (let i = 0; i < maxImages; i++) {
    columns.push({ header: `Screenshot ${i + 1}`, key: `img_${i}`, width: 52 });
    columns.push({ header: `Screenshot ${i + 1} Info`, key: `img_info_${i}`, width: 35 });
  }
  ws.columns = columns;

  // Style header row
  const headerRow = ws.getRow(1);
  headerRow.font = { bold: true, color: { argb: 'FFFFFFFF' }, size: 11 };
  headerRow.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: 'FF1E293B' } };
  headerRow.alignment = { vertical: 'middle', wrapText: true };
  headerRow.height = 28;

  // Add data rows and embed images inline
  const IMG_HEIGHT = 250;
  const IMG_WIDTH = 360;

  for (const tc of testCases) {
    const row = ws.addRow(tcToRow(tc));
    row.alignment = { vertical: 'top', wrapText: true };

    // Priority color
    const priority = tc.priority || '';
    if (PRIORITY_FILLS[priority]) {
      row.getCell('priority').fill = PRIORITY_FILLS[priority];
    }

    // Embed images in this row
    if (includeImages && Array.isArray(tc.wiki_images)) {
      let hasImage = false;
      tc.wiki_images.forEach((img, idx) => {
        if (!img.path) return;
        const cleanPath = img.path.replace(/^_assets\//, '');
        const imgFile = path.join(ASSETS_DIR, cleanPath);
        if (!fs.existsSync(imgFile)) return;

        const ext = path.extname(cleanPath).toLowerCase().replace('.', '');
        const extension = ext === 'jpg' ? 'jpeg' : ext;

        const imageId = workbook.addImage({
          buffer: fs.readFileSync(imgFile),
          extension,
        });

        // Image column (even offset: 0, 2, 4...)
        const imgColIdx = imgStartCol + (idx * 2);
        ws.addImage(imageId, {
          tl: { col: imgColIdx, row: row.number - 1 + 0.1 },
          ext: { width: IMG_WIDTH, height: IMG_HEIGHT },
          editAs: 'oneCell',
        });

        // Info column (odd offset: 1, 3, 5...) - description + OCR
        const infoColIdx = imgColIdx + 1;
        const infoCell = row.getCell(infoColIdx + 1);
        const parts = [];
        if (img.description) parts.push(img.description);
        if (img.ocr_text && img.ocr_text.trim()) {
          parts.push('--- OCR ---');
          parts.push(img.ocr_text.trim());
        }
        infoCell.value = parts.join('\n');
        infoCell.alignment = { vertical: 'top', wrapText: true };
        infoCell.font = { size: 10, color: { argb: 'FF64748B' } };

        hasImage = true;
      });

      if (hasImage) {
        row.height = 200;
      }
    }
  }

  // Auto-filter & freeze header (only on base columns)
  ws.autoFilter = { from: 'A1', to: { row: 1, column: EXCEL_COLUMNS.length } };
  ws.views = [{ state: 'frozen', ySplit: 1 }];

  // Thin borders on data cells (base columns only)
  const border = {
    top: { style: 'thin', color: { argb: 'FFE2E8F0' } },
    bottom: { style: 'thin', color: { argb: 'FFE2E8F0' } },
  };
  ws.eachRow((row, rowNum) => {
    if (rowNum > 1) {
      for (let c = 1; c <= EXCEL_COLUMNS.length; c++) {
        row.getCell(c).border = border;
      }
    }
  });

  return workbook;
}

// ─── API Routes ─────────────────────────────────────────

// GET /api/test-cases - List all test cases
app.get('/api/test-cases', async (req, res) => {
  try {
    const files = await glob('**/*.md', {
      cwd: TEST_CASES_DIR,
      ignore: ['_*', '_*/**', '**/README.md'],
    });

    const testCases = files.map((f) => {
      const filePath = path.join(TEST_CASES_DIR, f);
      return parseTestCaseFile(filePath);
    });

    // Sort by module then ID
    testCases.sort((a, b) => {
      if (a._module !== b._module) return a._module.localeCompare(b._module);
      return (a.id || '').localeCompare(b.id || '');
    });

    res.json(testCases);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// GET /api/test-cases/:id - Get single test case by ID
app.get('/api/test-cases/:id', (req, res) => {
  try {
    const id = req.params.id.toUpperCase();
    const files = fs.readdirSync(TEST_CASES_DIR, { recursive: true });
    const match = files.find((f) => {
      if (typeof f !== 'string' || !f.endsWith('.md') || f.startsWith('_')) return false;
      const filePath = path.join(TEST_CASES_DIR, f);
      if (!fs.statSync(filePath).isFile()) return false;
      const raw = fs.readFileSync(filePath, 'utf-8');
      const { data } = matter(raw);
      return data.id === id;
    });

    if (!match) {
      return res.status(404).json({ error: `Test case ${id} not found` });
    }

    const filePath = path.join(TEST_CASES_DIR, match);
    const tc = parseTestCaseFile(filePath);
    res.json(tc);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// PUT /api/test-cases/:id - Update a test case
app.put('/api/test-cases/:id', (req, res) => {
  try {
    const id = req.params.id.toUpperCase();
    const updates = req.body;

    // Find the file
    const files = fs.readdirSync(TEST_CASES_DIR, { recursive: true });
    const match = files.find((f) => {
      if (typeof f !== 'string' || !f.endsWith('.md') || f.startsWith('_')) return false;
      const filePath = path.join(TEST_CASES_DIR, f);
      if (!fs.statSync(filePath).isFile()) return false;
      const raw = fs.readFileSync(filePath, 'utf-8');
      const { data } = matter(raw);
      return data.id === id;
    });

    if (!match) {
      return res.status(404).json({ error: `Test case ${id} not found` });
    }

    const filePath = path.join(TEST_CASES_DIR, match);
    const raw = fs.readFileSync(filePath, 'utf-8');
    const { data: frontmatter, content } = matter(raw);
    const sections = parseBodySections(content);

    // Separate frontmatter updates from section updates
    const { _sections: sectionUpdates, ...frontmatterUpdates } = updates;

    // Merge frontmatter (only known fields)
    const editableFields = [
      'title', 'priority', 'type', 'tags', 'severity',
      'automation_status', 'estimated_time', 'version',
      'author', 'preconditions', 'postconditions',
    ];

    for (const field of editableFields) {
      if (frontmatterUpdates[field] !== undefined) {
        frontmatter[field] = frontmatterUpdates[field];
      }
    }

    // Update modified_date
    frontmatter.modified_date = new Date().toISOString().split('T')[0];

    // Merge section updates
    if (sectionUpdates) {
      const editableSections = ['Description', 'Notes',
        'Assert (Expected Results)', 'Arrange (Preconditions & Test Data)'];
      for (const section of editableSections) {
        if (sectionUpdates[section] !== undefined) {
          sections[section] = sectionUpdates[section];
        }
      }
    }

    // Rebuild and write
    const newContent = rebuildMarkdown(frontmatter, sections, content);
    fs.writeFileSync(filePath, newContent, 'utf-8');

    // Return updated test case
    const updated = parseTestCaseFile(filePath);
    res.json(updated);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// GET /api/stats - Coverage statistics
app.get('/api/stats', async (req, res) => {
  try {
    const files = await glob('**/*.md', {
      cwd: TEST_CASES_DIR,
      ignore: ['_*', '_*/**', '**/README.md'],
    });

    const stats = {
      total: 0,
      byPriority: { P0: 0, P1: 0, P2: 0, P3: 0 },
      byType: {},
      byModule: {},
      byAutomation: { manual: 0, automated: 0, to_be_automated: 0 },
      wikiLinked: 0,
      byWikiPage: {},
    };

    for (const f of files) {
      const filePath = path.join(TEST_CASES_DIR, f);
      const raw = fs.readFileSync(filePath, 'utf-8');
      const { data } = matter(raw);

      stats.total++;

      if (data.priority && stats.byPriority[data.priority] !== undefined) {
        stats.byPriority[data.priority]++;
      }

      const type = data.type || 'unknown';
      stats.byType[type] = (stats.byType[type] || 0) + 1;

      const mod = path.dirname(f);
      const moduleName = mod === '.' ? 'uncategorized' : mod;
      stats.byModule[moduleName] = (stats.byModule[moduleName] || 0) + 1;

      const autoStatus = data.automation_status || 'manual';
      if (stats.byAutomation[autoStatus] !== undefined) {
        stats.byAutomation[autoStatus]++;
      }

      // Wiki sources tracking
      if (data.wiki_sources && Array.isArray(data.wiki_sources) && data.wiki_sources.length > 0) {
        stats.wikiLinked++;
        for (const ws of data.wiki_sources) {
          const pageId = String(ws.page_id || '');
          if (pageId) {
            if (!stats.byWikiPage[pageId]) {
              stats.byWikiPage[pageId] = { title: ws.title || pageId, count: 0 };
            }
            stats.byWikiPage[pageId].count++;
          }
        }
      }
    }

    res.json(stats);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// GET /api/suites - List modules/suites
app.get('/api/suites', async (req, res) => {
  try {
    const entries = fs.readdirSync(TEST_CASES_DIR, { withFileTypes: true });
    const suites = entries
      .filter((e) => e.isDirectory() && !e.name.startsWith('_'))
      .map((e) => e.name);
    res.json(suites);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// ─── Excel Export Routes ────────────────────────────────

// GET /api/export/excel - Batch export
app.get('/api/export/excel', async (req, res) => {
  try {
    const files = await glob('**/*.md', {
      cwd: TEST_CASES_DIR,
      ignore: ['_*', '_*/**', '**/README.md'],
    });

    let testCases = files.map((f) => {
      const filePath = path.join(TEST_CASES_DIR, f);
      return parseTestCaseFile(filePath);
    });

    // Apply filters
    if (req.query.module) {
      testCases = testCases.filter((tc) => tc._module === req.query.module);
    }
    if (req.query.priority) {
      testCases = testCases.filter((tc) => tc.priority === req.query.priority);
    }
    if (req.query.ids) {
      const ids = req.query.ids.split(',').map((id) => id.trim().toUpperCase());
      testCases = testCases.filter((tc) => ids.includes(tc.id));
    }

    testCases.sort((a, b) => {
      if (a._module !== b._module) return a._module.localeCompare(b._module);
      return (a.id || '').localeCompare(b.id || '');
    });

    const includeImages = req.query.images !== 'false';
    const workbook = await generateExcel(testCases, includeImages);
    const date = new Date().toISOString().split('T')[0];

    res.setHeader('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');
    res.setHeader('Content-Disposition', `attachment; filename="testcases-export-${date}.xlsx"`);
    await workbook.xlsx.write(res);
    res.end();
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// GET /api/export/excel/:id - Single test case export
app.get('/api/export/excel/:id', async (req, res) => {
  try {
    const id = req.params.id.toUpperCase();
    const files = fs.readdirSync(TEST_CASES_DIR, { recursive: true });
    const match = files.find((f) => {
      if (typeof f !== 'string' || !f.endsWith('.md') || f.startsWith('_')) return false;
      const filePath = path.join(TEST_CASES_DIR, f);
      if (!fs.statSync(filePath).isFile()) return false;
      const raw = fs.readFileSync(filePath, 'utf-8');
      const { data } = matter(raw);
      return data.id === id;
    });

    if (!match) {
      return res.status(404).json({ error: `Test case ${id} not found` });
    }

    const filePath = path.join(TEST_CASES_DIR, match);
    const tc = parseTestCaseFile(filePath);
    const includeImages = req.query.images !== 'false';
    const workbook = await generateExcel([tc], includeImages);

    res.setHeader('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');
    res.setHeader('Content-Disposition', `attachment; filename="${id}-export.xlsx"`);
    await workbook.xlsx.write(res);
    res.end();
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// ─── File Watcher (SSE) ─────────────────────────────────

const sseClients = new Set();
let debounceTimer = null;

app.get('/api/events', (req, res) => {
  res.writeHead(200, {
    'Content-Type': 'text/event-stream',
    'Cache-Control': 'no-cache',
    Connection: 'keep-alive',
  });

  res.write('data: {"type":"connected"}\n\n');
  sseClients.add(res);

  req.on('close', () => {
    sseClients.delete(res);
  });
});

function broadcastChange(filePath) {
  const relPath = path.relative(TEST_CASES_DIR, filePath);
  const data = JSON.stringify({ type: 'file-change', file: relPath });
  for (const client of sseClients) {
    client.write(`data: ${data}\n\n`);
  }
}

// Watch test-cases directory for .md file changes
const watcher = chokidar.watch(TEST_CASES_DIR, {
  ignored: /(^|[\/\\])\../, // ignore dotfiles
  persistent: true,
  ignoreInitial: true,
});

watcher.on('all', (event, filePath) => {
  if (!filePath.endsWith('.md')) return;
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(() => broadcastChange(filePath), 500);
});

// ─── Start Server ───────────────────────────────────────

app.listen(PORT, () => {
  console.log(`\n  TestCase Hub running at http://localhost:${PORT}`);
  console.log(`  Reading test cases from: ${TEST_CASES_DIR}\n`);

  // Auto-open browser if --open flag
  if (process.argv.includes('--open')) {
    const { exec } = require('child_process');
    const cmd = process.platform === 'darwin' ? 'open' :
                process.platform === 'win32' ? 'start' : 'xdg-open';
    exec(`${cmd} http://localhost:${PORT}`);
  }
});
