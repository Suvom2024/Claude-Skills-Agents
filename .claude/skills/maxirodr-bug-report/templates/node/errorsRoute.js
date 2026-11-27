/**
 * GET /api/errors endpoint for fetching error logs.
 *
 * Usage:
 *   const errorsRoute = require('./errorsRoute');
 *   app.use('/api/errors', errorsRoute);
 *
 * Query params:
 *   - date: YYYY-MM-DD (default: today)
 *   - search: keyword filter
 *
 * Auth: Bearer token or ?token= query param, validated against ERRORS_TOKEN env var.
 */

const express = require('express');
const fs = require('fs');
const path = require('path');
const router = express.Router();

// In-memory throttle (for single-process; use Redis for cluster mode)
const attempts = new Map();
const banned = new Set();

function cleanupThrottle() {
  const now = Date.now();
  for (const [key, data] of attempts) {
    if (now - data.start > 3600000) attempts.delete(key);
  }
}
setInterval(cleanupThrottle, 600000);

router.get('/', (req, res) => {
  const ip = req.ip;

  // Check ban (24h)
  if (banned.has(ip)) {
    return res.status(403).json({ error: 'Banned' });
  }

  // Throttle: max 10 attempts per hour
  const now = Date.now();
  const record = attempts.get(ip) || { count: 0, start: now };
  if (now - record.start > 3600000) {
    record.count = 0;
    record.start = now;
  }
  record.count++;
  attempts.set(ip, record);

  if (record.count > 10) {
    banned.add(ip);
    setTimeout(() => banned.delete(ip), 86400000); // 24h ban
    console.warn(`[errors] Banned IP: ${ip}`);
    return res.status(403).json({ error: 'Banned' });
  }

  // Validate token
  const token =
    req.headers.authorization?.replace('Bearer ', '') || req.query.token;
  const expectedToken = process.env.ERRORS_TOKEN;

  if (!token || !expectedToken || token !== expectedToken) {
    console.warn(`[errors] Unauthorized attempt from ${ip}`);
    return res.status(401).json({ error: 'Unauthorized' });
  }

  // Auth OK - reset throttle
  attempts.delete(ip);

  const date = req.query.date || new Date().toISOString().slice(0, 10);
  const search = req.query.search;
  const logsDir = process.env.LOGS_DIR || path.join(process.cwd(), 'logs');
  const logFile = path.join(logsDir, `errors-${date}.log`);

  if (!fs.existsSync(logFile)) {
    const available = fs
      .readdirSync(logsDir)
      .filter((f) => f.startsWith('errors-') && f.endsWith('.log'))
      .map((f) => f.replace('errors-', '').replace('.log', ''))
      .sort();

    return res.status(404).json({
      error: `No logs found for date ${date}`,
      available_dates: available,
    });
  }

  const content = fs.readFileSync(logFile, 'utf8');
  let entries;

  try {
    // Try JSON-per-line format (winston default)
    entries = content
      .split('\n')
      .filter((line) => line.trim())
      .map((line) => {
        const parsed = JSON.parse(line);
        return {
          timestamp: parsed.timestamp,
          level: parsed.level,
          message: parsed.message,
          action: parsed.action || null,
          method: parsed.method || null,
          url: parsed.url || null,
          user_id: parsed.user_id || null,
          ip: parsed.ip || null,
          user_agent: parsed.user_agent || null,
          input: parsed.input || null,
          exception_class: parsed.exception_class || null,
          file: parsed.file || null,
          trace_short: parsed.trace_short || null,
          validation_errors: parsed.validation_errors || undefined,
          files: parsed.files || undefined,
        };
      });
  } catch {
    entries = [{ message: 'Failed to parse log file', raw: content.slice(0, 5000) }];
  }

  // Search filter
  if (search) {
    const term = search.toLowerCase();
    entries = entries.filter((e) => {
      const haystack = [
        e.message,
        e.action,
        e.url,
        e.exception_class,
        JSON.stringify(e.input || {}),
      ]
        .join(' ')
        .toLowerCase();
      return haystack.includes(term);
    });
  }

  res.json({
    date,
    total: entries.length,
    errors: entries,
  });
});

module.exports = router;
