<?php
declare(strict_types=1);

// Loaded at the top of every page.
// Starts the session, connects to the database and loads the shared core.

require_once __DIR__ . '/../../config/app.php';
require_once __DIR__ . '/../../config/database.php';
require_once __DIR__ . '/data_access.php';
require_once __DIR__ . '/authentication.php';
require_once __DIR__ . '/interface.php';

// Session cookies cannot be read by JavaScript.
if (session_status() === PHP_SESSION_NONE) {
    session_start([
        'cookie_httponly' => true,
        'use_strict_mode' => true,
    ]);
}
