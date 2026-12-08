<?php
declare(strict_types=1);

// A4 Data Access: shared database and output helpers.

// Runs an SQL statement using a prepared statement.
// Parameters are bound separately, which prevents SQL injection.
// Returns the executed statement so callers can fetch results.
function run_query(PDO $pdo, string $sql, array $parameters = []): PDOStatement
{
    $statement = $pdo->prepare($sql);
    $statement->execute($parameters);

    return $statement;
}

// Converts special characters so stored text is displayed, not run as HTML.
// Used whenever user-entered data is output to a page.
function escape_output(?string $text): string
{
    return htmlspecialchars($text ?? '', ENT_QUOTES, 'UTF-8');
}
