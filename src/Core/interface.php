<?php
declare(strict_types=1);

// A5 Shared Interface: page layout, navigation and messages.

// Outputs the top of a portal page, including the navigation bar.
// $role selects the portal's links and $currentPage highlights the open page.
function render_page_start(string $pageTitle, string $role, string $currentPage): void
{
    ?>
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title><?= escape_output($pageTitle) ?> | <?= APP_NAME ?></title>
        <link rel="icon" href="<?= BASE_URL ?>/assets/images/handled-favicon.svg">
        <link rel="stylesheet" href="<?= BASE_URL ?>/assets/css/shared/colours.css">
        <link rel="stylesheet" href="<?= BASE_URL ?>/assets/css/shared/style.css">
    </head>
    <body class="portal">
    <?php render_navigation($role, $currentPage); ?>
    <main class="page">
        <h1><?= escape_output($pageTitle) ?></h1>
    <?php
}

// Outputs the closing tags of a portal page.
function render_page_end(): void
{
    ?>
    </main>
    </body>
    </html>
    <?php
}

// Outputs the navigation bar for the given role.
// Links come from NAVIGATION_LINKS in config/app.php, so pages are added in one place.
function render_navigation(string $role, string $currentPage): void
{
    $links = NAVIGATION_LINKS[$role] ?? [];
    ?>
    <header class="top-bar">
        <a class="brand" href="<?= BASE_URL ?>/<?= $role ?>/">
            <img class="brand-icon" src="<?= BASE_URL ?>/assets/images/handled-favicon.svg" alt="">
            <span><?= APP_NAME ?></span>
            <span class="brand-tag"><?= ucfirst($role) ?></span>
        </a>
        <nav>
            <?php foreach ($links as $file => $label): ?>
                <a href="<?= BASE_URL ?>/<?= $role ?>/<?= $file ?>"
                   class="<?= $file === $currentPage ? 'active' : '' ?>"><?= escape_output($label) ?></a>
            <?php endforeach; ?>
            <a href="<?= BASE_URL ?>/logout.php">Log out</a>
        </nav>
    </header>
    <?php
}

// Outputs a list of error messages, or nothing if there are none.
function show_errors(array $errors): void
{
    if (empty($errors)) {
        return;
    }
    ?>
    <div class="message error">
        <?php foreach ($errors as $error): ?>
            <p><?= escape_output($error) ?></p>
        <?php endforeach; ?>
    </div>
    <?php
}

// Outputs a single success message, or nothing if it is empty.
function show_success(string $message): void
{
    if ($message !== '') {
        echo '<div class="message success"><p>' . escape_output($message) . '</p></div>';
    }
}
