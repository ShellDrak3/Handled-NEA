<?php
declare(strict_types=1);

// Application details and directory paths.
define('APP_NAME', 'Handled');
define('APP_VERSION', '0.3.0');

define('APP_ROOT', dirname(__DIR__));
define('PUBLIC_ROOT', APP_ROOT . '/public');

// Web address of the public folder, used for links and redirects.
// Worked out from the server's document root so the site runs from
// http://localhost/Handled-NEA/public and from `php -S` inside public/.
$documentRoot = realpath($_SERVER['DOCUMENT_ROOT'] ?? '') ?: '';
$publicPath = str_replace('\\', '/', substr(realpath(PUBLIC_ROOT), strlen($documentRoot)));
define('BASE_URL', rtrim($publicPath, '/'));

// Validation limits used by the registration form.
define('MIN_PASSWORD_LENGTH', 8);
define('MAX_NAME_LENGTH', 100);
define('MAX_EMAIL_LENGTH', 255);

// Navigation links for each portal: page file => label.
// New pages are added here as each iteration is completed.
define('NAVIGATION_LINKS', [
    'manager' => [
        'index.php' => 'Dashboard',
    ],
    'customer' => [
        'index.php' => 'Home',
    ],
]);
