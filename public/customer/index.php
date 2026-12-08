<?php
declare(strict_types=1);

// Customer home page. Only customer accounts can open this page.
require_once __DIR__ . '/../../src/Core/bootstrap.php';
require_role('customer');

// The customer's name is looked up from their own session id only.
$customer = run_query(
    $pdo,
    'SELECT full_name FROM customers WHERE user_id = ?',
    [$_SESSION['user_id']]
)->fetch();

render_page_start('Home', 'customer', 'index.php');
?>
<section class="card">
    <p>Welcome, <?= escape_output($customer['full_name'] ?? 'customer') ?>.</p>
</section>
<?php
render_page_end();
