
SET SQLBLANKLINES ON;

-- =====================================================
-- MEDTRACK
-- STEP 16: BASIC SQL QUERIES
-- Total: 18 Queries
-- =====================================================


-- =====================================================
-- SECTION 1: DISPLAY ALL RECORDS
-- =====================================================

-- QUERY 1: Display all departments
SELECT *
FROM departments;


-- QUERY 2: Display all doctors
SELECT *
FROM doctors;


-- QUERY 3: Display all patients
SELECT *
FROM patients;


-- QUERY 4: Display all medicines
SELECT *
FROM medicines;


-- QUERY 5: Display all appointments
SELECT *
FROM appointments;


-- QUERY 6: Display all wards
SELECT *
FROM wards;


-- QUERY 7: Display all beds
SELECT *
FROM beds;


-- QUERY 8: Display all admissions
SELECT *
FROM admissions;


-- QUERY 9: Display all invoices
SELECT *
FROM invoices;


-- QUERY 10: Display all payments
SELECT *
FROM payments;



-- =====================================================
-- SECTION 2: SELECT SPECIFIC COLUMNS
-- =====================================================

-- QUERY 11: Display patient names and phone numbers
SELECT
    first_name,
    last_name,
    phone
FROM patients;



-- =====================================================
-- SECTION 3: FILTER RECORDS USING WHERE
-- =====================================================

-- QUERY 12: Find patients with A+ blood group
SELECT
    first_name,
    last_name,
    blood_group
FROM patients
WHERE blood_group = 'A+';


-- QUERY 13: Find doctors charging more than Rs. 2000
SELECT
    first_name,
    last_name,
    specialization,
    consultation_fee
FROM doctors
WHERE consultation_fee > 2000;


-- QUERY 14: Find medicines with low stock
SELECT
    medicine_name,
    stock_quantity,
    reorder_level
FROM medicines
WHERE stock_quantity <= reorder_level;


-- QUERY 15: Display patients alphabetically
SELECT
    patient_id,
    first_name,
    last_name
FROM patients
ORDER BY first_name ASC;


-- QUERY 16: Display doctors from highest to lowest consultation fee
SELECT
    first_name,
    last_name,
    consultation_fee
FROM doctors
ORDER BY consultation_fee DESC;


-- QUERY 17: Find appointments with BOOKED status
SELECT *
FROM appointments
WHERE appointment_status = 'BOOKED';


-- QUERY 18: Find patients whose first name starts with A
SELECT *
FROM patients
WHERE first_name LIKE 'A%';



-- =====================================================
-- END OF STEP 16
-- MEDTRACK BASIC SQL QUERIES
-- =====================================================

-- =====================================================
-- STEP 17: AGGREGATE FUNCTIONS
-- =====================================================


-- QUERY 19: COUNT()
-- Count total registered patients

SELECT COUNT(*) AS total_patients
FROM patients;


-- QUERY 20: COUNT()
-- Count total doctors

SELECT COUNT(*) AS total_doctors
FROM doctors;


-- QUERY 21: SUM()
-- Calculate total medicine stock

SELECT SUM(stock_quantity) AS total_medicine_stock
FROM medicines;


-- QUERY 22: SUM()
-- Calculate total invoice amount

SELECT SUM(net_amount) AS total_invoice_amount
FROM invoices;


-- QUERY 23: SUM()
-- Calculate total completed payments

SELECT SUM(amount_paid) AS total_payments_received
FROM payments
WHERE payment_status = 'COMPLETED';


-- QUERY 24: AVG()
-- Calculate average doctor consultation fee

SELECT ROUND(AVG(consultation_fee), 2) AS average_consultation_fee
FROM doctors;


-- QUERY 25: AVG()
-- Calculate average medicine price

SELECT ROUND(AVG(unit_price), 2) AS average_medicine_price
FROM medicines;


-- QUERY 26: MIN()
-- Find the lowest doctor consultation fee

SELECT MIN(consultation_fee) AS lowest_consultation_fee
FROM doctors;


-- QUERY 27: MAX()
-- Find the highest doctor consultation fee

SELECT MAX(consultation_fee) AS highest_consultation_fee
FROM doctors;


-- QUERY 28: MIN() AND MAX()
-- Find the cheapest and most expensive medicine

SELECT
    MIN(unit_price) AS cheapest_medicine,
    MAX(unit_price) AS most_expensive_medicine
FROM medicines;


-- QUERY 29: COUNT()
-- Count appointments by their current status

SELECT
    appointment_status,
    COUNT(*) AS total_appointments
FROM appointments
GROUP BY appointment_status
ORDER BY appointment_status;


-- QUERY 30: SUM()
-- Calculate total revenue received through each payment method

SELECT
    payment_method,
    SUM(amount_paid) AS total_received
FROM payments
WHERE payment_status = 'COMPLETED'
GROUP BY payment_method
ORDER BY total_received DESC;


-- QUERY 31: COUNT()
-- Count patients by gender

SELECT
    gender,
    COUNT(*) AS total_patients
FROM patients
GROUP BY gender;


-- QUERY 32: AVG()
-- Calculate average consultation fee by department

SELECT
    d.dept_name,
    ROUND(AVG(doc.consultation_fee), 2) AS average_fee
FROM departments d
JOIN doctors doc
    ON d.dept_id = doc.dept_id
GROUP BY d.dept_name
ORDER BY average_fee DESC;


-- QUERY 33: COUNT()
-- Count beds according to their status

SELECT
    bed_status,
    COUNT(*) AS total_beds
FROM beds
GROUP BY bed_status
ORDER BY bed_status;


-- QUERY 34: SUM()
-- Calculate total outstanding invoice balance

SELECT
    SUM(
        i.net_amount -
        NVL(
            (SELECT SUM(py.amount_paid)
             FROM payments py
             WHERE py.invoice_id = i.invoice_id
             AND py.payment_status = 'COMPLETED'),
            0
        )
    ) AS total_outstanding_balance
FROM invoices i
WHERE i.invoice_status IN ('UNPAID', 'PARTIAL');


-- =====================================================
-- END OF STEP 17: AGGREGATE FUNCTIONS
-- =====================================================

-- =====================================================
-- STEP 18: SQL JOINS
-- MEDTRACK HOSPITAL MANAGEMENT SYSTEM
-- =====================================================


-- QUERY 35: INNER JOIN
-- Display patients with their appointments

SELECT
    p.patient_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    a.appointment_date,
    a.appointment_time,
    a.appointment_status
FROM patients p
INNER JOIN appointments a
    ON p.patient_id = a.patient_id;


-- QUERY 36: INNER JOIN
-- Display doctors with their departments

SELECT
    d.doctor_id,
    d.first_name || ' ' || d.last_name AS doctor_name,
    d.specialization,
    dep.dept_name
FROM doctors d
INNER JOIN departments dep
    ON d.dept_id = dep.dept_id;


-- QUERY 37: INNER JOIN
-- Display appointments with patient and doctor names

SELECT
    a.appointment_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    d.first_name || ' ' || d.last_name AS doctor_name,
    a.appointment_date,
    a.appointment_time,
    a.appointment_status
FROM appointments a
INNER JOIN patients p
    ON a.patient_id = p.patient_id
INNER JOIN doctors d
    ON a.doctor_id = d.doctor_id;


-- QUERY 38: INNER JOIN
-- Display patient medical visits and diagnoses

SELECT
    p.first_name || ' ' || p.last_name AS patient_name,
    v.visit_date,
    v.symptoms,
    v.diagnosis,
    v.treatment_notes
FROM visits v
INNER JOIN patients p
    ON v.patient_id = p.patient_id;


-- QUERY 39: INNER JOIN
-- Display prescriptions with patient and doctor names

SELECT
    pr.prescription_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    d.first_name || ' ' || d.last_name AS doctor_name,
    pr.prescription_date,
    pr.instructions
FROM prescriptions pr
INNER JOIN patients p
    ON pr.patient_id = p.patient_id
INNER JOIN doctors d
    ON pr.doctor_id = d.doctor_id;


-- QUERY 40: INNER JOIN
-- Display prescription medicines

SELECT
    p.first_name || ' ' || p.last_name AS patient_name,
    m.medicine_name,
    pi.dosage,
    pi.frequency,
    pi.duration_days,
    pi.quantity
FROM prescription_items pi
INNER JOIN prescriptions pr
    ON pi.prescription_id = pr.prescription_id
INNER JOIN patients p
    ON pr.patient_id = p.patient_id
INNER JOIN medicines m
    ON pi.medicine_id = m.medicine_id;


-- QUERY 41: INNER JOIN
-- Display wards with their beds

SELECT
    w.ward_name,
    w.ward_type,
    b.bed_number,
    b.bed_status
FROM wards w
INNER JOIN beds b
    ON w.ward_id = b.ward_id
ORDER BY w.ward_name, b.bed_number;


-- QUERY 42: INNER JOIN
-- Display patient admissions and bed details

SELECT
    p.first_name || ' ' || p.last_name AS patient_name,
    w.ward_name,
    b.bed_number,
    a.admission_date,
    a.admission_status
FROM admissions a
INNER JOIN patients p
    ON a.patient_id = p.patient_id
INNER JOIN beds b
    ON a.bed_id = b.bed_id
INNER JOIN wards w
    ON b.ward_id = w.ward_id;


-- QUERY 43: INNER JOIN
-- Display invoices with patient names

SELECT
    i.invoice_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    i.invoice_date,
    i.total_amount,
    i.discount_amount,
    i.net_amount,
    i.invoice_status
FROM invoices i
INNER JOIN patients p
    ON i.patient_id = p.patient_id;


-- QUERY 44: INNER JOIN
-- Display invoice items with patient names

SELECT
    p.first_name || ' ' || p.last_name AS patient_name,
    i.invoice_id,
    ii.item_description,
    ii.item_type,
    ii.quantity,
    ii.subtotal
FROM invoice_items ii
INNER JOIN invoices i
    ON ii.invoice_id = i.invoice_id
INNER JOIN patients p
    ON i.patient_id = p.patient_id;


-- QUERY 45: INNER JOIN
-- Display payments with patient and invoice information

SELECT
    py.payment_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    py.amount_paid,
    py.payment_method,
    py.payment_status,
    i.invoice_status
FROM payments py
INNER JOIN invoices i
    ON py.invoice_id = i.invoice_id
INNER JOIN patients p
    ON i.patient_id = p.patient_id;


-- =====================================================
-- LEFT JOIN QUERIES
-- =====================================================


-- QUERY 46: LEFT JOIN
-- Display all patients, including patients without appointments

SELECT
    p.patient_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    a.appointment_id,
    a.appointment_date,
    a.appointment_status
FROM patients p
LEFT JOIN appointments a
    ON p.patient_id = a.patient_id;


-- QUERY 47: LEFT JOIN
-- Display all doctors, including doctors without appointments

SELECT
    d.doctor_id,
    d.first_name || ' ' || d.last_name AS doctor_name,
    d.specialization,
    a.appointment_id,
    a.appointment_date
FROM doctors d
LEFT JOIN appointments a
    ON d.doctor_id = a.doctor_id;


-- QUERY 48: LEFT JOIN
-- Display all wards, including wards without beds

SELECT
    w.ward_name,
    b.bed_number,
    b.bed_status
FROM wards w
LEFT JOIN beds b
    ON w.ward_id = b.ward_id;


-- =====================================================
-- RIGHT JOIN QUERIES
-- =====================================================


-- QUERY 49: RIGHT JOIN
-- Display all appointments and their patient information

SELECT
    p.first_name || ' ' || p.last_name AS patient_name,
    a.appointment_id,
    a.appointment_date,
    a.appointment_status
FROM patients p
RIGHT JOIN appointments a
    ON p.patient_id = a.patient_id;


-- QUERY 50: RIGHT JOIN
-- Display all beds and their ward information

SELECT
    w.ward_name,
    b.bed_number,
    b.bed_status
FROM wards w
RIGHT JOIN beds b
    ON w.ward_id = b.ward_id;


-- =====================================================
-- FULL OUTER JOIN QUERIES
-- =====================================================


-- QUERY 51: FULL OUTER JOIN
-- Display all patients and all appointments,
-- including unmatched records from both tables

SELECT
    p.first_name || ' ' || p.last_name AS patient_name,
    a.appointment_id,
    a.appointment_date,
    a.appointment_status
FROM patients p
FULL OUTER JOIN appointments a
    ON p.patient_id = a.patient_id;


-- QUERY 52: FULL OUTER JOIN
-- Display all doctors and departments,
-- including unmatched records from both tables

SELECT
    d.first_name || ' ' || d.last_name AS doctor_name,
    dep.dept_name
FROM doctors d
FULL OUTER JOIN departments dep
    ON d.dept_id = dep.dept_id;


-- =====================================================
-- END OF STEP 18: SQL JOINS
-- =====================================================

-- =====================================================
-- STEP 19: SUBQUERIES AND NESTED QUERIES
-- MEDTRACK HOSPITAL MANAGEMENT SYSTEM
-- =====================================================


-- QUERY 53: Find doctors charging more than average fee

SELECT
    first_name,
    last_name,
    specialization,
    consultation_fee
FROM doctors
WHERE consultation_fee >
      (SELECT AVG(consultation_fee) FROM doctors);


-- QUERY 54: Find the doctor with the highest consultation fee

SELECT
    first_name,
    last_name,
    specialization,
    consultation_fee
FROM doctors
WHERE consultation_fee =
      (SELECT MAX(consultation_fee) FROM doctors);


-- QUERY 55: Find the doctor with the lowest consultation fee

SELECT
    first_name,
    last_name,
    specialization,
    consultation_fee
FROM doctors
WHERE consultation_fee =
      (SELECT MIN(consultation_fee) FROM doctors);


-- QUERY 56: Find patients who have appointments

SELECT
    patient_id,
    first_name,
    last_name
FROM patients
WHERE patient_id IN
      (SELECT patient_id FROM appointments);


-- QUERY 57: Find patients who do not have appointments

SELECT
    patient_id,
    first_name,
    last_name
FROM patients
WHERE patient_id NOT IN
      (SELECT patient_id
       FROM appointments
       WHERE patient_id IS NOT NULL);


-- QUERY 58: Find doctors who have appointments

SELECT
    doctor_id,
    first_name,
    last_name,
    specialization
FROM doctors
WHERE doctor_id IN
      (SELECT doctor_id FROM appointments);


-- QUERY 59: Find doctors who do not have appointments

SELECT
    doctor_id,
    first_name,
    last_name,
    specialization
FROM doctors
WHERE doctor_id NOT IN
      (SELECT doctor_id
       FROM appointments
       WHERE doctor_id IS NOT NULL);


-- QUERY 60: Find medicines priced above average

SELECT
    medicine_name,
    unit_price
FROM medicines
WHERE unit_price >
      (SELECT AVG(unit_price) FROM medicines);


-- QUERY 61: Find medicines with stock below average

SELECT
    medicine_name,
    stock_quantity
FROM medicines
WHERE stock_quantity <
      (SELECT AVG(stock_quantity) FROM medicines);


-- QUERY 62: Find patients who have completed visits

SELECT
    patient_id,
    first_name,
    last_name
FROM patients
WHERE patient_id IN
      (SELECT patient_id FROM visits);


-- QUERY 63: Find patients who have prescriptions

SELECT
    patient_id,
    first_name,
    last_name
FROM patients
WHERE patient_id IN
      (SELECT patient_id FROM prescriptions);


-- QUERY 64: Find patients who have hospital admissions

SELECT
    patient_id,
    first_name,
    last_name
FROM patients
WHERE patient_id IN
      (SELECT patient_id FROM admissions);


-- QUERY 65: Find patients with unpaid invoices

SELECT
    patient_id,
    first_name,
    last_name
FROM patients
WHERE patient_id IN
      (SELECT patient_id
       FROM invoices
       WHERE invoice_status = 'UNPAID');


-- QUERY 66: Find patients with partially paid invoices

SELECT
    patient_id,
    first_name,
    last_name
FROM patients
WHERE patient_id IN
      (SELECT patient_id
       FROM invoices
       WHERE invoice_status = 'PARTIAL');


-- QUERY 67: Find patients whose invoice is greater
-- than the average invoice amount

SELECT
    p.first_name,
    p.last_name,
    i.net_amount
FROM patients p
JOIN invoices i
    ON p.patient_id = i.patient_id
WHERE i.net_amount >
      (SELECT AVG(net_amount) FROM invoices);


-- QUERY 68: Find invoices with no payment records

SELECT
    invoice_id,
    net_amount,
    invoice_status
FROM invoices
WHERE invoice_id NOT IN
      (SELECT invoice_id
       FROM payments
       WHERE invoice_id IS NOT NULL);


-- QUERY 69: Find departments that have doctors

SELECT
    dept_id,
    dept_name
FROM departments
WHERE dept_id IN
      (SELECT dept_id FROM doctors);


-- QUERY 70: Find departments without doctors

SELECT
    dept_id,
    dept_name
FROM departments
WHERE dept_id NOT IN
      (SELECT dept_id
       FROM doctors
       WHERE dept_id IS NOT NULL);


-- QUERY 71: Find doctors whose fee is greater than
-- the fee of Dr. Fatima Noor

SELECT
    first_name,
    last_name,
    specialization,
    consultation_fee
FROM doctors
WHERE consultation_fee >
      (SELECT consultation_fee
       FROM doctors
       WHERE email = 'fatima.noor@medtrack.demo');


-- QUERY 72: Find medicines having the same category
-- as Paracetamol

SELECT
    medicine_name,
    category,
    unit_price
FROM medicines
WHERE category =
      (SELECT category
       FROM medicines
       WHERE medicine_name = 'Paracetamol');


-- =====================================================
-- END OF STEP 19: SUBQUERIES
-- =====================================================

-- =====================================================
-- STEP 21: ADVANCED SQL REPORTS AND ANALYTICS
-- MEDTRACK HOSPITAL MANAGEMENT SYSTEM
-- =====================================================


-- QUERY 73: DAILY APPOINTMENT REPORT
-- Display appointments scheduled for a particular date

SELECT
    appointment_id,
    patient_name,
    doctor_name,
    appointment_time,
    appointment_status
FROM vw_appointment_details
WHERE appointment_date >= DATE '2026-11-24'
AND appointment_date < DATE '2026-11-25'
ORDER BY appointment_time;


-- QUERY 74: DOCTOR WORKLOAD REPORT
-- Count appointments assigned to each doctor

SELECT
    d.doctor_id,
    d.first_name || ' ' || d.last_name AS doctor_name,
    d.specialization,
    COUNT(a.appointment_id) AS total_appointments
FROM doctors d
LEFT JOIN appointments a
    ON d.doctor_id = a.doctor_id
GROUP BY
    d.doctor_id,
    d.first_name,
    d.last_name,
    d.specialization
ORDER BY total_appointments DESC;


-- QUERY 75: DEPARTMENT-WISE DOCTOR REPORT
-- Count doctors in each department

SELECT
    dep.dept_name,
    COUNT(d.doctor_id) AS total_doctors
FROM departments dep
LEFT JOIN doctors d
    ON dep.dept_id = d.dept_id
GROUP BY dep.dept_id, dep.dept_name
ORDER BY total_doctors DESC;


-- QUERY 76: PATIENT REGISTRATION REPORT
-- Count registered patients by gender

SELECT
    gender,
    COUNT(*) AS total_patients
FROM patients
GROUP BY gender
ORDER BY gender;


-- QUERY 77: BLOOD GROUP REPORT
-- Count patients according to blood group

SELECT
    blood_group,
    COUNT(*) AS total_patients
FROM patients
WHERE blood_group IS NOT NULL
GROUP BY blood_group
ORDER BY total_patients DESC;


-- QUERY 78: BED OCCUPANCY REPORT
-- Display total, occupied and available beds by ward

SELECT
    w.ward_name,
    COUNT(b.bed_id) AS actual_beds,
    SUM(
        CASE WHEN b.bed_status = 'OCCUPIED'
             THEN 1 ELSE 0 END
    ) AS occupied_beds,
    SUM(
        CASE WHEN b.bed_status = 'AVAILABLE'
             THEN 1 ELSE 0 END
    ) AS available_beds
FROM wards w
LEFT JOIN beds b
    ON w.ward_id = b.ward_id
GROUP BY w.ward_id, w.ward_name
ORDER BY w.ward_name;


-- QUERY 79: BED OCCUPANCY PERCENTAGE
-- Calculate overall bed occupancy percentage

SELECT
    COUNT(*) AS total_beds,
    SUM(
        CASE WHEN bed_status = 'OCCUPIED'
             THEN 1 ELSE 0 END
    ) AS occupied_beds,
    ROUND(
        SUM(
            CASE WHEN bed_status = 'OCCUPIED'
                 THEN 1 ELSE 0 END
        ) * 100 / NULLIF(COUNT(*), 0),
        2
    ) AS occupancy_percentage
FROM beds;


-- QUERY 80: LOW STOCK MEDICINE ALERT
-- Display medicines that need restocking

SELECT
    medicine_name,
    stock_quantity,
    reorder_level,
    unit_price
FROM vw_medicine_stock
WHERE stock_status = 'LOW STOCK'
ORDER BY stock_quantity;


-- QUERY 81: EXPIRING MEDICINES REPORT
-- Display medicines expiring within the next year
-- relative to the system date

SELECT
    medicine_name,
    expiry_date,
    stock_quantity
FROM medicines
WHERE expiry_date >= TRUNC(SYSDATE)
AND expiry_date < ADD_MONTHS(TRUNC(SYSDATE), 12)
ORDER BY expiry_date;


-- QUERY 82: PATIENT MEDICAL HISTORY REPORT
-- Display patient diagnoses and doctor details

SELECT
    patient_name,
    doctor_name,
    visit_date,
    symptoms,
    diagnosis,
    follow_up_date
FROM vw_patient_medical_history
ORDER BY visit_date DESC;


-- QUERY 83: PRESCRIPTION REPORT
-- Display all prescribed medicines

SELECT
    patient_name,
    doctor_name,
    medicine_name,
    dosage,
    frequency,
    duration_days,
    quantity
FROM vw_prescription_details
ORDER BY prescription_id;


-- QUERY 84: REVENUE BY PAYMENT METHOD
-- Calculate completed payments for each method

SELECT
    payment_method,
    COUNT(*) AS total_transactions,
    SUM(amount_paid) AS total_revenue
FROM payments
WHERE payment_status = 'COMPLETED'
GROUP BY payment_method
ORDER BY total_revenue DESC;


-- QUERY 85: INVOICE COLLECTION REPORT
-- Compare billed amount with received payments

SELECT
    i.invoice_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    i.net_amount AS billed_amount,
    NVL(SUM(
        CASE
            WHEN py.payment_status = 'COMPLETED'
            THEN py.amount_paid
            ELSE 0
        END
    ), 0) AS amount_received,
    i.net_amount - NVL(SUM(
        CASE
            WHEN py.payment_status = 'COMPLETED'
            THEN py.amount_paid
            ELSE 0
        END
    ), 0) AS remaining_balance,
    i.invoice_status
FROM invoices i
JOIN patients p
    ON i.patient_id = p.patient_id
LEFT JOIN payments py
    ON i.invoice_id = py.invoice_id
GROUP BY
    i.invoice_id,
    p.first_name,
    p.last_name,
    i.net_amount,
    i.invoice_status
ORDER BY i.invoice_id;


-- QUERY 86: OUTSTANDING PAYMENT REPORT
-- Display patients who still owe money

SELECT
    p.first_name || ' ' || p.last_name AS patient_name,
    i.invoice_id,
    i.net_amount,
    NVL(SUM(
        CASE
            WHEN py.payment_status = 'COMPLETED'
            THEN py.amount_paid
            ELSE 0
        END
    ), 0) AS amount_paid,
    i.net_amount - NVL(SUM(
        CASE
            WHEN py.payment_status = 'COMPLETED'
            THEN py.amount_paid
            ELSE 0
        END
    ), 0) AS outstanding_amount
FROM invoices i
JOIN patients p
    ON i.patient_id = p.patient_id
LEFT JOIN payments py
    ON i.invoice_id = py.invoice_id
GROUP BY
    p.first_name,
    p.last_name,
    i.invoice_id,
    i.net_amount
HAVING i.net_amount > NVL(SUM(
    CASE
        WHEN py.payment_status = 'COMPLETED'
        THEN py.amount_paid
        ELSE 0
    END
), 0)
ORDER BY outstanding_amount DESC;


-- QUERY 87: HOSPITAL SUMMARY REPORT
-- Display important hospital statistics

SELECT
    (SELECT COUNT(*) FROM patients) AS total_patients,
    (SELECT COUNT(*) FROM doctors) AS total_doctors,
    (SELECT COUNT(*) FROM appointments) AS total_appointments,
    (SELECT COUNT(*) FROM admissions
     WHERE admission_status = 'ADMITTED') AS current_admissions,
    (SELECT COUNT(*) FROM beds
     WHERE bed_status = 'AVAILABLE') AS available_beds,
    (SELECT COUNT(*) FROM medicines
     WHERE stock_quantity <= reorder_level) AS low_stock_medicines,
    (SELECT NVL(SUM(amount_paid), 0)
     FROM payments
     WHERE payment_status = 'COMPLETED') AS total_revenue
FROM dual;


-- =====================================================
-- END OF STEP 21: ADVANCED REPORTS
-- =====================================================
