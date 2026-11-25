
SET SQLBLANKLINES ON;

-- ==========================================
-- MEDTRACK SAMPLE DATA
-- 14. INVOICE_ITEMS
-- ==========================================

-- INVOICE 1: Ali Ahmed
-- Total = 2500 + 500 + 500 = 3500

INSERT INTO invoice_items
(invoice_id, item_description, item_type,
 quantity, unit_price, subtotal)
VALUES
(
    (SELECT invoice_id FROM invoices
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'ali.ahmed@gmail.com')),
    'Cardiology Consultation', 'CONSULTATION',
    1, 2500, 2500
);

INSERT INTO invoice_items
(invoice_id, item_description, item_type,
 quantity, unit_price, subtotal)
VALUES
(
    (SELECT invoice_id FROM invoices
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'ali.ahmed@gmail.com')),
    'Medicine Charges', 'MEDICINE',
    1, 500, 500
);

INSERT INTO invoice_items
(invoice_id, item_description, item_type,
 quantity, unit_price, subtotal)
VALUES
(
    (SELECT invoice_id FROM invoices
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'ali.ahmed@gmail.com')),
    'General Ward Bed Charges', 'BED',
    1, 500, 500
);


-- INVOICE 2: Ayesha Malik
-- Total = 3000 + 1500 + 500 = 5000

INSERT INTO invoice_items
(invoice_id, item_description, item_type,
 quantity, unit_price, subtotal)
VALUES
(
    (SELECT invoice_id FROM invoices
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'ayesha.malik@gmail.com')),
    'Neurology Consultation', 'CONSULTATION',
    1, 3000, 3000
);

INSERT INTO invoice_items
(invoice_id, item_description, item_type,
 quantity, unit_price, subtotal)
VALUES
(
    (SELECT invoice_id FROM invoices
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'ayesha.malik@gmail.com')),
    'Medicine Charges', 'MEDICINE',
    1, 1500, 1500
);

INSERT INTO invoice_items
(invoice_id, item_description, item_type,
 quantity, unit_price, subtotal)
VALUES
(
    (SELECT invoice_id FROM invoices
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'ayesha.malik@gmail.com')),
    'ICU Bed Charges', 'BED',
    1, 500, 500
);


-- INVOICE 3: Usman Khan
-- Total = 2200 + 300 + 300 = 2800

INSERT INTO invoice_items
(invoice_id, item_description, item_type,
 quantity, unit_price, subtotal)
VALUES
(
    (SELECT invoice_id FROM invoices
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'usman.khan@gmail.com')),
    'Orthopedic Consultation', 'CONSULTATION',
    1, 2200, 2200
);

INSERT INTO invoice_items
(invoice_id, item_description, item_type,
 quantity, unit_price, subtotal)
VALUES
(
    (SELECT invoice_id FROM invoices
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'usman.khan@gmail.com')),
    'Medicine Charges', 'MEDICINE',
    1, 300, 300
);

INSERT INTO invoice_items
(invoice_id, item_description, item_type,
 quantity, unit_price, subtotal)
VALUES
(
    (SELECT invoice_id FROM invoices
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'usman.khan@gmail.com')),
    'General Ward Bed Charges', 'BED',
    1, 300, 300
);


-- INVOICE 4: Sara Javed
-- Total = 2500 + 2500 + 1500 = 6500

INSERT INTO invoice_items
(invoice_id, item_description, item_type,
 quantity, unit_price, subtotal)
VALUES
(
    (SELECT invoice_id FROM invoices
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'sara.javed@gmail.com')),
    'Cardiology Consultation', 'CONSULTATION',
    1, 2500, 2500
);

INSERT INTO invoice_items
(invoice_id, item_description, item_type,
 quantity, unit_price, subtotal)
VALUES
(
    (SELECT invoice_id FROM invoices
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'sara.javed@gmail.com')),
    'Medicine Charges', 'MEDICINE',
    1, 2500, 2500
);

INSERT INTO invoice_items
(invoice_id, item_description, item_type,
 quantity, unit_price, subtotal)
VALUES
(
    (SELECT invoice_id FROM invoices
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'sara.javed@gmail.com')),
    'Private Ward Bed Charges', 'BED',
    1, 1500, 1500
);


-- INVOICE 5: Hamza Raza
-- Total = 1800 + 1200 + 1200 = 4200

INSERT INTO invoice_items
(invoice_id, item_description, item_type,
 quantity, unit_price, subtotal)
VALUES
(
    (SELECT invoice_id FROM invoices
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'hamza.raza@gmail.com')),
    'Pediatric Consultation', 'CONSULTATION',
    1, 1800, 1800
);

INSERT INTO invoice_items
(invoice_id, item_description, item_type,
 quantity, unit_price, subtotal)
VALUES
(
    (SELECT invoice_id FROM invoices
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'hamza.raza@gmail.com')),
    'Medicine Charges', 'MEDICINE',
    1, 1200, 1200
);

INSERT INTO invoice_items
(invoice_id, item_description, item_type,
 quantity, unit_price, subtotal)
VALUES
(
    (SELECT invoice_id FROM invoices
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'hamza.raza@gmail.com')),
    'Pediatric Ward Bed Charges', 'BED',
    1, 1200, 1200
);

COMMIT;

-- ==========================================
-- VERIFY INVOICE ITEMS
-- ==========================================

SELECT
    ii.invoice_item_id,
    i.invoice_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    ii.item_description,
    ii.item_type,
    ii.quantity,
    ii.unit_price,
    ii.subtotal
FROM invoice_items ii
JOIN invoices i
    ON ii.invoice_id = i.invoice_id
JOIN patients p
    ON i.patient_id = p.patient_id
ORDER BY i.invoice_id, ii.invoice_item_id;
