<?php
declare(strict_types=1);

// A1 Authentication: registration, login and access control.

// Checks submitted registration details.
// Returns an array of error messages, which is empty if the details are valid.
function validate_registration(array $formData): array
{
    $errors = [];

    $fullName = trim($formData['full_name'] ?? '');
    $email = strtolower(trim($formData['email'] ?? ''));
    $password = $formData['password'] ?? '';
    $confirmPassword = $formData['confirm_password'] ?? '';

    // Presence checks.
    if ($fullName === '' || $email === '' || $password === '') {
        $errors[] = 'Please complete all required fields.';
        return $errors;
    }

    // Length checks.
    if (strlen($fullName) > MAX_NAME_LENGTH) {
        $errors[] = 'Your name must be ' . MAX_NAME_LENGTH . ' characters or fewer.';
    }

    if (strlen($password) < MIN_PASSWORD_LENGTH) {
        $errors[] = 'Your password must be at least ' . MIN_PASSWORD_LENGTH . ' characters.';
    }

    // Format check.
    if (strlen($email) > MAX_EMAIL_LENGTH || !filter_var($email, FILTER_VALIDATE_EMAIL)) {
        $errors[] = 'Please enter a valid email address.';
    }

    if ($password !== $confirmPassword) {
        $errors[] = 'Your passwords do not match.';
    }

    return $errors;
}

// Creates a customer account and its linked customer record.
// Both inserts are in one transaction so a half-created account cannot exist.
// Returns true on success, or false if the email is already registered.
function register_user(PDO $pdo, string $fullName, string $email, string $password): bool
{
    $existingUser = run_query($pdo, 'SELECT user_id FROM users WHERE email = ?', [$email])->fetch();

    if ($existingUser) {
        return false;
    }

    $passwordHash = password_hash($password, PASSWORD_DEFAULT);

    try {
        $pdo->beginTransaction();

        run_query(
            $pdo,
            'INSERT INTO users (email, password_hash, role) VALUES (?, ?, ?)',
            [$email, $passwordHash, 'customer']
        );
        $userId = (int) $pdo->lastInsertId();

        run_query(
            $pdo,
            'INSERT INTO customers (user_id, full_name, email) VALUES (?, ?, ?)',
            [$userId, $fullName, $email]
        );

        $pdo->commit();
        return true;

    } catch (PDOException $exception) {
        // Undo both inserts if either one failed.
        $pdo->rollBack();
        throw $exception;
    }
}

// Checks an email and password against the stored hash.
// Returns the user's id and role if correct, otherwise null.
function verify_login(PDO $pdo, string $email, string $password): ?array
{
    $user = run_query(
        $pdo,
        'SELECT user_id, password_hash, role FROM users WHERE email = ?',
        [$email]
    )->fetch();

    if (!$user || !password_verify($password, $user['password_hash'])) {
        return null;
    }

    return ['user_id' => $user['user_id'], 'role' => $user['role']];
}

// Stores the logged-in user in the session.
// A new session id is issued to prevent session fixation.
function start_session(array $user): void
{
    session_regenerate_id(true);

    $_SESSION['user_id'] = $user['user_id'];
    $_SESSION['role'] = $user['role'];
}

// Sends the user to the portal for their role and stops the script.
function redirect_by_role(string $role): never
{
    $portal = ($role === 'manager') ? 'manager' : 'customer';

    header('Location: ' . BASE_URL . '/' . $portal . '/');
    exit;
}

// Called at the top of every protected page.
// Sends logged-out users to the login page, and users with the wrong role to their own portal.
function require_role(string $requiredRole): void
{
    if (!isset($_SESSION['user_id'], $_SESSION['role'])) {
        header('Location: ' . BASE_URL . '/index.php');
        exit;
    }

    if ($_SESSION['role'] !== $requiredRole) {
        redirect_by_role($_SESSION['role']);
    }
}

// Ends the session and removes the session cookie.
function logout(): void
{
    $_SESSION = [];

    if (ini_get('session.use_cookies')) {
        $cookie = session_get_cookie_params();
        setcookie(session_name(), '', time() - 42000, $cookie['path'], $cookie['domain'], $cookie['secure'], $cookie['httponly']);
    }

    session_destroy();
}
