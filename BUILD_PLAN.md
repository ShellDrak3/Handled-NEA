# Handled – Build Plan

Source: `NEA Current.docx` (Analysis 1.1–1.7, Design 2.1–2.7).
Stack (from doc 1.6): PHP 8 + MySQL/MariaDB on XAMPP, plain HTML/CSS/JS, PDO.
Done so far: Iteration 1 (DB connection), Iteration 2 (login/register).

---

## Problems in the current code (fix first)

| # | Problem | Fix |
|---|---------|-----|
| 1 | `database/schema.sql` will not import: `jobs` references a `bookings` table that does not exist | Rewrite schema with every table (see below) |
| 2 | No `invoices`, `expenses`, `reschedule_requests` tables | Add them |
| 3 | `test_data.sql` is empty, so there is no manager account | Seed a manager, services, questions, working hours |
| 4 | Manager logout link `../../../../src/...` points outside the site | Move logout to `public/logout.php` |
| 5 | `src/` is reachable from the browser (logout lives there) | Only `public/` pages are linked; `src/` holds functions only |
| 6 | Register has no password length check (doc 2.5 requires one) | Min 8 characters |
| 7 | `public/index.php` reads `$_POST['action']` without checking it exists | Use `$_POST['action'] ?? ''` |
| 8 | Customer portal copies the session check instead of `require_role()` | One `require_role('customer'\|'manager')` in the shared core |
| 9 | `booking_settings.daily_capacity` duplicates `working_hours` | Work out capacity from `working_hours`; keep `buffer_minutes` only |

## Design decisions the doc leaves open

1. **Bookings vs jobs** – use one `jobs` table (status: `scheduled`, `completed`, `cancelled`). The doc uses the words interchangeably; two tables add joins for no gain.
2. **Start time** – a job stores `scheduled_date`. Its start time = that day's working start time. This is what the 24-hour cancellation rule compares against.
3. **Quote statuses** – `pending` (waiting for manager) → `approved` (manager OK'd price) → `accepted` (customer accepts, can now book) or `rejected`.
4. **Area questions** – price and minutes per m² (`answer × effect`).
5. **Quantity questions** – price and minutes per item (`answer × effect`), with min/max range.
6. **Reporting periods** – week, month, quarter and year (1.4 lists all four; 2.2 forgot year).

## Database tables

`users`, `customers`, `properties`, `services`, `service_questions`, `question_options`,
`quotations`, `quotation_answers`, `working_hours`, `settings` (buffer_minutes),
`jobs`, `reschedule_requests`, `invoices`, `expenses`.

## Folder layout (matches doc Figure 2.3)

```
public/              pages the browser opens
  index.php          login / register
  logout.php
  customer/          properties.php, quotes.php, book.php, jobs.php, invoices.php
  manager/           customers.php, services.php, settings.php, quotes.php,
                     schedule.php, job.php, invoices.php, expenses.php, finance.php
  assets/css|js|images
src/                 functions only (no HTML output)
  Core/              auth.php, availability.php, quote_engine.php, data_access.php, interface.php
  Customers/ Quotations/ Bookings/ Jobs/ Invoices/ Expenses/ Finance/   (one folder per business process)
config/  database/  tests/
```

Function names follow the doc's Figures 2.5–2.8 (`calculate_quote()`, `is_slot_available()`, etc.) so the code traces back to the design.

---

## Iterations

Each iteration = build → test with the doc's test data → screenshot evidence for section 3.

| Iter | What gets built | Success criteria | Doc tests |
|------|-----------------|------------------|-----------|
| 3 | Fix list above. Full schema + seed data. Shared core: `require_role`, `run_query`, `escape_output`, `render_navigation`, `show_errors`. Portal layouts with nav. | SC1, SC2, SC30 | PT1, PT2 |
| 4 | Customers & properties. Manager: create / edit / search customers, notes, properties for offline customers. Customer: My Properties. | SC3–SC6 | PT3 |
| 5 | Services & quotation engine. Manager configures services + questions. Customer picks service, answers questions, gets instant price + duration. Manager reviews / edits / accepts / rejects, or creates a quote manually. | SC7–SC12 | IT1, IT2, PT4 |
| 6 | Availability engine + booking. Working hours & buffer settings. Customer sees only dates that fit. Manager manual booking with conflict warning + override. | SC13–SC15 | IT3, IT4, PT5, PT6 |
| 7 | Jobs. Schedule view, job details, manager reschedule (excludes the job's own minutes), customer reschedule requests + approve/reject, 24-hour cancellation rule. | SC16–SC19 | IT5–IT7, PT7–PT9 |
| 8 | Invoices. Auto-generate on job complete, unique number, +7 day due date, unpaid, no duplicates. Mark paid. Customer My Invoices. | SC20–SC22 | IT8, IT9, PT10 |
| 9 | Expenses. Add / edit / delete, 5 categories, qty × unit price, receipt image upload. | SC23–SC25 | IT10, PT11 |
| 10 | Finance dashboard. Revenue (paid only), expenditure, profit, outstanding, category breakdown; week / month / quarter / year. | SC26–SC29 | IT11, PT12 |
| 11 | Responsive check at 360px, validation sweep, unit tests in `tests/` for quote, availability, cancellation, expense and finance maths. | SC31, (SC32 with stakeholder) | IT12, PT13, PT14 |
