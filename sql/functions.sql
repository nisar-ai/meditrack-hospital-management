
SET SQLBLANKLINES ON;
SET SERVEROUTPUT ON;

-- =====================================================
-- MEDTRACK HOSPITAL MANAGEMENT SYSTEM
-- STEP 27: PL/SQL FUNCTIONS AND PACKAGES
-- =====================================================


-- =====================================================
-- PART 1: CREATE PACKAGE SPECIFICATION
-- =====================================================

CREATE OR REPLACE PACKAGE pkg_medtrack_reports
AS

    -- Function 1: Calculate patient age
    FUNCTION get_patient_age
    (
        p_date_of_birth DATE
    )
    RETURN NUMBER;


    -- Function 2: Calculate invoice balance
    FUNCTION get_invoice_balance
    (
        p_invoice_id NUMBER
    )
    RETURN NUMBER;


    -- Function 3: Count doctor's appointments
    FUNCTION get_doctor_appointment_count
    (
        p_doctor_id NUMBER,
        p_appointment_date DATE
    )
    RETURN NUMBER;


    -- Function 4: Check medicine stock
    FUNCTION get_medicine_stock_status
    (
        p_medicine_id NUMBER
    )
    RETURN VARCHAR2;

END pkg_medtrack_reports;
/

SHOW ERRORS PACKAGE pkg_medtrack_reports;


-- =====================================================
-- PART 2: CREATE PACKAGE BODY
-- =====================================================

CREATE OR REPLACE PACKAGE BODY pkg_medtrack_reports
AS

    -- -------------------------------------------------
    -- FUNCTION 1: PATIENT AGE
    -- -------------------------------------------------

    FUNCTION get_patient_age
    (
        p_date_of_birth DATE
    )
    RETURN NUMBER
    IS
        v_age NUMBER;
    BEGIN

        IF p_date_of_birth IS NULL THEN
            RETURN NULL;
        END IF;

        IF p_date_of_birth > TRUNC(SYSDATE) THEN
            RAISE_APPLICATION_ERROR(
                -20030,
                'Date of birth cannot be in the future.'
            );
        END IF;

        v_age := TRUNC(
            MONTHS_BETWEEN(TRUNC(SYSDATE), p_date_of_birth) / 12
        );

        RETURN v_age;

    END get_patient_age;


    -- -------------------------------------------------
    -- FUNCTION 2: INVOICE BALANCE
    -- -------------------------------------------------

    FUNCTION get_invoice_balance
    (
        p_invoice_id NUMBER
    )
    RETURN NUMBER
    IS
        v_net_amount NUMBER(12,2);
        v_total_paid NUMBER(12,2);
        v_balance NUMBER(12,2);
    BEGIN

        SELECT net_amount
        INTO v_net_amount
        FROM invoices
        WHERE invoice_id = p_invoice_id;

        SELECT NVL(SUM(amount_paid), 0)
        INTO v_total_paid
        FROM payments
        WHERE invoice_id = p_invoice_id
        AND payment_status = 'COMPLETED';

        v_balance := v_net_amount - v_total_paid;

        RETURN GREATEST(v_balance, 0);

    END get_invoice_balance;


    -- -------------------------------------------------
    -- FUNCTION 3: DOCTOR APPOINTMENT COUNT
    -- -------------------------------------------------

    FUNCTION get_doctor_appointment_count
    (
        p_doctor_id NUMBER,
        p_appointment_date DATE
    )
    RETURN NUMBER
    IS
        v_count NUMBER;
    BEGIN

        SELECT COUNT(*)
        INTO v_count
        FROM appointments
        WHERE doctor_id = p_doctor_id
        AND appointment_date >= TRUNC(p_appointment_date)
        AND appointment_date < TRUNC(p_appointment_date) + 1
        AND appointment_status <> 'CANCELLED';

        RETURN v_count;

    END get_doctor_appointment_count;


    -- -------------------------------------------------
    -- FUNCTION 4: MEDICINE STOCK STATUS
    -- -------------------------------------------------

    FUNCTION get_medicine_stock_status
    (
        p_medicine_id NUMBER
    )
    RETURN VARCHAR2
    IS
        v_stock NUMBER;
        v_reorder_level NUMBER;
        v_status VARCHAR2(30);
    BEGIN

        SELECT stock_quantity, reorder_level
        INTO v_stock, v_reorder_level
        FROM medicines
        WHERE medicine_id = p_medicine_id;

        IF v_stock = 0 THEN

            v_status := 'OUT OF STOCK';

        ELSIF v_stock <= v_reorder_level THEN

            v_status := 'LOW STOCK';

        ELSE

            v_status := 'STOCK AVAILABLE';

        END IF;

        RETURN v_status;

    END get_medicine_stock_status;


END pkg_medtrack_reports;
/

SHOW ERRORS PACKAGE BODY pkg_medtrack_reports;


-- =====================================================
-- PART 3: VERIFY PACKAGE
-- =====================================================

PROMPT ===== PACKAGE STATUS =====

SELECT
    object_name,
    object_type,
    status
FROM user_objects
WHERE object_name = 'PKG_MEDTRACK_REPORTS'
ORDER BY object_type;


-- =====================================================
-- PART 4: VERIFY PACKAGE FUNCTIONS
-- =====================================================

PROMPT ===== PACKAGE FUNCTION DETAILS =====

SELECT
    object_name,
    procedure_name
FROM user_procedures
WHERE object_name = 'PKG_MEDTRACK_REPORTS'
ORDER BY procedure_name;


-- =====================================================
-- END OF STEP 27
-- =====================================================
