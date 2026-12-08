# Builds "NEA Section 3 - Development.docx" from the styles of "NEA Current.docx".
# Yellow highlighted text = prompts for Harrison to replace with his own writing.
import copy, os
from docx import Document
from docx.enum.text import WD_COLOR_INDEX, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Cm, Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES = os.path.join(ROOT, "docs", "images")
TRIMMED = os.path.join(ROOT, "docs", "images", "_trimmed")
SOURCE = os.path.join(ROOT, "NEA Current.docx")
import sys
OUTPUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "NEA Section 3 - Development.docx")
os.makedirs(TRIMMED, exist_ok=True)

doc = Document(SOURCE)
body = doc.element.body
for element in list(body):
    if element.tag != qn("w:sectPr"):
        body.remove(element)

figure_number = 0


# ---------- helpers ----------

def heading(text, level):
    return doc.add_heading(text, level=level)


def para(text="", bold=False, italic=False, size=None):
    p = doc.add_paragraph()
    if text:
        run = p.add_run(text)
        run.bold, run.italic = bold, italic
        if size:
            run.font.size = Pt(size)
    return p


def prompt(text):
    """A yellow writing prompt for Harrison to replace."""
    p = doc.add_paragraph()
    run = p.add_run("✎ " + text)
    run.italic = True
    run.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return p


def bullets(items):
    for item in items:
        p = doc.add_paragraph(style="List Paragraph")
        p.add_run("•  " + item)
        p.paragraph_format.space_after = Pt(2)


def trim(name):
    """Removes empty background below the content of app screenshots."""
    path = os.path.join(IMAGES, name + ".png")
    image = Image.open(path).convert("RGB")
    if name.startswith(("app_", "it2_test")):
        background = image.getpixel((image.width - 3, image.height - 3))
        y = image.height - 1
        while y > 0 and all(image.getpixel((x, y)) == background for x in range(0, image.width, 6)):
            y -= 1
        image = image.crop((0, 0, image.width, min(image.height, y + 40)))
        x_left = 0
        while x_left < image.width // 2 and all(image.getpixel((x_left, yy)) == background for yy in range(0, image.height, 6)):
            x_left += 1
        x_right = image.width - 1
        while x_right > image.width // 2 and all(image.getpixel((x_right, yy)) == background for yy in range(0, image.height, 6)):
            x_right -= 1
        if x_left > 40:
            image = image.crop((max(0, x_left - 40), 0, min(image.width, x_right + 40), image.height))
    out = os.path.join(TRIMMED, name + ".png")
    image.save(out)
    return out, image.size


def figure(name, caption, width_cm=15.5):
    global figure_number
    figure_number += 1
    path, (w, h) = trim(name)
    if name.startswith("app_") and w < h * 1.1:
        width_cm = min(width_cm, 8.5)
    # Keep very tall images to a sensible height.
    max_height_cm = 19.0
    if width_cm * h / w > max_height_cm:
        width_cm = max_height_cm * w / h
    doc.add_picture(path, width=Cm(width_cm))
    doc.paragraphs[-1].paragraph_format.keep_with_next = True
    p = doc.add_paragraph()
    run = p.add_run(f"Figure 3.{figure_number}: {caption}")
    run.font.size = Pt(8)
    return f"Figure 3.{figure_number}"


queued_figures = []


def reserve(name, caption):
    """Gives a figure its number now; it is drawn later by draw_reserved()."""
    global figure_number
    figure_number += 1
    queued_figures.append((figure_number, name, caption))
    return f"Figure 3.{figure_number}"


def is_portrait(name):
    _, (w, h) = trim(name)
    return w < h * 1.1


def draw_reserved():
    """Draws queued figures; tall narrow screenshots are paired side by side."""
    global figure_number
    saved = figure_number
    i = 0
    while i < len(queued_figures):
        number, name, caption = queued_figures[i]
        if i + 1 < len(queued_figures) and is_portrait(name) and is_portrait(queued_figures[i + 1][1]):
            figure_number = number - 1
            figures_side_by_side([(name, caption), queued_figures[i + 1][1:]], width_cm=7.4)
            i += 2
            continue
        figure_number = number - 1
        figure(name, caption)
        i += 1
    queued_figures.clear()
    figure_number = saved


def figures_side_by_side(items, width_cm=6.0):
    """items = [(name, caption)] shown in one borderless row."""
    global figure_number
    table = doc.add_table(rows=2, cols=len(items))
    labels = []
    for i, (name, caption) in enumerate(items):
        figure_number += 1
        path, _ = trim(name)
        table.cell(0, i).paragraphs[0].add_run().add_picture(path, width=Cm(width_cm))
        run = table.cell(1, i).paragraphs[0].add_run(f"Figure 3.{figure_number}: {caption}")
        run.font.size = Pt(8)
        labels.append(f"Figure 3.{figure_number}")
    doc.add_paragraph()
    return labels


def shade(cell, colour):
    tc_pr = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:val"), "clear")
    shading.set(qn("w:color"), "auto")
    shading.set(qn("w:fill"), colour)
    tc_pr.append(shading)


def table(headers, rows, widths=None, result_column=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    for i, text in enumerate(headers):
        cell = t.rows[0].cells[i]
        run = cell.paragraphs[0].add_run(text)
        run.bold = True
        run.font.size = Pt(11)
    for row in rows:
        cells = t.add_row().cells
        for i, text in enumerate(row):
            is_prompt = isinstance(text, str) and text.startswith("✎")
            run = cells[i].paragraphs[0].add_run(text)
            run.font.size = Pt(10 if len(headers) > 5 else 11)
            if is_prompt:
                run.italic = True
                run.font.highlight_color = WD_COLOR_INDEX.YELLOW
            if result_column is not None and i == result_column:
                run.bold = True
                shade(cells[i], "E8F7EE" if text == "Pass" else "FDECEC")
    header_pr = t.rows[0]._tr.get_or_add_trPr()
    repeat = OxmlElement("w:tblHeader")
    repeat.set(qn("w:val"), "true")
    header_pr.append(repeat)
    for row in t.rows:
        no_split = OxmlElement("w:cantSplit")
        no_split.set(qn("w:val"), "true")
        row._tr.get_or_add_trPr().append(no_split)
    for row in t.rows[:-1]:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.keep_with_next = True
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph()
    return t


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


TEST_HEADERS = ["ID", "What is being tested", "Test data / action", "Expected result", "Actual result", "Result", "Evidence"]
TEST_WIDTHS = [0.9, 2.8, 3.1, 2.9, 2.9, 1.5, 1.6]


# ---------- notes page (delete before submitting) ----------

heading("Notes – delete this page before submitting", 1)
para("How to use this document:")
bullets([
    "Yellow text marked ✎ is a prompt. Replace it with your own explanation in your own words, then delete the prompt.",
    "Everything else (test tables, results, figures, captions, file names) is factual and matches the code and the tests that were run.",
    "Each iteration follows the cycle in the mark scheme: describe what you are about to do → code → explain and justify → test → fix and re-test → review.",
    "Iterations 1 and 2 are your own code. The Iteration 3 code was written with AI assistance (Claude). Tell your teacher and reference this where your centre asks for it.",
    "Check every figure number before submitting: figure numbers are in order but will change if you add or remove figures.",
])
para("Test logins (from database/test_data.sql): manager@handled-nea.com / Manager123!   customer@handled-nea.com / Customer123!")
page_break()


# ---------- 3.0 ----------

heading("3.0 Iterative Development", 1)
para("Development has followed an iterative approach, with the application being developed in smaller components rather than as one complete system. Each iteration involved implementing functionality, testing it, reviewing the outcome and identifying improvements for subsequent development. This allowed errors to be identified early and ensured that development remained aligned with the design.")
table(
    ["Iteration", "Focus", "Design link (2.1 / 2.2)", "Success criteria"],
    [
        ["1", "Database setup and connection", "Data needed by every process in Figure 2.1; A4 Data Access", "SC30"],
        ["2", "Authentication (register, login, logout)", "A1 Authentication; B1 Register / Login", "SC1, SC2"],
        ["3", "Shared core and role-based access", "A1 Authentication, A4 Data Access, A5 Shared Interface", "SC1, SC2, SC31"],
    ],
    widths=[2.0, 4.5, 6.0, 3.0],
)


# ---------- 3.1 Iteration 1 ----------

heading("3.1 Iteration 1: Database Setup and Connection", 2)
para("The first iteration involved creating the database structure and establishing a connection between PHP and MySQL. This was necessary to provide persistent storage for the application’s data and allow subsequent components to interact with it.")

heading("Objective", 3)
prompt("Write 2–3 sentences: what this iteration sets out to do and why it has to come first. Link it to Figure 2.1 (every business process stores data) and to SC30 (records must persist and keep their relationships).")
table(["Item", "Detail"], [
    ["Files created", "config/app.php, config/database.php, database/schema.sql, database/test_data.sql"],
    ["Design link", "A4 Data Access (Figure 2.5); config/ and database/ folders (Figure 2.3)"],
    ["Success criteria", "SC30"],
], widths=[4.0, 11.5])

heading("Implementation", 3)
prompt("Describe the connection: why PDO was chosen instead of mysqli, and what each of the three PDO options does (ERRMODE_EXCEPTION, FETCH_ASSOC, EMULATE_PREPARES = false). Explain why the catch block shows a general message instead of the real error.")
f_conn = figure("it1_database_connection", "config/database.php – PDO connection to the handled_nea database")
prompt("Explain how the tables follow the abstraction in section 1.1: customers and properties are separate so one customer can have many properties (SC4), and customers.user_id can be NULL so the manager can add customers without online accounts (SC6).")
f_old_jobs = figure("it1_original_jobs_table", "Original jobs table in schema.sql (first version)")

heading("Testing", 3)
f_err = figure("db_original_schema_error", "Importing the first version of schema.sql")
table(TEST_HEADERS, [
    ["1.1", "Schema imports without errors", "Run database/schema.sql (first version)", "All tables created", "ERROR 1005 at line 153: foreign key on jobs is incorrectly formed", "Fail", f_err],
], widths=TEST_WIDTHS, result_column=5)

heading("Fixing the schema", 3)
para("Cause: the jobs table has a foreign key to bookings(booking_id), but a bookings table is never created, so MySQL cannot create jobs or any table after it.")
prompt("Explain in your own words why the error happened and the two ways it could be fixed: (1) add a separate bookings table, or (2) store the booking details on the job itself. Say which you chose and why (see the decisions table below).")
para("Changes made to schema.sql:")
bullets([
    "bookings and jobs merged into one jobs table: quotation_id (UNIQUE, so a quotation is only booked once), scheduled_date, estimated_duration, status (scheduled / completed / cancelled).",
    "booking_settings.daily_capacity removed – daily capacity is now worked out from working_hours, so the same value is not stored twice.",
    "Tables added that the design needs: reschedule_requests (SC18), invoices (SC20–SC22, job_id UNIQUE prevents duplicate invoices, IT9) and expenses (SC23–SC25, category limited to the five categories).",
    "service_questions gained min_value, max_value and display_order so quantity and area answers can be range-checked (section 2.5).",
    "The file now creates the database itself (DROP / CREATE / USE), so it can be re-run to reset the database during testing.",
    "database/test_data.sql filled in: a manager and a customer account, a customer with no online account, three properties, two services with six questions, Monday–Friday 08:00–16:00 working hours and a 15 minute buffer.",
])
f_new_jobs = figure("it1_fixed_jobs_table", "Corrected jobs table")
f_inv = figure("it1_invoices_table", "New invoices table – job_id and invoice_number are both UNIQUE")
f_tables = reserve("db_new_schema_tables_users", "Importing the corrected schema and test data, then listing the tables and users")
f_pma = reserve("db_structure_tables", "phpMyAdmin view of the handled_nea database (taken after the registration tests)")

table(TEST_HEADERS, [
    ["1.2", "Corrected schema imports", "Run schema.sql then test_data.sql", "14 tables created with no errors", "14 tables created with no errors", "Pass", f_tables],
    ["1.3", "Test data loads with links intact", "Open the database in phpMyAdmin", "Rows in users, customers, properties, services, questions, working hours", "All rows present (Figure shows row counts)", "Pass", f_pma],
    ["1.4", "Passwords are not stored as plain text", "SELECT email, password_hash FROM users", "Only bcrypt hashes stored", "Hashes beginning $2y$10$ stored", "Pass", f_tables],
], widths=TEST_WIDTHS, result_column=5)
draw_reserved()

heading("Validation", 3)
prompt("Signpost the validation built into the database itself. One or two sentences on why checks at the database level are a useful back-up to the checks in PHP.")
table(["Data", "Validation", "How"], [
    ["User email", "Presence, uniqueness", "NOT NULL UNIQUE"],
    ["User role", "Lookup", "ENUM('manager', 'customer')"],
    ["Job / quotation / invoice status", "Lookup", "ENUM of allowed statuses"],
    ["Expense category", "Lookup", "ENUM('fuel', 'chemicals', 'materials', 'equipment', 'other')"],
    ["Linked records", "Existence", "FOREIGN KEY constraints, e.g. a property must belong to a customer"],
    ["Invoice per job", "Uniqueness", "invoices.job_id UNIQUE"],
], widths=[4.5, 3.5, 7.5])

heading("Decisions made", 3)
table(["Decision", "Alternative considered", "Justification"], [
    ["One jobs table instead of separate bookings and jobs", "Add the missing bookings table", "✎ Why one table is simpler here (fewer joins, a booking and a job are the same thing for a one-person business)"],
    ["Capacity calculated from working_hours", "Keep daily_capacity in booking_settings", "✎ Why storing the same value twice could cause the two to disagree"],
    ["Customers.user_id allowed to be NULL", "Every customer must register", "✎ Link to the stakeholder interview and SC6"],
    ["ENUM columns for statuses and categories", "Free text columns", "✎ Why fixed values are safer for reports (SC25, SC29)"],
], widths=[4.5, 4.0, 7.0])

heading("Review", 3)
prompt("Review the iteration: what worked (the connection), what went wrong (the schema error) and what you learnt. Note that the fix was completed once the full schema was needed in Iteration 3 – be honest about the order things happened.")
para("Carried forward:")
bullets(["The authentication pages can now be built on the users and customers tables (Iteration 2)."])
page_break()


# ---------- 3.2 Iteration 2 ----------

heading("3.2 Iteration 2: Authentication", 2)
heading("Objective", 3)
prompt("Write 2–3 sentences: what this iteration builds (register, login, logout and a protected page for each role) and why authentication comes before any business features. Link to SC1 and SC2 and to the security point in the analysis (customer and financial details must be private).")
table(["Item", "Detail"], [
    ["Files created", "public/index.php, public/assets/js/shared/auth.js, public/assets/css/shared/*.css, src/Authentication/register.php, login.php, logout.php, sessions.php, public/manager/index.php, public/customer/index.php"],
    ["Design link", "A1 Authentication (Figure 2.5); B1 Register / Login (Figure 2.6)"],
    ["Success criteria", "SC1, SC2"],
], widths=[4.0, 11.5])

heading("Implementation", 3)
prompt("Explain the shared login page: both forms post to index.php and a hidden 'action' field says which form was sent. auth.js only swaps which panel is visible, so no page reload is needed to switch.")
f_reg = figure("it2_register_validation", "registerUser() in src/Authentication/register.php")
prompt("Explain registerUser(): the presence, format and match checks, the duplicate email check, password_hash(), and why the two INSERTs are inside a transaction (an account can never exist without its customer record).")
f_login = figure("it2_login", "loginUser() in src/Authentication/login.php")
prompt("Explain loginUser(): password_verify(), why the same message is used for a wrong email and a wrong password, and why session_regenerate_id(true) is called after logging in.")
f_sess = figure("it2_sessions", "src/Authentication/sessions.php – protects the manager portal")

heading("Testing", 3)
f_t1 = reserve("it2_test_manager_login", "Manager logged in and sent to the manager dashboard")
f_t2 = reserve("it2_test_wrong_password", "Wrong password rejected")
f_t3 = reserve("it2_test_short_password_accepted", "A 3 character password ('abc') was accepted")
f_t4 = reserve("it2_test_manager_logout_broken", "Clicking Logout in the manager portal")
table(TEST_HEADERS, [
    ["2.1", "Login with valid details (PT1)", "manager@handled-nea.com / Manager123!", "Manager dashboard opens", "Manager dashboard opened", "Pass", f_t1],
    ["2.2", "Login with wrong password", "manager@handled-nea.com / wrongpassword", "'Incorrect email or password.'", "Message shown, not logged in", "Pass", f_t2],
    ["2.3", "Password length check (section 2.5)", "Register with password 'abc'", "Registration rejected", "Account created", "Fail", f_t3],
    ["2.4", "Logout from manager portal", "Click Logout", "Return to the login page", "404 Not Found for /src/Authentication/logout.php", "Fail", f_t4],
], widths=TEST_WIDTHS, result_column=5)
draw_reserved()

heading("Review", 3)
prompt("Review the iteration in your own words: login and registration work, but two tests failed. Explain each failure and why it matters (2.3: weak passwords; 2.4: users can't log out of the manager portal). Then explain the code-quality problems below and why they led to Iteration 3 being a restructure rather than small fixes.")
para("Problems found when reviewing the code:")
bullets([
    "No minimum password length, although section 2.5 requires a length check (test 2.3).",
    "The manager logout link uses ../../../../ and points outside the site (test 2.4). Logout also lives in src/, which should only hold functions and not be opened by the browser.",
    "sessions.php only works for the manager role, so customer/index.php copies the same checks instead of reusing them.",
    "Function names (registerUser, loginUser) do not match the design (register_user, verify_login, validate_registration in Figure 2.5).",
    "Every function prepares its own SQL statement instead of using a shared run_query() as in A4 Data Access.",
    "$_POST['action'] is read without checking it exists, which gives a PHP warning if the field is missing.",
    "Registration stops at the first error, so a user with two mistakes has to submit the form twice.",
])
page_break()


# ---------- 3.3 Iteration 3 ----------

heading("3.3 Iteration 3: Shared Core and Role-Based Access", 2)
heading("Objective", 3)
prompt("Write 2–3 sentences: this iteration fixes the problems from the Iteration 2 review and builds the shared core from Figure 2.5 (A1, A4, A5) so later iterations can reuse it. Explain why it is worth doing this now, before more pages depend on the old code.")
table(["Item", "Detail"], [
    ["Files created", "src/Core/bootstrap.php, data_access.php, authentication.php, interface.php; src/Customers/account.php; public/logout.php"],
    ["Files changed", "config/app.php, public/index.php, public/manager/index.php, public/customer/index.php, style.css"],
    ["Files removed", "src/Authentication/ (replaced by src/Core/authentication.php)"],
    ["Design link", "A1 Authentication, A4 Data Access, A5 Shared Interface (Figure 2.5); B1 Register / Login (Figure 2.6)"],
    ["Success criteria", "SC1, SC2, SC31"],
    ["Code", "Written with AI assistance – declared to teacher"],
], widths=[4.0, 11.5])

heading("Implementation", 3)
para("Constants")
f_const = figure("it3_config_constants", "config/app.php – limits and navigation links kept in one place")
prompt("Explain why the limits (MIN_PASSWORD_LENGTH etc.) are constants instead of numbers typed into the code, and how NAVIGATION_LINKS means a new page only has to be added in one place. Explain BASE_URL: it is worked out from the server's document root so the site runs both through XAMPP and through php -S.")
para("A4 Data Access")
f_data = figure("it3_data_access", "run_query() and escape_output() in src/Core/data_access.php")
prompt("Explain how run_query() prevents SQL injection (values are bound separately from the SQL) and how escape_output() prevents user input being run as HTML. Point out that every later module calls these two functions instead of repeating the code – this is modularity.")
para("A1 Authentication")
f_val = figure("it3_validate_registration", "validate_registration() – collects every error instead of stopping at the first")
prompt("Explain validate_registration(): name each validation type it uses (presence, length, format) and why errors are collected in an array. Compare with registerUser() from Iteration 2, which returned after the first error.")
f_regu = figure("it3_register_user", "register_user() – uses run_query() inside a transaction")
f_role = figure("it3_require_role", "start_session(), redirect_by_role() and require_role()")
prompt("Explain require_role(): one function now protects every page for either role, replacing sessions.php and the copied code in customer/index.php. Explain what happens for (a) a logged-out user and (b) a user with the wrong role.")
para("B1 Register / Login")
f_proc = figure("it3_process_login", "process_login() in src/Customers/account.php")
para("A5 Shared Interface")
f_nav = figure("it3_render_navigation", "render_navigation() – builds the menu from NAVIGATION_LINKS")
f_page = figure("it3_manager_page", "public/manager/index.php – a protected page is now only a few lines")
prompt("Use Figure " + f_page.split()[-1] + " to show the benefit of the shared core: compare it with the Iteration 2 manager page. Mention the naming convention used for form controls (txtLoginEmail, btnSignIn) and that functions now use the names from Figure 2.5.")

heading("Validation", 3)
table(["Field", "Validation type", "Rule", "Where"], [
    ["Full name", "Presence, length", "Required, at most 100 characters", "validate_registration()"],
    ["Email", "Presence, length, format", "Required, at most 255 characters, valid email format", "validate_registration()"],
    ["Email", "Uniqueness", "Not already registered", "register_user()"],
    ["Password", "Presence, length", "Required, at least 8 characters", "validate_registration()"],
    ["Confirm password", "Match", "Must equal the password", "validate_registration()"],
    ["Form action", "Lookup", "Only 'login' or 'register' are processed", "public/index.php"],
    ["Any displayed text", "Output escaping", "Converted with htmlspecialchars()", "escape_output()"],
], widths=[3.0, 3.3, 5.7, 3.5])
prompt("Signpost: the browser also checks the fields (required, minlength), but the server checks again because browser checks can be switched off. The tests below were run with browser checks turned off so the server-side checks are what is being tested.")

heading("Testing", 3)
f_a = reserve("app_login_page", "Login page")
f_b = reserve("app_login_wrong_password", "Wrong password")
f_c = reserve("app_register_empty_fields", "Registration with every field empty")
f_d = reserve("app_register_validation_errors", "Short password and passwords that do not match – both errors shown together")
f_e = reserve("app_register_invalid_email_html_name", "Invalid email; the HTML typed into the name is shown as text, not run")
f_f = reserve("app_register_duplicate_email", "Email that is already registered")
f_g = reserve("app_register_success", "Successful registration")
f_h = reserve("app_manager_dashboard", "Manager dashboard with shared navigation bar")
f_i = reserve("app_customer_home", "Customer home page")
f_j = reserve("app_customer_blocked_from_manager", "Customer opening /manager/ is sent back to the customer portal")
f_k = reserve("app_manager_blocked_from_customer", "Manager opening /customer/ is sent back to the manager dashboard")
f_l = reserve("app_logged_out_redirect", "After logging out, opening /manager/ shows the login page")
f_m = f"Figure 3.{figure_number + 1}"
f_n = f"Figure 3.{figure_number + 2}"

table(TEST_HEADERS, [
    ["3.1", "Valid manager login (PT1)", "manager@handled-nea.com / Manager123!", "Manager dashboard", "Manager dashboard opened", "Pass", f_h],
    ["3.2", "Valid customer login (PT1)", "customer@handled-nea.com / Customer123!", "Customer home with their name", "'Welcome, Harrison Test.'", "Pass", f_i],
    ["3.3", "Wrong password", "manager@… / wrongpassword", "Error, not logged in", "'Incorrect email or password.'", "Pass", f_b],
    ["3.4", "Presence check", "All register fields empty", "'Please complete all required fields.'", "Message shown", "Pass", f_c],
    ["3.5", "Length and match checks (re-test of 2.3)", "Password 'abc', confirm 'abd'", "Both errors shown", "Both errors shown together", "Pass", f_d],
    ["3.6", "Format check and output escaping", "Email 'not-an-email', name '<b>Test</b> Customer'", "Email error; name shown as typed", "As expected", "Pass", f_e],
    ["3.7", "Duplicate email", "customer@handled-nea.com", "'An account with this email already exists.'", "Message shown", "Pass", f_f],
    ["3.8", "Valid registration (normal)", "Test Customer, test.customer@example.com, password123", "Account created, success message", "Success message, user and customer rows added", "Pass", f_g],
    ["3.9", "Customer blocked from manager pages (PT2)", "Logged in as customer, open /manager/", "Redirected to customer portal", "Redirected to /customer/", "Pass", f_j],
    ["3.10", "Manager sent to own portal", "Logged in as manager, open /customer/", "Redirected to manager portal", "Redirected to /manager/", "Pass", f_k],
    ["3.11", "Logout (re-test of 2.4)", "Click Log out, then open /manager/", "Login page both times", "Login page both times", "Pass", f_l],
    ["3.12", "Mobile layout (SC31)", "Viewport 360 px wide", "All controls visible and usable", "Menu wraps, forms fit the screen", "Pass", f_m + ", " + f_n.split()[-1]],
], widths=TEST_WIDTHS, result_column=5)
mobile_start = figure_number
draw_reserved()
figure_number = mobile_start
figures_side_by_side([
    ("app_mobile_login", "Login page at 360 px wide"),
    ("app_mobile_manager_dashboard", "Manager dashboard at 360 px wide – menu wraps under the logo"),
])

heading("Decisions made", 3)
table(["Decision", "Alternative considered", "Justification"], [
    ["Shared core in src/Core with one file per design module (A1, A4, A5)", "Keep separate files per action (login.php, register.php…)", "✎ Link to Figure 2.5 and to the review of Iteration 2"],
    ["One require_role($role) for every page", "A separate guard file per role", "✎ Removes duplicated code; one place to fix if access rules change"],
    ["Logout moved to public/logout.php", "Fix the relative path in src/", "✎ src/ should only contain functions that pages include"],
    ["render_page_start() / render_page_end() added", "Copy the HTML head and menu into every page", "✎ Not in the original design – explain why it was added and how it keeps pages consistent (section 2.4)"],
    ["Errors collected into an array", "Return after the first error (Iteration 2)", "✎ Better feedback for the user (section 2.4: input validation and feedback)"],
    ["Business logic folders by process (Customers, Quotations, Bookings…)", "Folders by user (Customer, Manager)", "✎ Matches the decomposition by business process in section 2.1"],
], widths=[5.0, 4.5, 6.0])

heading("Review", 3)
prompt("Review the iteration: every Iteration 2 failure now passes (2.3 → 3.5, 2.4 → 3.11). Explain how the shared core makes the next iterations quicker, and what you would still improve (for example, CSRF protection on forms is not included yet). Finish with what Iteration 4 will build.")
para("Carried forward:")
bullets([
    "Iteration 4 will build customer and property management (SC3–SC6) using run_query(), require_role() and render_page_start().",
    "New pages are added to NAVIGATION_LINKS in config/app.php as they are built.",
])

doc.save(OUTPUT)
print("saved", OUTPUT, "figures:", figure_number)
