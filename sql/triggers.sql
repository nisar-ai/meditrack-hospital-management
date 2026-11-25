
SET SQLBLANKLINES ON;

-- =====================================================
-- MEDTRACK HOSPITAL MANAGEMENT SYSTEM
-- STEP 23: DATABASE TRIGGERS
-- =====================================================


-- =====================================================
-- TRIGGER 1: CHECK BED AVAILABILITY
-- Prevents admission into an unavailable bed
-- =====================================================

CREATE OR REPLACE TRIGGER trg_admission_bed_check
BEFORE INSERT ON admissions
FOR EACH ROW
DECLARE
    v_bed_status beds.bed_status%TYPE;
BEGIN

    SELECT bed_status
    INTO v_bed_status
    FROM beds
    WHERE bed_id = :NEW.bed_id;

    IF v_bed_status <> 'AVAILABLE' THEN
        RAISE_APPLICATION_ERROR(
            -20010,
            'Cannot admit patient: selected bed is unavailable.'
        );
    END IF;

END;
/

SHOW ERRORS TRIGGER trg_admission_bed_check;


-- =====================================================
-- TRIGGER 2: AUTOMATICALLY OCCUPY BED
-- Changes bed status after a new admission
-- =====================================================

CREATE OR REPLACE TRIGGER trg_admission_bed_update
AFTER INSERT ON admissions
FOR EACH ROW
WHEN (NEW.admission_status = 'ADMITTED')
BEGIN

    UPDATE beds
    SET bed_status = 'OCCUPIED'
    WHERE bed_id = :NEW.bed_id;

END;
/

SHOW ERRORS TRIGGER trg_admission_bed_update;


-- =====================================================
-- TRIGGER 3: RELEASE BED AFTER DISCHARGE
-- Changes bed status to AVAILABLE
-- =====================================================

CREATE OR REPLACE TRIGGER trg_discharge_bed_release
AFTER UPDATE OF admission_status ON admissions
FOR EACH ROW
WHEN (
    OLD.admission_status = 'ADMITTED'
    AND NEW.admission_status = 'DISCHARGED'
)
BEGIN

    UPDATE beds
    SET bed_status = 'AVAILABLE'
    WHERE bed_id = :NEW.bed_id;

END;
/

SHOW ERRORS TRIGGER trg_discharge_bed_release;


-- =====================================================
-- TRIGGER 4: AUTOMATIC INVOICE PAYMENT STATUS
-- Updates invoice status after payment changes
-- =====================================================

CREATE OR REPLACE TRIGGER trg_payment_invoice_status
AFTER INSERT OR UPDATE OR DELETE ON payments
FOR EACH ROW
DECLARE
    v_invoice_id NUMBER;
    v_net_amount NUMBER(12,2);
    v_total_paid NUMBER(12,2);
    v_invoice_status invoices.invoice_status%TYPE;
BEGIN

    IF INSERTING OR UPDATING THEN
        v_invoice_id := :NEW.invoice_id;
    ELSE
        v_invoice_id := :OLD.invoice_id;
    END IF;

    SELECT net_amount, invoice_status
    INTO v_net_amount, v_invoice_status
    FROM invoices
    WHERE invoice_id = v_invoice_id;

    IF v_invoice_status <> 'CANCELLED' THEN

        SELECT NVL(SUM(amount_paid), 0)
        INTO v_total_paid
        FROM payments
        WHERE invoice_id = v_invoice_id
        AND payment_status = 'COMPLETED';

        IF v_total_paid = 0 THEN

            UPDATE invoices
            SET invoice_status = 'UNPAID'
            WHERE invoice_id = v_invoice_id;

        ELSIF v_total_paid >= v_net_amount THEN

            UPDATE invoices
            SET invoice_status = 'PAID'
            WHERE invoice_id = v_invoice_id;

        ELSE

            UPDATE invoices
            SET invoice_status = 'PARTIAL'
            WHERE invoice_id = v_invoice_id;

        END IF;

    END IF;

END;
/

SHOW ERRORS TRIGGER trg_payment_invoice_status;


-- =====================================================
-- TRIGGER 5: PREVENT NEGATIVE MEDICINE STOCK
-- Prevents stock from becoming negative
-- =====================================================

CREATE OR REPLACE TRIGGER trg_medicine_stock_check
BEFORE INSERT OR UPDATE OF stock_quantity ON medicines
FOR EACH ROW
BEGIN

    IF :NEW.stock_quantity < 0 THEN

        RAISE_APPLICATION_ERROR(
            -20011,
            'Medicine stock cannot be negative.'
        );

    END IF;

END;
/

SHOW ERRORS TRIGGER trg_medicine_stock_check;


-- =====================================================
-- VERIFY ALL FIVE TRIGGERS
-- =====================================================

SELECT
    trigger_name,
    triggering_event,
    table_name,
    status
FROM user_triggers
WHERE trigger_name IN
(
    'TRG_ADMISSION_BED_CHECK',
    'TRG_ADMISSION_BED_UPDATE',
    'TRG_DISCHARGE_BED_RELEASE',
    'TRG_PAYMENT_INVOICE_STATUS',
    'TRG_MEDICINE_STOCK_CHECK'
)
ORDER BY trigger_name;


-- =====================================================
-- END OF STEP 23
-- =====================================================
