
SET SQLBLANKLINES ON;
SET SERVEROUTPUT ON;

-- =====================================================
-- MEDTRACK HOSPITAL MANAGEMENT SYSTEM
-- STEP 25: DATABASE TRANSACTIONS
-- =====================================================


-- =====================================================
-- TRANSACTION 1: COMMIT
-- Save changes permanently
-- =====================================================

PROMPT ===== TRANSACTION 1: COMMIT =====

UPDATE medicines
SET stock_quantity = stock_quantity + 10
WHERE medicine_id = 1;

COMMIT;

SELECT
    medicine_id,
    medicine_name,
    stock_quantity
FROM medicines
WHERE medicine_id = 1;


-- =====================================================
-- TRANSACTION 2: ROLLBACK
-- Undo changes before COMMIT
-- =====================================================

PROMPT ===== TRANSACTION 2: ROLLBACK =====

UPDATE medicines
SET stock_quantity = stock_quantity - 20
WHERE medicine_id = 1;

SELECT
    medicine_id,
    medicine_name,
    stock_quantity
FROM medicines
WHERE medicine_id = 1;

ROLLBACK;

SELECT
    medicine_id,
    medicine_name,
    stock_quantity
FROM medicines
WHERE medicine_id = 1;


-- =====================================================
-- TRANSACTION 3: SAVEPOINT
-- Roll back to a specific point
-- =====================================================

PROMPT ===== TRANSACTION 3: SAVEPOINT =====

UPDATE medicines
SET stock_quantity = stock_quantity + 5
WHERE medicine_id = 1;

SAVEPOINT stock_updated;

UPDATE medicines
SET stock_quantity = stock_quantity + 50
WHERE medicine_id = 1;

SELECT
    medicine_id,
    medicine_name,
    stock_quantity
FROM medicines
WHERE medicine_id = 1;

ROLLBACK TO stock_updated;

SELECT
    medicine_id,
    medicine_name,
    stock_quantity
FROM medicines
WHERE medicine_id = 1;

ROLLBACK;


-- =====================================================
-- TRANSACTION 4: PATIENT REGISTRATION
-- Insert a patient and commit the transaction
-- =====================================================

PROMPT ===== TRANSACTION 4: PATIENT REGISTRATION =====

INSERT INTO patients
(
    first_name,
    last_name,
    gender,
    phone,
    date_of_birth,
    email,
    blood_group,
    address
)
VALUES
(
    'Transaction',
    'Patient',
    'MALE',
    '03009998877',
    DATE '2002-03-15',
    'transaction.patient.demo@gmail.com',
    'O+',
    'Lahore'
);

COMMIT;

SELECT
    patient_id,
    first_name,
    last_name,
    email
FROM patients
WHERE email = 'transaction.patient.demo@gmail.com';


-- =====================================================
-- TRANSACTION 5: ADMISSION WITH SAVEPOINT
-- Insert admission and update bed together
-- =====================================================

PROMPT ===== TRANSACTION 5: PATIENT ADMISSION =====

DECLARE
    v_patient_id patients.patient_id%TYPE;
    v_bed_id beds.bed_id%TYPE;
BEGIN

    SELECT patient_id
    INTO v_patient_id
    FROM patients
    WHERE email = 'transaction.patient.demo@gmail.com';

    SELECT MIN(bed_id)
    INTO v_bed_id
    FROM beds
    WHERE bed_status = 'AVAILABLE';

    IF v_bed_id IS NULL THEN
        RAISE_APPLICATION_ERROR(
            -20020,
            'No available bed found.'
        );
    END IF;

    SAVEPOINT before_admission;

    INSERT INTO admissions
    (
        patient_id,
        bed_id,
        admission_reason,
        admission_status
    )
    VALUES
    (
        v_patient_id,
        v_bed_id,
        'Transaction demonstration',
        'ADMITTED'
    );

    -- The admission trigger automatically
    -- changes the bed status to OCCUPIED.

    DBMS_OUTPUT.PUT_LINE(
        'Admission record created.'
    );

    DBMS_OUTPUT.PUT_LINE(
        'Assigned bed ID: ' || v_bed_id
    );

    COMMIT;

    DBMS_OUTPUT.PUT_LINE(
        'Admission transaction committed.'
    );

EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK;
        DBMS_OUTPUT.PUT_LINE(
            'Admission failed: ' || SQLERRM
        );
END;
/

-- Verify admission and bed status

SELECT
    a.admission_id,
    p.first_name,
    p.last_name,
    b.bed_number,
    b.bed_status,
    a.admission_status
FROM admissions a
JOIN patients p
ON a.patient_id = p.patient_id
JOIN beds b
ON a.bed_id = b.bed_id
WHERE a.admission_reason = 'Transaction demonstration';


-- =====================================================
-- TRANSACTION 6: PAYMENT WITH ROLLBACK
-- Demonstrate an uncommitted payment
-- =====================================================

PROMPT ===== TRANSACTION 6: PAYMENT ROLLBACK =====

DECLARE
    v_invoice_id invoices.invoice_id%TYPE;
BEGIN

    SELECT MIN(invoice_id)
    INTO v_invoice_id
    FROM invoices
    WHERE invoice_status = 'UNPAID';

    IF v_invoice_id IS NULL THEN
        DBMS_OUTPUT.PUT_LINE(
            'No unpaid invoice is available for testing.'
        );
    ELSE

        INSERT INTO payments
        (
            invoice_id,
            amount_paid,
            payment_method,
            payment_status,
            transaction_reference
        )
        VALUES
        (
            v_invoice_id,
            100,
            'CASH',
            'COMPLETED',
            'ROLLBACK-DEMO'
        );

        DBMS_OUTPUT.PUT_LINE(
            'Temporary payment inserted for invoice '
            || v_invoice_id
        );

        ROLLBACK;

        DBMS_OUTPUT.PUT_LINE(
            'Payment rolled back successfully.'
        );

    END IF;

END;
/

-- Verify that the demonstration payment was not saved

SELECT *
FROM payments
WHERE transaction_reference = 'ROLLBACK-DEMO';


-- =====================================================
-- END OF STEP 25
-- =====================================================
