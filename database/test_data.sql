-- Handled test data. Run after schema.sql.
-- Test logins:
--   manager@handled-nea.com  / Manager123!
--   customer@handled-nea.com / Customer123!
USE handled_nea;

-- Test accounts.
INSERT INTO users (user_id, email, password_hash, role) VALUES
(1, 'customer@handled-nea.com', '$2y$10$RJT5.aMZPJ4N45hC5BS1oOywdGXgRKr2SsbwDbHQQ4nIC3cTvtEDW', 'customer'),
(2, 'manager@handled-nea.com',  '$2y$10$lbgp41OiSW9/tjbzAvspAel8ZGBvHPRYDgDHamvjQnzWIUJPldRPS', 'manager');

-- One online customer and one customer added by the manager (no account).
INSERT INTO customers (customer_id, user_id, full_name, email, phone, notes) VALUES
(1, 1, 'Harrison Test', 'customer@handled-nea.com', '07700 900123', NULL),
(2, NULL, 'Margaret Hill', 'm.hill@example.com', '01206 555014', 'Prefers phone calls.');

-- Properties, including two for the same customer (SC4).
INSERT INTO properties (property_id, customer_id, address, notes) VALUES
(1, 1, '12 Station Road, Colchester, CO1 1AA', 'Side gate code 4721.'),
(2, 1, '3 Mill Lane, Colchester, CO2 7BB', 'Rental property. Tenant has a dog.'),
(3, 2, '48 Oak Avenue, Witham, CM8 2CC', 'Park on the drive.');

-- Services.
INSERT INTO services (service_id, service_name, description, base_price, base_duration) VALUES
(1, 'Window Cleaning', 'Exterior window cleaning using a water-fed pole.', 15.00, 20),
(2, 'Patio Cleaning', 'Pressure washing of patios and paths.', 30.00, 30);

-- Questions for each service.
-- Quantity and area effects are per window or per square metre.
INSERT INTO service_questions
    (question_id, service_id, question_text, input_type, price_effect, duration_effect, min_value, max_value, display_order) VALUES
(1, 1, 'What type of property is it?', 'multiple_choice', 0, 0, NULL, NULL, 1),
(2, 1, 'How many windows need cleaning?', 'quantity', 2.00, 3, 1, 60, 2),
(3, 1, 'Should frames and sills be cleaned?', 'price_choice', 0, 0, NULL, NULL, 3),
(4, 2, 'What is the area of the patio in square metres?', 'area', 3.00, 2, 1, 200, 1),
(5, 2, 'How dirty is the patio?', 'time_choice', 0, 0, NULL, NULL, 2),
(6, 2, 'Should the patio be re-sanded and sealed?', 'price_choice', 0, 0, NULL, NULL, 3);

-- Options for choice questions.
INSERT INTO question_options (question_id, option_text, price_effect, duration_effect) VALUES
(1, 'House', 0, 0),
(1, 'Bungalow', 0, 0),
(1, 'Flat', 0, 0),
(3, 'Yes', 10.00, 15),
(3, 'No', 0, 0),
(5, 'Light', 0, 0),
(5, 'Moderate', 0, 20),
(5, 'Heavy', 0, 45),
(6, 'Yes', 40.00, 60),
(6, 'No', 0, 0);

-- Working hours: Monday to Friday 08:00-16:00 (480 minutes), weekends off.
INSERT INTO working_hours (day_of_week, start_time, end_time, is_working) VALUES
(1, '08:00', '16:00', TRUE),
(2, '08:00', '16:00', TRUE),
(3, '08:00', '16:00', TRUE),
(4, '08:00', '16:00', TRUE),
(5, '08:00', '16:00', TRUE),
(6, '09:00', '13:00', FALSE),
(7, '09:00', '13:00', FALSE);

-- Buffer time added after every job.
INSERT INTO booking_settings (buffer_minutes) VALUES (15);
