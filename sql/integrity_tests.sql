
SET SQLBLANKLINES ON;
SET SERVEROUTPUT ON;
SET PAGESIZE 100;
SET LINESIZE 180;

-- =====================================================
-- MEDTRACK HOSPITAL MANAGEMENT SYSTEM
-- STEP 28: CONSTRAINTS AND INTEGRITY TESTING
-- =====================================================


-- =====================================================
-- PART 1: DISPLAY ALL TABLE CONSTRAINTS
-- =====================================================

PROMPT ===== DATABASE CONSTRAINTS =====

SELECT
    table_name,
    constraint_name,
    constraint_type,
    status
FROM user_constraints
WHERE table_name IN
(
    'DEPARTMENTS',
    'DOCTORS',
    'PATIENTS',
    'USERS',
    'APPOINTMENTS',
    'VISITS',
    'MEDICINES',
    'PRESCRIPTIONS',
    'PRESCRIPTION_ITEMS',
    'WARDS',
    'BEDS',
    'ADMISSIONS',
    'INVOICES',
    'INVOICE_ITEMS',
    'PAYMENTS'
)
ORDER BY table_name, constraint_type;


-- =====================================================
-- PART 2: TEST NOT NULL CONSTRAINT
-- Patient first name cannot be NULL
-- =====================================================

PROMPT ===== TEST 1: NOT NULL CONSTRAINT =====

BEGIN

    INSERT INTO patients
    (
        first_name,
        last_name,
        gender,
        phone
    )
    VALUES
    (
        NULL,
        'Test',
        'MALE',
        '03001112222'
    );

    DBMS_OUTPUT.PUT_LINE(
        'Unexpected: Invalid patient was inserted.'
    );

EXCEPTION
    WHEN OTHERS THEN
        DBMS_OUTPUT.PUT_LINE(
            'NOT NULL constraint working: ' || SQLERRM
        );

END;
/


-- =====================================================
-- PART 3: TEST UNIQUE CONSTRAINT
-- Duplicate department name is not allowed
-- =====================================================

PROMPT ===== TEST 2: UNIQUE CONSTRAINT =====

BEGIN

    INSERT INTO departments
    (
        dept_name,
        floor_no
    )
    VALUES
    (
        'Cardiology',
        1
    );

    DBMS_OUTPUT.PUT_LINE(
        'Unexpected: Duplicate department inserted.'
    );

EXCEPTION
    WHEN DUP_VAL_ON_INDEX THEN
        DBMS_OUTPUT.PUT_LINE(
            'UNIQUE constraint working: ' || SQLERRM
        );

    WHEN OTHERS THEN
        DBMS_OUTPUT.PUT_LINE(
            'Insert rejected: ' || SQLERRM
        );

END;
/


-- =====================================================
-- PART 4: TEST CHECK CONSTRAINT
-- Invalid patient gender is not allowed
-- =====================================================

PROMPT ===== TEST 3: CHECK CONSTRAINT =====

BEGIN

    INSERT INTO patients
    (
        first_name,
        last_name,
        gender,
        phone
    )
    VALUES
    (
        'Test',
        'Patient',
        'UNKNOWN',
        '03001112223'
    );

    DBMS_OUTPUT.PUT_LINE(
        'Unexpected: Invalid gender inserted.'
    );

EXCEPTION
    WHEN OTHERS THEN
        DBMS_OUTPUT.PUT_LINE(
            'CHECK constraint working: ' || SQLERRM
        );

END;
/


-- =====================================================
-- PART 5: TEST FOREIGN KEY CONSTRAINT
-- Appointment must reference an existing patient
-- =====================================================

PROMPT ===== TEST 4: FOREIGN KEY CONSTRAINT =====

BEGIN

    INSERT INTO appointments
    (
        patient_id,
        doctor_id,
        appointment_date,
        appointment_time,
        reason
    )
    VALUES
    (
        999999,
        1,
        DATE '2026-11-27',
        '10:00 AM',
        'Foreign key testing'
    );

    DBMS_OUTPUT.PUT_LINE(
        'Unexpected: Invalid appointment inserted.'
    );

EXCEPTION
    WHEN OTHERS THEN
        DBMS_OUTPUT.PUT_LINE(
            'FOREIGN KEY constraint working: ' || SQLERRM
        );

END;
/


-- =====================================================
-- PART 6: TEST MEDICINE STOCK VALIDATION
-- Negative stock is not allowed
-- =====================================================

PROMPT ===== TEST 5: MEDICINE STOCK VALIDATION =====

BEGIN

    UPDATE medicines
    SET stock_quantity = -50
    WHERE medicine_id = 1;

    DBMS_OUTPUT.PUT_LINE(
        'Unexpected: Negative stock accepted.'
    );

EXCEPTION
    WHEN OTHERS THEN
        DBMS_OUTPUT.PUT_LINE(
            'Medicine stock validation working: ' || SQLERRM
        );

END;
/


-- =====================================================
-- PART 7: TEST INVALID PAYMENT AMOUNT
-- Payment amount must be greater than zero
-- =====================================================

PROMPT ===== TEST 6: PAYMENT CHECK CONSTRAINT =====

BEGIN

    INSERT INTO payments
    (
        invoice_id,
        amount_paid,
        payment_method,
        payment_status
    )
    VALUES
    (
        1,
        -100,
        'CASH',
        'COMPLETED'
    );

    DBMS_OUTPUT.PUT_LINE(
        'Unexpected: Negative payment accepted.'
    );

EXCEPTION
    WHEN OTHERS THEN
        DBMS_OUTPUT.PUT_LINE(
            'Payment CHECK constraint working: ' || SQLERRM
        );

END;
/


-- =====================================================
-- PART 8: TEST INVALID PAYMENT METHOD
-- Payment method must be an allowed value
-- =====================================================

PROMPT ===== TEST 7: PAYMENT METHOD VALIDATION =====

BEGIN

    INSERT INTO payments
    (
        invoice_id,
        amount_paid,
        payment_method,
        payment_status
    )
    VALUES
    (
        1,
        100,
        'BITCOIN',
        'COMPLETED'
    );

    DBMS_OUTPUT.PUT_LINE(
        'Unexpected: Invalid payment method accepted.'
    );

EXCEPTION
    WHEN OTHERS THEN
        DBMS_OUTPUT.PUT_LINE(
            'Payment method CHECK constraint working: '
            || SQLERRM
        );

END;
/


-- =====================================================
-- PART 9: DISPLAY CONSTRAINT SUMMARY
-- =====================================================

PROMPT ===== CONSTRAINT TYPE SUMMARY =====

SELECT
    constraint_type,
    CASE constraint_type
        WHEN 'P' THEN 'PRIMARY KEY'
        WHEN 'R' THEN 'FOREIGN KEY'
        WHEN 'U' THEN 'UNIQUE'
        WHEN 'C' THEN 'CHECK OR NOT NULL'
        ELSE 'OTHER'
    END AS constraint_description,
    COUNT(*) AS total_constraints
FROM user_constraints
WHERE table_name IN
(
    'DEPARTMENTS',
    'DOCTORS',
    'PATIENTS',
    'USERS',
    'APPOINTMENTS',
    'VISITS',
    'MEDICINES',
    'PRESCRIPTIONS',
    'PRESCRIPTION_ITEMS',
    'WARDS',
    'BEDS',
    'ADMISSIONS',
    'INVOICES',
    'INVOICE_ITEMS',
    'PAYMENTS'
)
GROUP BY constraint_type
ORDER BY constraint_type;


-- =====================================================
-- END OF STEP 28
-- =====================================================
