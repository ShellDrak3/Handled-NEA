# Builds "NEA Section 3 - Development.docx" using the styles of "NEA Current.docx".
# Yellow text marked ✎ = prompts for Harrison to replace with his own writing.
import os, sys
from docx import Document
from docx.enum.text import WD_COLOR_INDEX
from docx.shared import Cm, Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES = os.path.join(ROOT, "docs", "images")
WORK = os.path.join(IMAGES, "_trimmed")
SOURCE = next(p for p in (os.path.join(ROOT, "NEA Current.docx"), os.path.join(ROOT, "NEA Section 3 - Development.docx")) if os.path.exists(p))
OUTPUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "NEA Section 3 - Development.docx")
os.makedirs(WORK, exist_ok=True)

# VS Code screenshots: 44px path bar + 6px gap, then 38.1px per line.
CODE_HEADER, CODE_GAP, CODE_ROW = 44, 6, 38.1

doc = Document(SOURCE)
doc.styles["Normal"].font.size = Pt(11)
body = doc.element.body
for element in list(body):
    if element.tag != qn("w:sectPr"):
        body.remove(element)

figure_number = 0


# ---------- helpers ----------

def heading(text, level):
    doc.add_heading(text, level=level)


def para(text):
    doc.add_paragraph(text)


def prompt(text):
    run = doc.add_paragraph().add_run("✎ " + text)
    run.italic = True
    run.font.highlight_color = WD_COLOR_INDEX.YELLOW


def trim_background(image, pad=30, sides=True):
    """Crops away plain background below (and either side of) the content."""
    bg = image.getpixel((image.width - 3, image.height - 3))
    def blank_row(y): return all(image.getpixel((x, y)) == bg for x in range(0, image.width, 6))
    def blank_col(x): return all(image.getpixel((x, y)) == bg for y in range(0, image.height, 6))
    bottom = image.height - 1
    while bottom > 0 and blank_row(bottom):
        bottom -= 1
    left, right = 0, image.width - 1
    if sides:
        while left < image.width // 2 and blank_col(left):
            left += 1
        while right > image.width // 2 and blank_col(right):
            right -= 1
    return image.crop((max(0, left - pad), 0, min(image.width, right + pad), min(image.height, bottom + pad)))


def code_image(name, first_line, show_from, show_to):
    """Cuts lines show_from..show_to out of a VS Code screenshot, keeping the path bar."""
    image = Image.open(os.path.join(IMAGES, name + ".png")).convert("RGB")
    lost = 8.5 if first_line == 1 else 0  # line 1 sits slightly under the path bar
    top = CODE_HEADER + CODE_GAP + (show_from - first_line) * CODE_ROW - lost
    bottom = CODE_HEADER + CODE_GAP + (show_to - first_line + 1) * CODE_ROW - lost
    header = image.crop((0, 0, image.width, CODE_HEADER))
    lines = image.crop((0, int(max(top, CODE_HEADER)), image.width, int(min(bottom, image.height))))
    joined = Image.new("RGB", (image.width, header.height + lines.height + CODE_GAP), image.getpixel((5, image.height - 2)))
    joined.paste(header, (0, 0))
    joined.paste(lines, (0, header.height + CODE_GAP))
    # Remove the empty editor space to the right of the longest line.
    bg = joined.getpixel((joined.width - 3, joined.height - 3))
    right = joined.width - 1
    while right > 400 and all(joined.getpixel((right, y)) == bg for y in range(CODE_HEADER + CODE_GAP, joined.height, 3)):
        right -= 1
    joined = joined.crop((0, 0, min(joined.width, right + 40), joined.height))
    out = os.path.join(WORK, f"{name}_{show_from}_{show_to}.png")
    joined.save(out)
    return out


def screenshot(name, sides=True):
    image = trim_background(Image.open(os.path.join(IMAGES, name + ".png")).convert("RGB"), sides=sides)
    out = os.path.join(WORK, name + ".png")
    image.save(out)
    return out


def caption(paragraph, text):
    global figure_number
    figure_number += 1
    run = paragraph.add_run(f"Figure 3.{figure_number}: {text}")
    run.font.size = Pt(8)
    return f"Figure 3.{figure_number}"


def figure(path, text, width_cm):
    doc.add_picture(path, width=Cm(width_cm))
    doc.paragraphs[-1].paragraph_format.keep_with_next = True
    return caption(doc.add_paragraph(), text)


def code(name, first_line, show_from, show_to, text, width_cm=12.5):
    return figure(code_image(name, first_line, show_from, show_to), text, width_cm)


def pair(left, right, width_cm=7.2, right_width_cm=None):
    """Two screenshots side by side: each item is (path, caption)."""
    t = doc.add_table(rows=2, cols=2)
    labels = []
    for i, (path, text) in enumerate((left, right)):
        width = right_width_cm if (i == 1 and right_width_cm) else width_cm
        t.cell(0, i).paragraphs[0].add_run().add_picture(path, width=Cm(width))
        labels.append(caption(t.cell(1, i).paragraphs[0], text))
    doc.add_paragraph()
    return labels


def table(headers, rows, widths, result_column=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    for i, text in enumerate(headers):
        run = t.rows[0].cells[i].paragraphs[0].add_run(text)
        run.bold = True
        run.font.size = Pt(10)
    for row in rows:
        cells = t.add_row().cells
        for i, text in enumerate(row):
            run = cells[i].paragraphs[0].add_run(text)
            run.font.size = Pt(10)
            if text.startswith("✎"):
                run.italic = True
                run.font.highlight_color = WD_COLOR_INDEX.YELLOW
            if i == result_column:
                run.bold = True
                shading = OxmlElement("w:shd")
                shading.set(qn("w:val"), "clear")
                shading.set(qn("w:fill"), "E8F7EE")
                cells[i]._tc.get_or_add_tcPr().append(shading)
    repeat = OxmlElement("w:tblHeader")
    repeat.set(qn("w:val"), "true")
    t.rows[0]._tr.get_or_add_trPr().append(repeat)
    for row in t.rows:
        no_split = OxmlElement("w:cantSplit")
        no_split.set(qn("w:val"), "true")
        row._tr.get_or_add_trPr().append(no_split)
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
    doc.add_paragraph()


TEST_HEADERS = ["ID", "Test", "Test data", "Expected result", "Actual result", "Result"]
TEST_WIDTHS = [1.0, 3.4, 3.6, 3.2, 3.2, 1.4]


def tests(rows):
    table(TEST_HEADERS, [r + ["Pass"] for r in rows], TEST_WIDTHS, result_column=5)


def decisions(rows):
    table(["Decision", "Alternative considered", "Justification"], rows, [5.0, 4.2, 6.6])


def summary(files, design, criteria):
    table(["Files", "Design link", "Success criteria"], [[files, design, criteria]], [6.5, 6.0, 3.3])


# ---------- note (delete before submitting) ----------

note = doc.add_paragraph()
run = note.add_run(
    "Delete this note before submitting. Yellow ✎ text is a prompt: replace it with your own explanation, in your own words. "
    "Everything else matches the code and the tests that were run. Some of the code was written with AI assistance (Claude) "
    "– tell your teacher and reference it as your centre requires. Test logins: manager@handled-nea.com / Manager123!  "
    "customer@handled-nea.com / Customer123!")
run.italic = True
run.font.size = Pt(9)


# ---------- 3.0 ----------

heading("3.0 Iterative Development", 1)
para("Development has followed an iterative approach, with the application being developed in smaller components rather than as one complete system. Each iteration involved implementing functionality, testing it, reviewing the outcome and identifying improvements for subsequent development. This allowed errors to be identified early and ensured that development remained aligned with the design.")
para("The first three iterations build the shared core shown in Figure 2.5, because every later module (customers, quotations, bookings, invoices and finance) depends on it.")


# ---------- 3.1 ----------

heading("3.1 Iteration 1: Database and Data Access", 2)
summary("config/app.php, config/database.php, database/schema.sql, database/test_data.sql, src/Core/data_access.php",
        "A4 Data Access (Figure 2.5); config/ and database/ (Figure 2.3)", "SC30")

heading("Objective", 3)
prompt("2–3 sentences: why the database and a safe way of running queries must come before anything else (every process in Figure 2.1 stores data), and what SC30 requires.")

heading("Implementation", 3)
para("The schema creates 14 linked tables. Customers and properties are stored separately so that one customer can have several properties (SC4), and customers.user_id may be empty so the manager can add customers who do not register online (SC6). Fixed lists such as statuses and expense categories use ENUM columns.")
code("it1_fixed_jobs_table", 156, 156, 174, "The jobs table in database/schema.sql")
prompt("Explain the jobs table: what each foreign key links to, why quotation_id is UNIQUE (a quotation can only be booked once) and why estimated_duration is copied onto the job.")
code("it1_database_connection", 1, 14, 27, "PDO connection in config/database.php")
prompt("Explain the connection options: exceptions for errors, associative arrays, real prepared statements and strict mode. Explain why users only see a general message if the connection fails.")
code("it3_data_access", 1, 6, 22, "run_query() and escape_output() in src/Core/data_access.php")
prompt("Explain how run_query() prevents SQL injection and how escape_output() stops user input being run as HTML. Point out that every later module calls these two subroutines instead of repeating the code (modularity).")

heading("Validation", 3)
para("The database rejects invalid data even if a check in PHP is missed: emails must be unique; roles, statuses and expense categories must be one of their ENUM values; linked records must exist (foreign keys); and invoices.job_id is unique so a job cannot be invoiced twice.")

heading("Testing", 3)
f = figure(screenshot("db_new_schema_tables_users"), "Importing schema.sql and test_data.sql, then listing the tables and users", 12.5)
tests([
    ["1.1", "Schema and test data import", "Run schema.sql then test_data.sql", "14 tables, no errors", f"14 tables created ({f})"],
    ["1.2", "Passwords stored as hashes", "SELECT password_hash FROM users", "No plain-text passwords", f"bcrypt hashes stored ({f})"],
    ["1.3", "One customer, several properties (SC4)", "Properties for customer 1", "2 linked properties", "2 properties returned"],
    ["1.4", "Uniqueness check", "Insert a second user with manager@handled-nea.com", "Rejected", "Error 1062: duplicate entry"],
    ["1.5", "Lookup check on category", "run_query() insert with category 'food', then 'fuel'", "'food' rejected, 'fuel' saved", "As expected"],
])

heading("Decisions made", 3)
decisions([
    ["Bookings stored on the jobs table", "Separate bookings and jobs tables", "✎ For a one-person business a booking and a job are the same thing; fewer joins"],
    ["Daily capacity worked out from working_hours", "Store a capacity figure", "✎ The same value is never stored twice, so they cannot disagree"],
    ["ENUM columns and strict mode", "Free text columns", "✎ Reports (SC25, SC29) rely on fixed categories and statuses"],
])

heading("Review", 3)
prompt("What this iteration achieved, how it meets SC30, and what it allows next (authentication can now use the users and customers tables).")


# ---------- 3.2 ----------

heading("3.2 Iteration 2: Authentication", 2)
summary("src/Core/authentication.php, src/Customers/account.php, public/index.php, public/logout.php",
        "A1 Authentication (Figure 2.5); B1 Register / Login (Figure 2.6)", "SC1, SC2")

heading("Objective", 3)
prompt("2–3 sentences: why users must register and log in, and why each role must only reach its own portal before any customer or financial data is added (SC1, SC2).")

heading("Implementation", 3)
para("The login and registration forms share one page; a hidden action field tells the server which form was sent. The subroutine names match Figure 2.5.")
code("it3_validate_registration", 6, 18, 41, "Presence, length and format checks in validate_registration()")
prompt("Explain validate_registration(): each check, why limits such as MIN_PASSWORD_LENGTH are constants in config/app.php, and why all errors are collected so the user sees every problem at once.")
code("it3_require_role", 100, 119, 131, "require_role() protects every page")
prompt("Explain how register_user() stores a password hash and uses a transaction, how verify_login() uses password_verify(), and how require_role() redirects a logged-out user and a user with the wrong role. One subroutine protects every page.")

heading("Validation", 3)
table(["Field", "Validation", "Rule"], [
    ["Full name", "Presence, length", "Required, at most 100 characters"],
    ["Email", "Presence, format, uniqueness", "Valid email format, not already registered"],
    ["Password", "Presence, length, match", "At least 8 characters, must match the confirmation"],
    ["Form action", "Lookup", "Only 'login' or 'register' are processed"],
], [3.0, 4.5, 8.3])

heading("Testing", 3)
first = figure_number + 1
tests([
    ["2.1", "Valid login (PT1)", "manager@handled-nea.com / Manager123!", "Manager dashboard", "Manager dashboard opened"],
    ["2.2", "Wrong password", "Correct email, wrong password", "Error, not logged in", "'Incorrect email or password.'"],
    ["2.3", "Presence check", "All fields empty", "Error shown", "'Please complete all required fields.'"],
    ["2.4", "Length and match checks", "Password 'abc', confirm 'abd'", "Both errors shown", f"Both shown (Figure 3.{first})"],
    ["2.5", "Format check, output escaping", "Email 'not-an-email', name '<b>Test</b>'", "Email error, name shown as text", f"As expected (Figure 3.{first + 1})"],
    ["2.6", "Duplicate email", "customer@handled-nea.com", "Error shown", "'An account with this email already exists.'"],
    ["2.7", "Valid registration", "New name, email, password123", "Account created", "Success message, user and customer rows added"],
    ["2.8", "Role restriction (PT2)", "Customer opens /manager/", "Sent to customer portal", f"Redirected (Figure 3.{first + 2})"],
    ["2.9", "Logout", "Log out, then open /manager/", "Login page", "Login page shown"],
])
pair((screenshot("app_register_validation_errors"), "Length and match errors shown together"),
     (screenshot("app_register_invalid_email_html_name"), "Invalid email; HTML in the name is shown as text"))
figure(screenshot("app_customer_blocked_from_manager", sides=False), "A customer opening /manager/ is returned to the customer portal", 12.5)

heading("Decisions made", 3)
decisions([
    ["One require_role() for every page", "A separate check on each page", "✎ No duplicated code; one place to change the access rules"],
    ["Same message for a wrong email or password", "Say which one was wrong", "✎ Does not reveal which emails have accounts"],
    ["All registration errors shown at once", "Stop at the first error", "✎ Section 2.4: clear validation feedback"],
])

heading("Review", 3)
prompt("How the tests show SC1 and SC2 are met, anything you would improve (e.g. CSRF tokens on forms) and what the next iteration needs (a shared layout for the portal pages).")


# ---------- 3.3 ----------

heading("3.3 Iteration 3: Shared Interface and Portals", 2)
summary("src/Core/interface.php, src/Core/bootstrap.php, public/manager/index.php, public/customer/index.php, style.css",
        "A5 Shared Interface (Figure 2.5); usability features (section 2.4)", "SC2, SC31")

heading("Objective", 3)
prompt("2–3 sentences: why every portal page should share one layout and menu (section 2.4: consistent layout, role-specific interfaces) and why it must work on a phone (SC31).")

heading("Implementation", 3)
code("it3_render_navigation", 38, 40, 57, "render_navigation() builds the menu for the user's role")
prompt("Explain render_navigation(): links come from NAVIGATION_LINKS in config/app.php, so a new page is added in one place, and the open page is highlighted. Explain render_page_start() and show_errors().")
code("it3_manager_page", 1, 1, 14, "public/manager/index.php – a complete protected page", width_cm=11)
prompt("Use this page to show the benefit of the shared core: bootstrap.php loads everything, require_role() protects it, render_page_start() draws the layout. Mention the naming conventions (snake_case subroutines, txt/btn prefixes for form controls).")

heading("Testing", 3)
first = figure_number + 1
tests([
    ["3.1", "Manager menu", "Log in as manager", "Manager links, current page highlighted", f"As expected (Figure 3.{first})"],
    ["3.2", "Customer page uses own record", "Log in as customer", "Customer's own name shown", "'Welcome, Harrison Test.'"],
    ["3.3", "Mobile layout (SC31)", "Viewport 360 px wide", "Menu and forms usable", f"Menu wraps, nothing cut off (Figure 3.{first + 1})"],
])
pair((screenshot("app_manager_dashboard", sides=False), "Manager dashboard"),
     (screenshot("app_mobile_manager_dashboard"), "The same page at 360 px wide"), width_cm=10.5, right_width_cm=4.0)

heading("Decisions made", 3)
decisions([
    ["Layout drawn by render_page_start() / render_page_end()", "Copy the HTML head and menu into every page", "✎ Every page looks the same and changes are made once"],
    ["Code folders by business process (Customers, Quotations…)", "Folders by user type", "✎ Matches the decomposition in section 2.1"],
])

heading("Review", 3)
prompt("How the shared core will speed up the remaining iterations, and what Iteration 4 builds next: customer and property management (SC3–SC6).")

doc.save(OUTPUT)
print("saved", OUTPUT, "figures:", figure_number)
