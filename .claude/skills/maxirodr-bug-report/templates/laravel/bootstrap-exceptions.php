<?php

/**
 * Exception handler snippet for bootstrap/app.php
 *
 * Add this inside ->withExceptions(function (Exceptions $exceptions): void { ... })
 *
 * Required imports at the top of bootstrap/app.php:
 *   use Illuminate\Auth\Access\AuthorizationException;
 *   use Illuminate\Auth\AuthenticationException;
 *   use Illuminate\Support\Facades\Log;
 *   use Illuminate\Validation\ValidationException;
 *   use Symfony\Component\HttpKernel\Exception\HttpException;
 *   use Symfony\Component\HttpKernel\Exception\NotFoundHttpException;
 */

$exceptions->report(function (\Throwable $e) {
    $request = request();

    // Skip exceptions that don't need error logging
    if ($e instanceof AuthenticationException
        || $e instanceof AuthorizationException
        || $e instanceof NotFoundHttpException
        || ($e instanceof HttpException && $e->getStatusCode() < 500)
    ) {
        return;
    }

    // Log validation errors (422) with reduced context
    if ($e instanceof ValidationException) {
        $route = $request->route();
        $action = $route ? $route->getActionName() : 'unknown';

        $logContext = [
            'exception_class'   => 'ValidationException',
            'action'            => $action,
            'method'            => $request->method(),
            'url'               => $request->fullUrl(),
            'user_id'           => $request->user()?->id,
            'ip'                => $request->ip(),
            'user_agent'        => $request->userAgent(),
            'referer'           => $request->header('referer'),
            'validation_errors' => $e->errors(),
            'input'             => $request->except(['password', 'password_confirmation', 'token', 'secret']),
        ];

        // Log file metadata when the request includes uploads
        if ($request->allFiles()) {
            $logContext['files'] = collect($request->allFiles())
                ->flatten()
                ->map(fn ($file) => [
                    'name'      => $file->getClientOriginalName(),
                    'size'      => $file->getSize(),
                    'mime_type' => $file->getClientMimeType(),
                ])
                ->all();
        }

        Log::channel('errors')->warning($e->getMessage(), $logContext);

        return false;
    }

    // Log server errors (500+) with full context
    $route = $request->route();
    $action = $route ? $route->getActionName() : 'unknown';

    $input = $request->except(['password', 'password_confirmation', 'token', 'secret']);

    Log::channel('errors')->error($e->getMessage(), [
        'exception_class' => get_class($e),
        'action'          => $action,
        'method'          => $request->method(),
        'url'             => $request->fullUrl(),
        'route_name'      => $route?->getName(),
        'user_id'         => $request->user()?->id,
        'ip'              => $request->ip(),
        'user_agent'      => $request->userAgent(),
        'referer'         => $request->header('referer'),
        'input'           => $input,
        'file'            => $e->getFile() . ':' . $e->getLine(),
        'trace_short'     => collect(array_slice($e->getTrace(), 0, 5))
            ->map(fn ($frame) => ($frame['class'] ?? '') . ($frame['type'] ?? '') . ($frame['function'] ?? '') . ' (' . basename($frame['file'] ?? '') . ':' . ($frame['line'] ?? '?') . ')')
            ->all(),
    ]);

    return false;
});
