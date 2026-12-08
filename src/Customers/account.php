<?php
declare(strict_types=1);

// B1 Register / Login: connects the login page forms to the authentication core.

// Validates and processes the registration form.
// Returns ['errors' => [...], 'success' => message].
function process_registration(PDO $pdo, array $formData): array
{
    $errors = validate_registration($formData);

    if (!empty($errors)) {
        return ['errors' => $errors, 'success' => ''];
    }

    $fullName = trim($formData['full_name']);
    $email = strtolower(trim($formData['email']));

    if (!register_user($pdo, $fullName, $email, $formData['password'])) {
        return ['errors' => ['An account with this email already exists.'], 'success' => ''];
    }

    return ['errors' => [], 'success' => 'Your account has been created. You can now sign in.'];
}

// Processes the login form.
// On success the user is redirected to their portal, so this only returns errors.
function process_login(PDO $pdo, array $formData): array
{
    $email = strtolower(trim($formData['email'] ?? ''));
    $password = $formData['password'] ?? '';

    if ($email === '' || $password === '') {
        return ['Please enter your email and password.'];
    }

    $user = verify_login($pdo, $email, $password);

    // The same message is used for both cases so attackers cannot tell which emails exist.
    if ($user === null) {
        return ['Incorrect email or password.'];
    }

    start_session($user);
    redirect_by_role($user['role']);
}
