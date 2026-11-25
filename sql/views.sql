
SET SQLBLANKLINES ON;

-- =====================================================
-- MEDTRACK HOSPITAL MANAGEMENT SYSTEM
-- STEP 20: SQL VIEWS
-- =====================================================


-- VIEW 1: PATIENT INFORMATION
-- Display complete patient information

CREATE OR REPLACE VIEW vw_patient_information AS
SELECT
    patient_id,
    first_name,
    last_name,
    gender,
    date_of_birth,
    phone,
    email,
    blood_group,
    address,
    patient_status,
    registered_at
FROM patients;


-- VIEW 2: DOCTOR DEPARTMENT INFORMATION
-- Display doctors with their department names

CREATE OR REPLACE VIEW vw_doctor_departments AS
SELECT
    d.doctor_id,
    d.first_name || ' ' || d.last_name AS doctor_name,
    d.specialization,
    dep.dept_name,
    d.phone,
    d.consultation_fee,
    d.availability_status
FROM doctors d
JOIN departments dep
    ON d.dept_id = dep.dept_id;


-- VIEW 3: APPOINTMENT DETAILS
-- Display appointments with patient and doctor names

CREATE OR REPLACE VIEW vw_appointment_details AS
SELECT
    a.appointment_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    d.first_name || ' ' || d.last_name AS doctor_name,
    d.specialization,
    a.appointment_date,
    a.appointment_time,
    a.token_number,
    a.reason,
    a.appointment_status
FROM appointments a
JOIN patients p
    ON a.patient_id = p.patient_id
JOIN doctors d
    ON a.doctor_id = d.doctor_id;


-- VIEW 4: PATIENT MEDICAL HISTORY
-- Display patient visits and diagnoses

CREATE OR REPLACE VIEW vw_patient_medical_history AS
SELECT
    v.visit_id,
    p.patient_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    d.first_name || ' ' || d.last_name AS doctor_name,
    v.visit_date,
    v.symptoms,
    v.diagnosis,
    v.treatment_notes,
    v.follow_up_date
FROM visits v
JOIN patients p
    ON v.patient_id = p.patient_id
JOIN doctors d
    ON v.doctor_id = d.doctor_id;


-- VIEW 5: PRESCRIPTION DETAILS
-- Display patient prescriptions and medicines

CREATE OR REPLACE VIEW vw_prescription_details AS
SELECT
    pr.prescription_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    d.first_name || ' ' || d.last_name AS doctor_name,
    m.medicine_name,
    pi.dosage,
    pi.frequency,
    pi.duration_days,
    pi.quantity,
    pi.instructions AS medicine_instructions,
    pr.prescription_date
FROM prescriptions pr
JOIN patients p
    ON pr.patient_id = p.patient_id
JOIN doctors d
    ON pr.doctor_id = d.doctor_id
JOIN prescription_items pi
    ON pr.prescription_id = pi.prescription_id
JOIN medicines m
    ON pi.medicine_id = m.medicine_id;


-- VIEW 6: MEDICINE STOCK REPORT
-- Display medicines and identify low-stock items

CREATE OR REPLACE VIEW vw_medicine_stock AS
SELECT
    medicine_id,
    medicine_name,
    category,
    manufacturer,
    unit_price,
    stock_quantity,
    reorder_level,
    expiry_date,
    CASE
        WHEN stock_quantity <= reorder_level
        THEN 'LOW STOCK'
        ELSE 'AVAILABLE'
    END AS stock_status
FROM medicines;


-- VIEW 7: BED AVAILABILITY REPORT
-- Display beds with their ward information

CREATE OR REPLACE VIEW vw_bed_availability AS
SELECT
    b.bed_id,
    w.ward_name,
    w.ward_type,
    b.bed_number,
    b.bed_type,
    b.bed_status
FROM beds b
JOIN wards w
    ON b.ward_id = w.ward_id;


-- VIEW 8: PATIENT ADMISSION DETAILS
-- Display admitted patients and their beds

CREATE OR REPLACE VIEW vw_admission_details AS
SELECT
    a.admission_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    w.ward_name,
    b.bed_number,
    a.admission_date,
    a.discharge_date,
    a.admission_reason,
    a.admission_status
FROM admissions a
JOIN patients p
    ON a.patient_id = p.patient_id
JOIN beds b
    ON a.bed_id = b.bed_id
JOIN wards w
    ON b.ward_id = w.ward_id;


-- VIEW 9: PATIENT BILLING REPORT
-- Display invoice information with patient names

CREATE OR REPLACE VIEW vw_patient_billing AS
SELECT
    i.invoice_id,
    p.patient_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    i.invoice_date,
    i.total_amount,
    i.discount_amount,
    i.tax_amount,
    i.net_amount,
    i.invoice_status
FROM invoices i
JOIN patients p
    ON i.patient_id = p.patient_id;


-- VIEW 10: PAYMENT REPORT
-- Display patient payments and invoice information

CREATE OR REPLACE VIEW vw_payment_report AS
SELECT
    py.payment_id,
    i.invoice_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    py.payment_date,
    py.amount_paid,
    py.payment_method,
    py.transaction_reference,
    py.payment_status
FROM payments py
JOIN invoices i
    ON py.invoice_id = i.invoice_id
JOIN patients p
    ON i.patient_id = p.patient_id;


-- =====================================================
-- VERIFY CREATED VIEWS
-- =====================================================

SELECT view_name
FROM user_views
WHERE view_name LIKE 'VW_%'
ORDER BY view_name;


-- =====================================================
-- END OF STEP 20: SQL VIEWS
-- =====================================================
