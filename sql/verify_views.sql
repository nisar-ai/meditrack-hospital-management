
SET SQLBLANKLINES ON;
SET PAGESIZE 100;
SET LINESIZE 180;

-- =====================================================
-- MEDTRACK HOSPITAL MANAGEMENT SYSTEM
-- STEP 24: VERIFY DATABASE VIEWS
-- =====================================================

-- 1. Check all 10 views

SELECT
    object_name AS view_name,
    status
FROM user_objects
WHERE object_type = 'VIEW'
AND object_name IN
(
    'VW_PATIENT_INFORMATION',
    'VW_DOCTOR_DEPARTMENTS',
    'VW_APPOINTMENT_DETAILS',
    'VW_PATIENT_MEDICAL_HISTORY',
    'VW_PRESCRIPTION_DETAILS',
    'VW_MEDICINE_STOCK',
    'VW_BED_AVAILABILITY',
    'VW_ADMISSION_DETAILS',
    'VW_PATIENT_BILLING',
    'VW_PAYMENT_REPORT'
)
ORDER BY object_name;


-- 2. Patient information

PROMPT ===== PATIENT INFORMATION =====

SELECT *
FROM vw_patient_information;


-- 3. Doctor and department information

PROMPT ===== DOCTORS AND DEPARTMENTS =====

SELECT *
FROM vw_doctor_departments;


-- 4. Appointment details

PROMPT ===== APPOINTMENT DETAILS =====

SELECT *
FROM vw_appointment_details;


-- 5. Patient medical history

PROMPT ===== PATIENT MEDICAL HISTORY =====

SELECT *
FROM vw_patient_medical_history;


-- 6. Prescription details

PROMPT ===== PRESCRIPTION DETAILS =====

SELECT *
FROM vw_prescription_details;


-- 7. Medicine stock report

PROMPT ===== MEDICINE STOCK =====

SELECT *
FROM vw_medicine_stock;


-- 8. Bed availability report

PROMPT ===== BED AVAILABILITY =====

SELECT *
FROM vw_bed_availability;


-- 9. Admission details

PROMPT ===== ADMISSION DETAILS =====

SELECT *
FROM vw_admission_details;


-- 10. Patient billing report

PROMPT ===== PATIENT BILLING =====

SELECT *
FROM vw_patient_billing;


-- 11. Payment report

PROMPT ===== PAYMENT REPORT =====

SELECT *
FROM vw_payment_report;


-- =====================================================
-- ADDITIONAL HOSPITAL REPORTS
-- =====================================================

-- REPORT 1: Total patients

PROMPT ===== TOTAL PATIENTS =====

SELECT COUNT(*) AS total_patients
FROM patients;


-- REPORT 2: Doctor-wise appointments

PROMPT ===== DOCTOR APPOINTMENT REPORT =====

SELECT
    doctor_id,
    COUNT(*) AS total_appointments
FROM appointments
GROUP BY doctor_id
ORDER BY total_appointments DESC;


-- REPORT 3: Available and occupied beds

PROMPT ===== BED STATUS REPORT =====

SELECT
    bed_status,
    COUNT(*) AS total_beds
FROM beds
GROUP BY bed_status;


-- REPORT 4: Low-stock medicines

PROMPT ===== LOW STOCK MEDICINES =====

SELECT
    medicine_name,
    stock_quantity,
    reorder_level
FROM medicines
WHERE stock_quantity <= reorder_level
ORDER BY stock_quantity;


-- REPORT 5: Total revenue collected

PROMPT ===== TOTAL REVENUE =====

SELECT
    NVL(SUM(amount_paid), 0) AS total_revenue
FROM payments
WHERE payment_status = 'COMPLETED';


-- REPORT 6: Outstanding invoice amounts

PROMPT ===== OUTSTANDING INVOICES =====

SELECT
    invoice_id,
    patient_id,
    net_amount,
    invoice_status
FROM invoices
WHERE invoice_status IN ('UNPAID', 'PARTIAL')
ORDER BY invoice_id;


-- REPORT 7: Department-wise doctor count

PROMPT ===== DEPARTMENT DOCTOR REPORT =====

SELECT
    d.dept_name,
    COUNT(doc.doctor_id) AS total_doctors
FROM departments d
LEFT JOIN doctors doc
ON d.dept_id = doc.dept_id
GROUP BY d.dept_name
ORDER BY d.dept_name;


-- =====================================================
-- END OF STEP 24
-- =====================================================
