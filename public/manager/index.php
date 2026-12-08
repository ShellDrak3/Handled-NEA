<?php
declare(strict_types=1);

// Manager dashboard. Only manager accounts can open this page.
require_once __DIR__ . '/../../src/Core/bootstrap.php';
require_role('manager');

render_page_start('Dashboard', 'manager', 'index.php');
?>
<section class="card">
    <p>Welcome back. Use the menu above to manage the business.</p>
</section>
<?php
render_page_end();
