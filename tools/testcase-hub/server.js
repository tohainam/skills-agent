const express = require('express');
const path = require('path');
const fs = require('fs');
const matter = require('gray-matter');
const { glob } = require('glob');
const chokidar = require('chokidar');

const app = express();
const PORT = 3456;

// Resolve test-cases directory relative to project root (2 levels up from tools/testcase-hub)
const PROJECT_ROOT = path.resolve(__dirname, '..', '..');
const TEST_CASES_DIR = path.join(PROJECT_ROOT, 'test-cases');

app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));

// ─── Helpers ────────────────────────────────────────────

function parseTestCaseFile(filePath) {
  const raw = fs.readFileSync(filePath, 'utf-8');
  const { data: frontmatter, content } = matter(raw);

  // Extract body sections
  const sections = parseBodySections(content);

  // Derive module from directory name
  const relPath = path.relative(TEST_CASES_DIR, filePath);
  const module = path.dirname(relPath);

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

// ─── API Routes ─────────────────────────────────────────

// GET /api/test-cases - List all test cases
app.get('/api/test-cases', async (req, res) => {
  try {
    const files = await glob('**/*.md', {
      cwd: TEST_CASES_DIR,
      ignore: ['_*', '**/README.md'],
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
      ignore: ['_*', '**/README.md'],
    });

    const stats = {
      total: 0,
      byPriority: { P0: 0, P1: 0, P2: 0, P3: 0 },
      byType: {},
      byModule: {},
      byAutomation: { manual: 0, automated: 0, to_be_automated: 0 },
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
