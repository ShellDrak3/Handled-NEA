<?php
declare(strict_types=1);

// Shared login and registration page for managers and customers.
require_once __DIR__ . '/../src/Core/bootstrap.php';
require_once __DIR__ . '/../src/Customers/account.php';

// Users who are already logged in go straight to their portal.
if (isset($_SESSION['role'])) {
    redirect_by_role($_SESSION['role']);
}

$errors = [];          // Validation or login error messages to display.
$successMessage = '';  // Confirmation shown after registering.
$showRegister = false; // Keeps the register panel open after a failed registration.

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $action = $_POST['action'] ?? '';

    if ($action === 'register') {
        $result = process_registration($pdo, $_POST);
        $errors = $result['errors'];
        $successMessage = $result['success'];
        $showRegister = !empty($errors);

    } elseif ($action === 'login') {
        // Only returns if the login failed.
        $errors = process_login($pdo, $_POST);
    }
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sign in | Handled</title>
    <link rel="icon" href="assets/images/handled-favicon.svg">
    <link rel="stylesheet" href="assets/css/shared/colours.css">
    <link rel="stylesheet" href="assets/css/shared/style.css">
</head>
<body class="login-page">

    <main class="login-container">

        <div class="brand">
            <img class="brand-icon" src="assets/images/handled-favicon.svg" alt="">
            <h1>Handled</h1>
        </div>

        <?php show_errors($errors); ?>
        <?php show_success($successMessage); ?>

        <!-- Login form -->
        <section id="login-panel" <?= $showRegister ? 'hidden' : '' ?>>
            <h2>Welcome back</h2>
            <p class="subtitle">Sign in to your account</p>

            <form method="POST" action="">
                <input type="hidden" name="action" value="login">

                <label for="txtLoginEmail">Email address</label>
                <input type="email" id="txtLoginEmail" name="email" required>

                <label for="txtLoginPassword">Password</label>
                <input type="password" id="txtLoginPassword" name="password" required>

                <button type="submit" id="btnSignIn">Sign in</button>
            </form>

            <p class="register-link">
                Don't have an account?
                <a href="#" onclick="showRegister(); return false;">Register</a>
            </p>
        </section>

        <!-- Registration form -->
        <section id="register-panel" <?= $showRegister ? '' : 'hidden' ?>>
            <h2>Create an account</h2>
            <p class="subtitle">Get started with Handled</p>

            <form method="POST" action="">
                <input type="hidden" name="action" value="register">

                <label for="txtRegisterName">Full name</label>
                <input type="text" id="txtRegisterName" name="full_name"
                       maxlength="<?= MAX_NAME_LENGTH ?>"
                       value="<?= escape_output($_POST['full_name'] ?? '') ?>" required>

                <label for="txtRegisterEmail">Email address</label>
                <input type="email" id="txtRegisterEmail" name="email"
                       value="<?= $showRegister ? escape_output($_POST['email'] ?? '') : '' ?>" required>

                <label for="txtRegisterPassword">Password</label>
                <input type="password" id="txtRegisterPassword" name="password"
                       minlength="<?= MIN_PASSWORD_LENGTH ?>" required>
                <small class="hint">At least <?= MIN_PASSWORD_LENGTH ?> characters.</small>

                <label for="txtConfirmPassword">Confirm password</label>
                <input type="password" id="txtConfirmPassword" name="confirm_password" required>

                <button type="submit" id="btnCreateAccount">Create account</button>
            </form>

            <p class="register-link">
                Already have an account?
                <a href="#" onclick="showLogin(); return false;">Sign in</a>
            </p>
        </section>

    </main>

    <script src="assets/js/shared/auth.js"></script>
</body>
</html>
