<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\Log;

class ErrorLogController extends Controller
{
    /**
     * Fetch error logs from the server.
     *
     * GET /api/errors (Authorization: Bearer xxx)
     * GET /api/errors?date=2026-03-04
     * GET /api/errors?date=2026-03-04&search=keyword
     *
     * Protected by ERRORS_TOKEN.
     */
    public function index(Request $request): JsonResponse
    {
        $ip = $request->ip();

        // Check ban
        if (Cache::has("errors_banned:{$ip}")) {
            return response()->json(['error' => 'Banned'], 403);
        }

        // Throttle: max 10 attempts per hour
        $throttleKey = "errors_attempts:{$ip}";
        $attempts = (int) Cache::get($throttleKey, 0);

        if ($attempts >= 10) {
            Cache::put("errors_banned:{$ip}", true, now()->addDays(1));
            Log::channel('security')->warning('errors_log.banned', ['ip' => $ip]);
            return response()->json(['error' => 'Banned'], 403);
        }

        Cache::put($throttleKey, $attempts + 1, now()->addHour());

        // Validate token via header (Authorization: Bearer xxx) or query param
        $token = $request->bearerToken() ?? $request->query('token');

        if (!$token || !config('app.errors_token') || $token !== config('app.errors_token')) {
            Log::channel('security')->warning('errors_log.unauthorized', ['ip' => $ip]);
            return response()->json(['error' => 'Unauthorized'], 401);
        }

        // Auth OK - reset throttle
        Cache::forget($throttleKey);

        $date = $request->query('date', now()->toDateString());
        $search = $request->query('search');
        $logFile = storage_path("logs/errors-{$date}.log");

        if (!file_exists($logFile)) {
            // List available log dates
            $available = collect(glob(storage_path('logs/errors-*.log')))
                ->map(fn ($f) => basename($f, '.log'))
                ->map(fn ($name) => str_replace('errors-', '', $name))
                ->sort()
                ->values()
                ->all();

            return response()->json([
                'error' => "No logs found for date {$date}",
                'available_dates' => $available,
            ], 404);
        }

        $content = file_get_contents($logFile);

        // Parse log entries (each entry starts with [YYYY-MM-DD HH:MM:SS])
        $entries = preg_split('/(?=\[\d{4}-\d{2}-\d{2}\s\d{2}:\d{2}:\d{2}\])/', $content, -1, PREG_SPLIT_NO_EMPTY);

        $parsed = collect($entries)->map(function ($entry) {
            preg_match('/^\[(\d{4}-\d{2}-\d{2}\s\d{2}:\d{2}:\d{2})\]/', $entry, $tsMatch);
            $timestamp = $tsMatch[1] ?? null;

            preg_match('/\]\s+(\w+)\.(\w+):/', $entry, $levelMatch);
            $level = $levelMatch[2] ?? 'error';

            preg_match('/\w+\.\w+:\s(.+?)(?:\s*\{|\s*$)/m', $entry, $msgMatch);
            $message = trim($msgMatch[1] ?? '');

            $context = [];
            if (preg_match('/(\{.*\})\s*$/s', $entry, $jsonMatch)) {
                $decoded = json_decode($jsonMatch[1], true);
                if (json_last_error() === JSON_ERROR_NONE) {
                    $context = $decoded;
                }
            }

            $parsed = [
                'timestamp'       => $timestamp,
                'level'           => $level,
                'message'         => $message,
                'action'          => $context['action'] ?? null,
                'method'          => $context['method'] ?? null,
                'url'             => $context['url'] ?? null,
                'user_id'         => $context['user_id'] ?? null,
                'ip'              => $context['ip'] ?? null,
                'user_agent'      => $context['user_agent'] ?? null,
                'input'           => $context['input'] ?? null,
                'exception_class' => $context['exception_class'] ?? null,
                'file'            => $context['file'] ?? null,
                'trace_short'     => $context['trace_short'] ?? null,
            ];

            if (isset($context['validation_errors'])) {
                $parsed['validation_errors'] = $context['validation_errors'];
            }

            if (isset($context['files'])) {
                $parsed['files'] = $context['files'];
            }

            return $parsed;
        });

        // Filter by search term
        if ($search) {
            $search = mb_strtolower($search);
            $parsed = $parsed->filter(function ($entry) use ($search) {
                $haystack = mb_strtolower(
                    ($entry['message'] ?? '') . ' ' .
                    ($entry['action'] ?? '') . ' ' .
                    ($entry['url'] ?? '') . ' ' .
                    ($entry['exception_class'] ?? '') . ' ' .
                    json_encode($entry['input'] ?? [])
                );
                return str_contains($haystack, $search);
            });
        }

        $entries = $parsed->values()->all();

        return response()->json([
            'date'   => $date,
            'total'  => count($entries),
            'errors' => $entries,
        ]);
    }
}
