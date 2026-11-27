/**
 * Express error handler middleware.
 *
 * Captures unhandled errors and logs them with rich context.
 * Place this AFTER all routes: app.use(errorHandler);
 */

const logger = require('./logger');

function errorHandler(err, req, res, next) {
  const status = err.status || err.statusCode || 500;

  // Skip 401/403/404
  if ([401, 403, 404].includes(status)) {
    return next(err);
  }

  const logEntry = {
    exception_class: err.constructor?.name || 'Error',
    message: err.message,
    method: req.method,
    url: req.originalUrl,
    route: req.route?.path,
    user_id: req.user?.id || null,
    ip: req.ip,
    user_agent: req.get('user-agent'),
    referer: req.get('referer'),
    input: {
      query: req.query,
      body: sanitizeInput(req.body),
    },
    file: extractFileLocation(err),
    trace_short: extractTrace(err),
  };

  // Log file metadata for multipart uploads
  if (req.files && Object.keys(req.files).length > 0) {
    logEntry.files = Object.values(req.files)
      .flat()
      .map((f) => ({
        name: f.originalname || f.name,
        size: f.size,
        mime_type: f.mimetype,
      }));
  }

  // Validation errors (422) logged as warning
  if (status === 422 || err.name === 'ValidationError') {
    logEntry.validation_errors = err.errors || err.details;
    logger.warn(err.message, logEntry);
  } else {
    logger.error(err.message, logEntry);
  }

  res.status(status).json({
    error:
      process.env.NODE_ENV === 'development'
        ? err.message
        : 'Internal server error',
  });
}

function sanitizeInput(body) {
  if (!body || typeof body !== 'object') return body;
  const sanitized = { ...body };
  const sensitive = ['password', 'password_confirmation', 'token', 'secret'];
  for (const key of sensitive) {
    if (key in sanitized) sanitized[key] = '[REDACTED]';
  }
  return sanitized;
}

function extractFileLocation(err) {
  if (!err.stack) return null;
  const match = err.stack.match(/at\s+.+?\((.+?):(\d+):\d+\)/);
  return match ? `${match[1]}:${match[2]}` : null;
}

function extractTrace(err) {
  if (!err.stack) return [];
  return err.stack
    .split('\n')
    .slice(1, 6)
    .map((line) => line.trim().replace(/^at\s+/, ''));
}

module.exports = errorHandler;
