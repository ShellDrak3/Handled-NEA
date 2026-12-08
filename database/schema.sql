-- Handled database schema.
-- Running this file resets the database, so it should only be used in development.
DROP DATABASE IF EXISTS handled_nea;
CREATE DATABASE handled_nea CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE handled_nea;

-- Store registered accounts for managers and customers.
-- Passwords are stored as hashes, not plain text.
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('manager', 'customer') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Store customer contact information independently of properties.
-- user_id is nullable so customers can exist without an online account (SC6).
CREATE TABLE customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNIQUE NULL,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL,
    phone VARCHAR(30),
    notes TEXT,

    -- If an account is deleted, retain the customer record.
    FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE SET NULL
);

-- Store individual properties belonging to each customer (SC4).
-- Notes hold access information such as gates and pets.
CREATE TABLE properties (
    property_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    address VARCHAR(255) NOT NULL,
    notes TEXT,

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id)
        ON DELETE CASCADE
);

-- Store services that the business offers.
-- Each service has a starting price and a base duration in minutes.
CREATE TABLE services (
    service_id INT AUTO_INCREMENT PRIMARY KEY,
    service_name VARCHAR(100) NOT NULL,
    description TEXT,
    base_price DECIMAL(10,2) NOT NULL DEFAULT 0,
    base_duration INT NOT NULL DEFAULT 0,
    active BOOLEAN NOT NULL DEFAULT TRUE
);

-- Store questions configured for individual services.
-- For quantity and area questions, the effects are applied per unit.
-- min_value and max_value give the allowed range for numeric answers.
CREATE TABLE service_questions (
    question_id INT AUTO_INCREMENT PRIMARY KEY,
    service_id INT NOT NULL,
    question_text VARCHAR(255) NOT NULL,
    input_type ENUM(
        'multiple_choice',
        'price_choice',
        'time_choice',
        'quantity',
        'area'
    ) NOT NULL,
    price_effect DECIMAL(10,2) NOT NULL DEFAULT 0,
    duration_effect INT NOT NULL DEFAULT 0,
    min_value DECIMAL(10,2) NULL,
    max_value DECIMAL(10,2) NULL,
    display_order INT NOT NULL DEFAULT 0,

    FOREIGN KEY (service_id)
        REFERENCES services(service_id)
        ON DELETE CASCADE
);

-- Store selectable answers for choice questions.
-- Each option can have its own price and duration effect.
CREATE TABLE question_options (
    option_id INT AUTO_INCREMENT PRIMARY KEY,
    question_id INT NOT NULL,
    option_text VARCHAR(100) NOT NULL,
    price_effect DECIMAL(10,2) NOT NULL DEFAULT 0,
    duration_effect INT NOT NULL DEFAULT 0,

    FOREIGN KEY (question_id)
        REFERENCES service_questions(question_id)
        ON DELETE CASCADE
);

-- Store generated quotations and their calculated results.
-- pending = awaiting manager review, approved = price confirmed by the manager,
-- accepted = accepted by the customer and ready to book, rejected = declined.
CREATE TABLE quotations (
    quotation_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    property_id INT NOT NULL,
    service_id INT NOT NULL,
    total_price DECIMAL(10,2) NOT NULL,
    estimated_duration INT NOT NULL,
    status ENUM(
        'pending',
        'approved',
        'rejected',
        'accepted'
    ) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id),

    FOREIGN KEY (property_id)
        REFERENCES properties(property_id),

    FOREIGN KEY (service_id)
        REFERENCES services(service_id)
);

-- Store the answers used to generate each quotation.
CREATE TABLE quotation_answers (
    answer_id INT AUTO_INCREMENT PRIMARY KEY,
    quotation_id INT NOT NULL,
    question_id INT NOT NULL,
    answer_value VARCHAR(255) NOT NULL,

    FOREIGN KEY (quotation_id)
        REFERENCES quotations(quotation_id)
        ON DELETE CASCADE,

    FOREIGN KEY (question_id)
        REFERENCES service_questions(question_id)
);

-- Store the business's working schedule for each weekday.
-- day_of_week uses ISO numbering: 1 = Monday, 7 = Sunday.
CREATE TABLE working_hours (
    working_hours_id INT AUTO_INCREMENT PRIMARY KEY,
    day_of_week TINYINT NOT NULL UNIQUE,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    is_working BOOLEAN NOT NULL DEFAULT TRUE
);

-- Store settings used when calculating booking availability.
-- Daily capacity is worked out from working_hours, so only the buffer is stored.
CREATE TABLE booking_settings (
    setting_id INT AUTO_INCREMENT PRIMARY KEY,
    buffer_minutes INT NOT NULL DEFAULT 15
);

-- Store booked jobs. Each accepted quotation can be booked once.
-- estimated_duration is copied from the quotation so the manager can adjust it.
CREATE TABLE jobs (
    job_id INT AUTO_INCREMENT PRIMARY KEY,
    quotation_id INT NOT NULL UNIQUE,
    scheduled_date DATE NOT NULL,
    estimated_duration INT NOT NULL,
    actual_duration INT NULL,
    status ENUM(
        'scheduled',
        'completed',
        'cancelled'
    ) NOT NULL DEFAULT 'scheduled',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP NULL,

    FOREIGN KEY (quotation_id)
        REFERENCES quotations(quotation_id)
);

-- Store customer requests to move a job to a new date (SC18).
-- The job itself is only changed once the manager approves the request.
CREATE TABLE reschedule_requests (
    request_id INT AUTO_INCREMENT PRIMARY KEY,
    job_id INT NOT NULL,
    requested_date DATE NOT NULL,
    status ENUM(
        'pending',
        'approved',
        'rejected'
    ) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (job_id)
        REFERENCES jobs(job_id)
        ON DELETE CASCADE
);

-- Store invoices generated when jobs are completed.
-- job_id is unique so a job can never be invoiced twice (IT9).
CREATE TABLE invoices (
    invoice_id INT AUTO_INCREMENT PRIMARY KEY,
    invoice_number VARCHAR(20) NOT NULL UNIQUE,
    job_id INT NOT NULL UNIQUE,
    amount DECIMAL(10,2) NOT NULL,
    issued_date DATE NOT NULL,
    due_date DATE NOT NULL,
    status ENUM('unpaid', 'paid') NOT NULL DEFAULT 'unpaid',
    paid_date DATE NULL,

    FOREIGN KEY (job_id)
        REFERENCES jobs(job_id)
);

-- Store business expenses for financial reporting.
-- total_cost is calculated from quantity and unit_price before saving.
CREATE TABLE expenses (
    expense_id INT AUTO_INCREMENT PRIMARY KEY,
    expense_date DATE NOT NULL,
    category ENUM(
        'fuel',
        'chemicals',
        'materials',
        'equipment',
        'other'
    ) NOT NULL,
    description VARCHAR(255) NOT NULL,
    quantity DECIMAL(10,2) NOT NULL DEFAULT 1,
    unit_price DECIMAL(10,2) NOT NULL,
    total_cost DECIMAL(10,2) NOT NULL,
    receipt_path VARCHAR(255) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
