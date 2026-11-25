
SET SQLBLANKLINES ON;
SET PAGESIZE 100;
SET LINESIZE 180;

-- =====================================================
-- MEDTRACK HOSPITAL MANAGEMENT SYSTEM
-- STEP 26: SEQUENCES AND INDEXES
-- =====================================================


-- =====================================================
-- PART 1: CREATE SEQUENCES
-- =====================================================

-- Sequence 1: Appointment token sequence

CREATE SEQUENCE seq_appointment_token
START WITH 100
INCREMENT BY 1
NOCACHE
NOCYCLE;

-- Sequence 2: Hospital reference sequence

CREATE SEQUENCE seq_hospital_reference
START WITH 1000
INCREMENT BY 1
NOCACHE
NOCYCLE;


-- =====================================================
-- PART 2: TEST SEQUENCES
-- =====================================================

PROMPT ===== APPOINTMENT TOKEN SEQUENCE =====

SELECT seq_appointment_token.NEXTVAL
AS generated_token
FROM dual;

SELECT seq_appointment_token.NEXTVAL
AS generated_token
FROM dual;


PROMPT ===== HOSPITAL REFERENCE SEQUENCE =====

SELECT seq_hospital_reference.NEXTVAL
AS hospital_reference
FROM dual;

SELECT seq_hospital_reference.NEXTVAL
AS hospital_reference
FROM dual;


-- =====================================================
-- PART 3: CREATE INDEXES
-- =====================================================

-- Index 1: Patient phone

CREATE INDEX idx_patients_phone
ON patients(phone);


-- Index 2: Patient name

CREATE INDEX idx_patients_name
ON patients(first_name, last_name);


-- Index 3: Doctor department

CREATE INDEX idx_doctors_department
ON doctors(dept_id);


-- Index 4: Appointment date

CREATE INDEX idx_appointments_date
ON appointments(appointment_date);


-- Index 5: Appointment doctor and date

CREATE INDEX idx_appointments_doctor_date
ON appointments(doctor_id, appointment_date);


-- Index 6: Visit patient

CREATE INDEX idx_visits_patient
ON visits(patient_id);


-- Index 7: Medicine name

CREATE INDEX idx_medicines_name
ON medicines(medicine_name);


-- Index 8: Admission patient

CREATE INDEX idx_admissions_patient
ON admissions(patient_id);


-- Index 9: Invoice patient

CREATE INDEX idx_invoices_patient
ON invoices(patient_id);


-- Index 10: Payment invoice

CREATE INDEX idx_payments_invoice
ON payments(invoice_id);


-- =====================================================
-- PART 4: TEST INDEXED SEARCHES
-- =====================================================

PROMPT ===== SEARCH PATIENT BY PHONE =====

SELECT *
FROM patients
WHERE phone = '03001234567';


PROMPT ===== SEARCH DOCTOR BY DEPARTMENT =====

SELECT *
FROM doctors
WHERE dept_id = 1;


PROMPT ===== SEARCH APPOINTMENTS BY DATE =====

SELECT *
FROM appointments
WHERE appointment_date >= DATE '2026-11-24'
AND appointment_date < DATE '2026-11-25';


PROMPT ===== SEARCH MEDICINE BY NAME =====

SELECT *
FROM medicines
WHERE medicine_name = 'Paracetamol';


-- =====================================================
-- PART 5: DISPLAY CREATED INDEXES
-- =====================================================

PROMPT ===== CREATED INDEXES =====

SELECT
    index_name,
    table_name,
    uniqueness,
    status
FROM user_indexes
WHERE index_name LIKE 'IDX_%'
ORDER BY table_name, index_name;


-- =====================================================
-- PART 6: DISPLAY INDEX COLUMNS
-- =====================================================

PROMPT ===== INDEX COLUMN DETAILS =====

SELECT
    index_name,
    table_name,
    column_name,
    column_position
FROM user_ind_columns
WHERE index_name LIKE 'IDX_%'
ORDER BY index_name, column_position;


-- =====================================================
-- PART 7: DISPLAY CREATED SEQUENCES
-- =====================================================

PROMPT ===== CREATED SEQUENCES =====

SELECT
    sequence_name,
    increment_by,
    min_value,
    max_value,
    cycle_flag,
    cache_size
FROM user_sequences
WHERE sequence_name IN
(
    'SEQ_APPOINTMENT_TOKEN',
    'SEQ_HOSPITAL_REFERENCE'
)
ORDER BY sequence_name;


-- =====================================================
-- END OF STEP 26
-- =====================================================
