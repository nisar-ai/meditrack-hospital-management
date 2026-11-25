
SET SQLBLANKLINES ON;

-- ==========================================
-- MEDTRACK SAMPLE DATA
-- 15. PAYMENTS
-- ==========================================

-- PAYMENT 1: Ali Ahmed
-- Invoice net amount = 3300
-- Paid = 1000 (Partial payment)

INSERT INTO payments
(invoice_id, amount_paid, payment_method,
 transaction_reference, payment_status)
VALUES
(
    (SELECT invoice_id FROM invoices
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'ali.ahmed@gmail.com')),
    1000,
    'CASH',
    'MT-PAY-001',
    'COMPLETED'
);

-- PAYMENT 2: Ayesha Malik
-- Invoice net amount = 5000
-- Paid = 5000 (Full payment)

INSERT INTO payments
(invoice_id, amount_paid, payment_method,
 transaction_reference, payment_status)
VALUES
(
    (SELECT invoice_id FROM invoices
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'ayesha.malik@gmail.com')),
    5000,
    'CARD',
    'MT-PAY-002',
    'COMPLETED'
);

-- PAYMENT 3: Usman Khan
-- Invoice net amount = 2700
-- Paid = 1000 (Partial payment)

INSERT INTO payments
(invoice_id, amount_paid, payment_method,
 transaction_reference, payment_status)
VALUES
(
    (SELECT invoice_id FROM invoices
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'usman.khan@gmail.com')),
    1000,
    'ONLINE',
    'MT-PAY-003',
    'COMPLETED'
);

-- PAYMENT 4: Sara Javed
-- Invoice net amount = 6000
-- Paid = 2000 (Partial payment)

INSERT INTO payments
(invoice_id, amount_paid, payment_method,
 transaction_reference, payment_status)
VALUES
(
    (SELECT invoice_id FROM invoices
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'sara.javed@gmail.com')),
    2000,
    'BANK_TRANSFER',
    'MT-PAY-004',
    'COMPLETED'
);

-- PAYMENT 5: Hamza Raza
-- Invoice net amount = 4000
-- Paid = 4000 (Full payment)

INSERT INTO payments
(invoice_id, amount_paid, payment_method,
 transaction_reference, payment_status)
VALUES
(
    (SELECT invoice_id FROM invoices
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'hamza.raza@gmail.com')),
    4000,
    'CASH',
    'MT-PAY-005',
    'COMPLETED'
);

COMMIT;

-- ==========================================
-- VERIFY PAYMENT RECORDS
-- ==========================================

SELECT
    py.payment_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    py.amount_paid,
    py.payment_method,
    py.payment_status,
    py.transaction_reference,
    py.payment_date
FROM payments py
JOIN invoices i
    ON py.invoice_id = i.invoice_id
JOIN patients p
    ON i.patient_id = p.patient_id
ORDER BY py.payment_id;
