---
name: bug-report
description: Install structured error logging, a secure /api/errors endpoint, and a /bug-report command into any Laravel or Node/Express project.
allowed-tools: Read, Write, Edit, Bash, Glob, Grep
---

# Bug Reporting — Installation Skill

This skill installs a complete error reporting system into the target project. Follow each step in order.

## Step 1: Detect Stack

Determine the project's backend framework:

- **Laravel**: Look for `artisan` or `composer.json` in the project root
- **Node/Express**: Look for `package.json` with `express` as a dependency

If neither is found, ask the user what stack they're using.

Also check for a frontend:
- Look for `package.json` in a `frontend/` subdirectory or in root alongside a `src/` directory with `.tsx`/`.jsx`/`.vue` files

## Step 2: Backend — Exception/Error Handler

### Laravel

Edit `bootstrap/app.php`:

1. Ensure these imports exist at the top:
   ```
   use Illuminate\Auth\Access\AuthorizationException;
   use Illuminate\Auth\AuthenticationException;
   use Illuminate\Support\Facades\Log;
   use Illuminate\Validation\ValidationException;
   use Symfony\Component\HttpKernel\Exception\HttpException;
   use Symfony\Component\HttpKernel\Exception\NotFoundHttpException;
   ```

2. Inside `->withExceptions(function (Exceptions $exceptions): void { ... })`, add the exception reporter from `${CLAUDE_PLUGIN_ROOT}/skills/bug-report/templates/laravel/bootstrap-exceptions.php`.

3. If the project already has a `->withExceptions()` block with reporting logic, merge carefully — don't duplicate.

4. **Ask the user**: "Are there any project-specific sensitive fields to exclude from logging (beyond password, token, secret)?" Add any extra fields to the `$request->except([...])` calls.

### Node/Express

1. Copy `${CLAUDE_PLUGIN_ROOT}/skills/bug-report/templates/node/errorHandler.js` to the project's middleware directory (e.g., `src/middleware/` or `middleware/`).

2. Wire it into the Express app AFTER all routes:
   ```js
   const errorHandler = require('./middleware/errorHandler');
   app.use(errorHandler);
   ```

3. **Ask the user** about sensitive fields to redact, and add them to the `sanitizeInput` function.

## Step 3: Backend — Log Channel

### Laravel

Edit `config/logging.php` — add the `errors` channel inside the `'channels'` array:

```php
'errors' => [
    'driver' => 'daily',
    'path' => storage_path('logs/errors.log'),
    'level' => 'warning',
    'days' => 30,
    'replace_placeholders' => true,
],
```

**Important**: Level must be `'warning'` (not `'error'`) so ValidationException entries (logged as warning) are captured.

If the project doesn't have a `security` channel (used for ban/throttle logging), add one:
```php
'security' => [
    'driver' => 'daily',
    'path' => storage_path('logs/security.log'),
    'level' => 'info',
    'days' => 90,
    'replace_placeholders' => true,
],
```

### Node/Express

1. Install dependencies:
   ```bash
   npm install winston winston-daily-rotate-file
   ```

2. Copy `${CLAUDE_PLUGIN_ROOT}/skills/bug-report/templates/node/logger.js` to the project (e.g., `src/lib/logger.js` or `utils/logger.js`).

3. Update `errorHandler.js` to import from the correct path.

4. Create the `logs/` directory and add it to `.gitignore`.

## Step 4: Backend — Endpoint `/api/errors`

### Laravel

1. Copy `${CLAUDE_PLUGIN_ROOT}/skills/bug-report/templates/laravel/ErrorLogController.php` to `app/Http/Controllers/Api/ErrorLogController.php` (adjust namespace if the project uses a different structure).

2. Add the route to `routes/api.php`:
   ```php
   Route::get('/errors', [\App\Http\Controllers\Api\ErrorLogController::class, 'index']);
   ```

   Place it outside any auth middleware groups — the controller validates the token internally.

### Node/Express

1. Copy `${CLAUDE_PLUGIN_ROOT}/skills/bug-report/templates/node/errorsRoute.js` to the project's routes directory.

2. Wire it into the Express app:
   ```js
   const errorsRoute = require('./routes/errorsRoute');
   app.use('/api/errors', errorsRoute);
   ```

   Place it before auth middleware so it's accessible without a user session.

## Step 5: Backend — SafeErrorResponse (Laravel only)

Copy `${CLAUDE_PLUGIN_ROOT}/skills/bug-report/templates/laravel/SafeErrorResponse.php` to `app/Http/Controllers/Api/Traits/SafeErrorResponse.php` (adjust namespace as needed).

This trait lets controllers handle try/catch blocks with rich logging:
```php
use SafeErrorResponse;

public function store(Request $request) {
    try {
        // ...
    } catch (\Throwable $e) {
        return $this->safeError($e, 'Could not process request');
    }
}
```

## Step 6: Configuration

### Laravel

1. Add to `.env.example`:
   ```
   ERRORS_TOKEN=
   ```

2. Add to `config/app.php` inside the return array:
   ```php
   'errors_token' => env('ERRORS_TOKEN'),
   ```

3. Tell the user: "Generate a token with `openssl rand -hex 32` and set it as ERRORS_TOKEN in your .env"

### Node/Express

1. Add to `.env.example`:
   ```
   ERRORS_TOKEN=
   LOGS_DIR=./logs
   ```

2. If using dotenv, ensure it's loaded before the errors route.

3. Tell the user: "Generate a token with `openssl rand -hex 32` and set it as ERRORS_TOKEN in your .env"

## Step 7: Frontend Utilities (Optional)

If a frontend was detected in Step 1, ask the user: "Do you want to install frontend image compression and upload error message utilities?"

If yes:
1. Copy `${CLAUDE_PLUGIN_ROOT}/skills/bug-report/templates/frontend/compressImage.ts` to the frontend's utils/helpers directory.
2. Copy `${CLAUDE_PLUGIN_ROOT}/skills/bug-report/templates/frontend/uploadErrorMessages.ts` to the same directory.

## Step 8: Install `/bug-report` Command

Copy `${CLAUDE_PLUGIN_ROOT}/skills/bug-report/templates/claude-commands/bug-report.md` to `.claude/commands/bug-report.md` in the project root.

Create the `.claude/commands/` directory if it doesn't exist.

Then add to the project's `.env.example`:
```
ERRORS_API_URL=https://your-domain.com/api/errors
```

Tell the user: "Set ERRORS_API_URL in your .env to the production URL of the /api/errors endpoint."

## Step 9: Summary

After completing all steps, show the user a summary:

```
Bug reporting system installed:

  Backend:
  - Exception handler in bootstrap/app.php (or errorHandler middleware)
  - Log channel: errors (daily rotation, 30 days)
  - Endpoint: GET /api/errors (token-protected, throttled, IP ban)
  - SafeErrorResponse trait (Laravel only)

  Config:
  - ERRORS_TOKEN in .env.example + config
  - ERRORS_API_URL in .env.example (for /bug-report command)

  Frontend (if installed):
  - compressImage.ts — image compression for uploads
  - uploadErrorMessages.ts — user-friendly upload error messages

  Commands:
  - /bug-report — fetch and analyze production errors

  Next steps:
  1. Generate token: openssl rand -hex 32
  2. Set ERRORS_TOKEN in production .env
  3. Set ERRORS_API_URL in your local .env
  4. Deploy and trigger a test error to verify logging
```
