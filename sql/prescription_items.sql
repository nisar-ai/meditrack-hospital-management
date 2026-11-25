
SET SQLBLANKLINES ON;

-- ==========================================
-- MEDTRACK SAMPLE DATA
-- 9. PRESCRIPTION_ITEMS
-- ==========================================

-- Prescription 1: Ali Ahmed
INSERT INTO prescription_items
(prescription_id, medicine_id, dosage, frequency,
 duration_days, quantity, instructions)
VALUES
(
    (SELECT pr.prescription_id
     FROM prescriptions pr
     JOIN patients p ON pr.patient_id = p.patient_id
     WHERE p.email = 'ali.ahmed@gmail.com'),
    (SELECT medicine_id FROM medicines
     WHERE medicine_name = 'Paracetamol'),
    '500 mg', 'Twice daily', 5, 10,
    'Use only as directed by the doctor.'
);

INSERT INTO prescription_items
(prescription_id, medicine_id, dosage, frequency,
 duration_days, quantity, instructions)
VALUES
(
    (SELECT pr.prescription_id
     FROM prescriptions pr
     JOIN patients p ON pr.patient_id = p.patient_id
     WHERE p.email = 'ali.ahmed@gmail.com'),
    (SELECT medicine_id FROM medicines
     WHERE medicine_name = 'Omeprazole'),
    '20 mg', 'Once daily', 7, 7,
    'Follow the prescription instructions.'
);

-- Prescription 2: Ayesha Malik
INSERT INTO prescription_items
(prescription_id, medicine_id, dosage, frequency,
 duration_days, quantity, instructions)
VALUES
(
    (SELECT pr.prescription_id
     FROM prescriptions pr
     JOIN patients p ON pr.patient_id = p.patient_id
     WHERE p.email = 'ayesha.malik@gmail.com'),
    (SELECT medicine_id FROM medicines
     WHERE medicine_name = 'Ibuprofen'),
    '200 mg', 'As prescribed', 3, 6,
    'Use according to doctor's instructions.'
);

-- Prescription 3: Usman Khan
INSERT INTO prescription_items
(prescription_id, medicine_id, dosage, frequency,
 duration_days, quantity, instructions)
VALUES
(
    (SELECT pr.prescription_id
     FROM prescriptions pr
     JOIN patients p ON pr.patient_id = p.patient_id
     WHERE p.email = 'usman.khan@gmail.com'),
    (SELECT medicine_id FROM medicines
     WHERE medicine_name = 'Paracetamol'),
    '500 mg', 'As prescribed', 3, 6,
    'Follow doctor's instructions.'
);

-- Prescription 4: Fatima Noor
INSERT INTO prescription_items
(prescription_id, medicine_id, dosage, frequency,
 duration_days, quantity, instructions)
VALUES
(
    (SELECT pr.prescription_id
     FROM prescriptions pr
     JOIN patients p ON pr.patient_id = p.patient_id
     WHERE p.email = 'fatima.noor@gmail.com'),
    (SELECT medicine_id FROM medicines
     WHERE medicine_name = 'Cetirizine'),
    '10 mg', 'Once daily', 5, 5,
    'Take according to the prescribed schedule.'
);

-- Prescription 5: Hamza Raza
INSERT INTO prescription_items
(prescription_id, medicine_id, dosage, frequency,
 duration_days, quantity, instructions)
VALUES
(
    (SELECT pr.prescription_id
     FROM prescriptions pr
     JOIN patients p ON pr.patient_id = p.patient_id
     WHERE p.email = 'hamza.raza@gmail.com'),
    (SELECT medicine_id FROM medicines
     WHERE medicine_name = 'Vitamin C'),
    '500 mg', 'Once daily', 5, 5,
    'Follow the doctor's instructions.'
);

COMMIT;

-- ==========================================
-- VERIFY PRESCRIPTION ITEMS
-- ==========================================

SELECT
    pi.item_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    m.medicine_name,
    pi.dosage,
    pi.frequency,
    pi.duration_days,
    pi.quantity
FROM prescription_items pi
JOIN prescriptions pr
    ON pi.prescription_id = pr.prescription_id
JOIN patients p
    ON pr.patient_id = p.patient_id
JOIN medicines m
    ON pi.medicine_id = m.medicine_id
ORDER BY pi.item_id;
