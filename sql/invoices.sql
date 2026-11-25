
SET SQLBLANKLINES ON;

-- ==========================================
-- MEDTRACK SAMPLE DATA
-- 13. INVOICES
-- ==========================================

-- Invoice 1: Ali Ahmed
INSERT INTO invoices
(patient_id, visit_id, admission_id, invoice_date,
 total_amount, discount_amount, tax_amount, net_amount,
 invoice_status)
VALUES
(
    (SELECT patient_id FROM patients
     WHERE email = 'ali.ahmed@gmail.com'),

    (SELECT visit_id FROM visits
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'ali.ahmed@gmail.com')),

    (SELECT admission_id FROM admissions
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'ali.ahmed@gmail.com')),

    DATE '2026-11-24',
    3500, 200, 0, 3300,
    'UNPAID'
);

-- Invoice 2: Ayesha Malik
INSERT INTO invoices
(patient_id, visit_id, admission_id, invoice_date,
 total_amount, discount_amount, tax_amount, net_amount,
 invoice_status)
VALUES
(
    (SELECT patient_id FROM patients
     WHERE email = 'ayesha.malik@gmail.com'),

    (SELECT visit_id FROM visits
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'ayesha.malik@gmail.com')),

    (SELECT admission_id FROM admissions
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'ayesha.malik@gmail.com')),

    DATE '2026-11-24',
    5000, 0, 0, 5000,
    'UNPAID'
);

-- Invoice 3: Usman Khan
INSERT INTO invoices
(patient_id, visit_id, admission_id, invoice_date,
 total_amount, discount_amount, tax_amount, net_amount,
 invoice_status)
VALUES
(
    (SELECT patient_id FROM patients
     WHERE email = 'usman.khan@gmail.com'),

    (SELECT visit_id FROM visits
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'usman.khan@gmail.com')),

    (SELECT admission_id FROM admissions
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'usman.khan@gmail.com')),

    DATE '2026-11-24',
    2800, 100, 0, 2700,
    'UNPAID'
);

-- Invoice 4: Sara Javed
INSERT INTO invoices
(patient_id, visit_id, admission_id, invoice_date,
 total_amount, discount_amount, tax_amount, net_amount,
 invoice_status)
VALUES
(
    (SELECT patient_id FROM patients
     WHERE email = 'sara.javed@gmail.com'),

    (SELECT visit_id FROM visits
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'sara.javed@gmail.com')),

    (SELECT admission_id FROM admissions
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'sara.javed@gmail.com')),

    DATE '2026-11-25',
    6500, 500, 0, 6000,
    'UNPAID'
);

-- Invoice 5: Hamza Raza
INSERT INTO invoices
(patient_id, visit_id, admission_id, invoice_date,
 total_amount, discount_amount, tax_amount, net_amount,
 invoice_status)
VALUES
(
    (SELECT patient_id FROM patients
     WHERE email = 'hamza.raza@gmail.com'),

    (SELECT visit_id FROM visits
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'hamza.raza@gmail.com')),

    (SELECT admission_id FROM admissions
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'hamza.raza@gmail.com')),

    DATE '2026-11-25',
    4200, 200, 0, 4000,
    'UNPAID'
);

COMMIT;

-- ==========================================
-- VERIFY INVOICE RECORDS
-- ==========================================

SELECT
    i.invoice_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    i.invoice_date,
    i.total_amount,
    i.discount_amount,
    i.tax_amount,
    i.net_amount,
    i.invoice_status
FROM invoices i
JOIN patients p
    ON i.patient_id = p.patient_id
ORDER BY i.invoice_id;
