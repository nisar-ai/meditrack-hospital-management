
SET SQLBLANKLINES ON;
SET SERVEROUTPUT ON;

-- =====================================================
-- MEDTRACK HOSPITAL MANAGEMENT SYSTEM
-- STEP 22: STORED PROCEDURES
-- =====================================================


-- =====================================================
-- PROCEDURE 1: REGISTER PATIENT
-- Register a new patient in the hospital
-- =====================================================

CREATE OR REPLACE PROCEDURE register_patient
(
    p_first_name IN patients.first_name%TYPE,
    p_last_name  IN patients.last_name%TYPE,
    p_gender     IN patients.gender%TYPE,
    p_phone      IN patients.phone%TYPE,
    p_dob        IN patients.date_of_birth%TYPE DEFAULT NULL,
    p_email      IN patients.email%TYPE DEFAULT NULL,
    p_blood_group IN patients.blood_group%TYPE DEFAULT NULL,
    p_address    IN patients.address%TYPE DEFAULT NULL
)
AS
BEGIN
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
        p_first_name,
        p_last_name,
        p_gender,
        p_phone,
        p_dob,
        p_email,
        p_blood_group,
        p_address
    );

    DBMS_OUTPUT.PUT_LINE('Patient registered successfully.');
END;
/

SHOW ERRORS PROCEDURE register_patient;


-- =====================================================
-- PROCEDURE 2: BOOK APPOINTMENT
-- Book an appointment with a doctor
-- Automatically generates a daily doctor token
-- =====================================================

CREATE OR REPLACE PROCEDURE book_appointment
(
    p_patient_id IN appointments.patient_id%TYPE,
    p_doctor_id IN appointments.doctor_id%TYPE,
    p_appointment_date IN appointments.appointment_date%TYPE,
    p_appointment_time IN appointments.appointment_time%TYPE,
    p_reason IN appointments.reason%TYPE,
    p_registered_by IN appointments.registered_by%TYPE DEFAULT NULL
)
AS
    v_token NUMBER;
    v_doctor_status doctors.availability_status%TYPE;
BEGIN

    SELECT availability_status
    INTO v_doctor_status
    FROM doctors
    WHERE doctor_id = p_doctor_id;

    IF v_doctor_status <> 'AVAILABLE' THEN
        RAISE_APPLICATION_ERROR(
            -20001,
            'Doctor is currently unavailable.'
        );
    END IF;

    SELECT NVL(MAX(token_number), 0) + 1
    INTO v_token
    FROM appointments
    WHERE doctor_id = p_doctor_id
    AND appointment_date >= TRUNC(p_appointment_date)
    AND appointment_date < TRUNC(p_appointment_date) + 1;

    INSERT INTO appointments
    (
        patient_id,
        doctor_id,
        registered_by,
        appointment_date,
        appointment_time,
        token_number,
        reason
    )
    VALUES
    (
        p_patient_id,
        p_doctor_id,
        p_registered_by,
        p_appointment_date,
        p_appointment_time,
        v_token,
        p_reason
    );

    DBMS_OUTPUT.PUT_LINE(
        'Appointment booked successfully.'
    );

    DBMS_OUTPUT.PUT_LINE(
        'Generated token number: ' || v_token
    );

END;
/

SHOW ERRORS PROCEDURE book_appointment;


-- =====================================================
-- PROCEDURE 3: ADMIT PATIENT
-- Assign an available bed to a patient
-- Automatically changes bed status to OCCUPIED
-- =====================================================

CREATE OR REPLACE PROCEDURE admit_patient
(
    p_patient_id IN admissions.patient_id%TYPE,
    p_bed_id IN admissions.bed_id%TYPE,
    p_reason IN admissions.admission_reason%TYPE,
    p_admitted_by IN admissions.admitted_by%TYPE DEFAULT NULL
)
AS
    v_bed_status beds.bed_status%TYPE;
BEGIN

    SELECT bed_status
    INTO v_bed_status
    FROM beds
    WHERE bed_id = p_bed_id
    FOR UPDATE;

    IF v_bed_status <> 'AVAILABLE' THEN
        RAISE_APPLICATION_ERROR(
            -20002,
            'Selected bed is not available.'
        );
    END IF;

    INSERT INTO admissions
    (
        patient_id,
        bed_id,
        admitted_by,
        admission_reason,
        admission_status
    )
    VALUES
    (
        p_patient_id,
        p_bed_id,
        p_admitted_by,
        p_reason,
        'ADMITTED'
    );

    UPDATE beds
    SET bed_status = 'OCCUPIED'
    WHERE bed_id = p_bed_id;

    DBMS_OUTPUT.PUT_LINE(
        'Patient admitted successfully.'
    );

    DBMS_OUTPUT.PUT_LINE(
        'Bed status updated to OCCUPIED.'
    );

END;
/

SHOW ERRORS PROCEDURE admit_patient;


-- =====================================================
-- PROCEDURE 4: GENERATE INVOICE
-- Generate a new invoice for a patient
-- Automatically calculates the net amount
-- =====================================================

CREATE OR REPLACE PROCEDURE generate_invoice
(
    p_patient_id IN invoices.patient_id%TYPE,
    p_total_amount IN invoices.total_amount%TYPE,
    p_discount_amount IN invoices.discount_amount%TYPE,
    p_tax_amount IN invoices.tax_amount%TYPE,
    p_visit_id IN invoices.visit_id%TYPE DEFAULT NULL,
    p_admission_id IN invoices.admission_id%TYPE DEFAULT NULL,
    p_invoice_id OUT invoices.invoice_id%TYPE
)
AS
    v_net_amount NUMBER(12,2);
BEGIN

    v_net_amount :=
        p_total_amount - p_discount_amount + p_tax_amount;

    IF v_net_amount < 0 THEN
        RAISE_APPLICATION_ERROR(
            -20003,
            'Invoice net amount cannot be negative.'
        );
    END IF;

    INSERT INTO invoices
    (
        patient_id,
        visit_id,
        admission_id,
        total_amount,
        discount_amount,
        tax_amount,
        net_amount,
        invoice_status
    )
    VALUES
    (
        p_patient_id,
        p_visit_id,
        p_admission_id,
        p_total_amount,
        p_discount_amount,
        p_tax_amount,
        v_net_amount,
        'UNPAID'
    )
    RETURNING invoice_id INTO p_invoice_id;

    DBMS_OUTPUT.PUT_LINE(
        'Invoice generated successfully.'
    );

    DBMS_OUTPUT.PUT_LINE(
        'Invoice ID: ' || p_invoice_id
    );

    DBMS_OUTPUT.PUT_LINE(
        'Net amount: Rs. ' || v_net_amount
    );

END;
/

SHOW ERRORS PROCEDURE generate_invoice;


-- =====================================================
-- PROCEDURE 5: RECORD PAYMENT
-- Record a completed payment
-- Automatically updates invoice payment status
-- =====================================================

CREATE OR REPLACE PROCEDURE record_payment
(
    p_invoice_id IN payments.invoice_id%TYPE,
    p_amount_paid IN payments.amount_paid%TYPE,
    p_payment_method IN payments.payment_method%TYPE,
    p_transaction_reference IN payments.transaction_reference%TYPE DEFAULT NULL
)
AS
    v_net_amount invoices.net_amount%TYPE;
    v_total_paid NUMBER(12,2);
BEGIN

    SELECT net_amount
    INTO v_net_amount
    FROM invoices
    WHERE invoice_id = p_invoice_id
    FOR UPDATE;

    INSERT INTO payments
    (
        invoice_id,
        amount_paid,
        payment_method,
        transaction_reference,
        payment_status
    )
    VALUES
    (
        p_invoice_id,
        p_amount_paid,
        p_payment_method,
        p_transaction_reference,
        'COMPLETED'
    );

    SELECT NVL(SUM(amount_paid), 0)
    INTO v_total_paid
    FROM payments
    WHERE invoice_id = p_invoice_id
    AND payment_status = 'COMPLETED';

    IF v_total_paid >= v_net_amount THEN

        UPDATE invoices
        SET invoice_status = 'PAID'
        WHERE invoice_id = p_invoice_id;

    ELSE

        UPDATE invoices
        SET invoice_status = 'PARTIAL'
        WHERE invoice_id = p_invoice_id;

    END IF;

    DBMS_OUTPUT.PUT_LINE(
        'Payment recorded successfully.'
    );

    DBMS_OUTPUT.PUT_LINE(
        'Total paid: Rs. ' || v_total_paid
    );

END;
/

SHOW ERRORS PROCEDURE record_payment;


-- =====================================================
-- VERIFY ALL CREATED PROCEDURES
-- =====================================================

SELECT
    object_name,
    object_type,
    status
FROM user_objects
WHERE object_type = 'PROCEDURE'
AND object_name IN
(
    'REGISTER_PATIENT',
    'BOOK_APPOINTMENT',
    'ADMIT_PATIENT',
    'GENERATE_INVOICE',
    'RECORD_PAYMENT'
)
ORDER BY object_name;


-- =====================================================
-- END OF STEP 22
-- =====================================================
