<?php
declare(strict_types=1);

// Logs the user out and returns them to the login page.
require_once __DIR__ . '/../src/Core/bootstrap.php';

logout();

header('Location: ' . BASE_URL . '/index.php');
exit;
