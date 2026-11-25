
-- MEDTRACK DATABASE
-- TABLE 1: DEPARTMENTS

CREATE TABLE departments
(
    dept_id NUMBER GENERATED ALWAYS AS IDENTITY,
    dept_name VARCHAR2(100) NOT NULL,
    floor_no NUMBER(2) NOT NULL,
    phone VARCHAR2(20),
    location_description VARCHAR2(150),
    active_status VARCHAR2(10) DEFAULT 'ACTIVE' NOT NULL,
    created_at TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL,

    CONSTRAINT pk_departments PRIMARY KEY (dept_id),
    CONSTRAINT uq_dept_name UNIQUE (dept_name),
    CONSTRAINT chk_dept_floor CHECK (floor_no >= 0),
    CONSTRAINT chk_dept_status
        CHECK (active_status IN ('ACTIVE', 'INACTIVE'))
);

-- TABLE 2: DOCTORS

CREATE TABLE doctors
(
    doctor_id NUMBER GENERATED ALWAYS AS IDENTITY,
    dept_id NUMBER NOT NULL,
    first_name VARCHAR2(50) NOT NULL,
    last_name VARCHAR2(50) NOT NULL,
    specialization VARCHAR2(100) NOT NULL,
    gender VARCHAR2(10),
    phone VARCHAR2(20),
    email VARCHAR2(100),
    consultation_fee NUMBER(10,2) DEFAULT 0 NOT NULL,
    years_experience NUMBER(2) DEFAULT 0 NOT NULL,
    availability_status VARCHAR2(15) DEFAULT 'AVAILABLE' NOT NULL,
    hire_date DATE DEFAULT SYSDATE NOT NULL,

    CONSTRAINT pk_doctors PRIMARY KEY (doctor_id),
    CONSTRAINT fk_doctor_department
        FOREIGN KEY (dept_id) REFERENCES departments(dept_id),
    CONSTRAINT uq_doctor_email UNIQUE (email),
    CONSTRAINT chk_doctor_gender
        CHECK (gender IN ('MALE', 'FEMALE', 'OTHER') OR gender IS NULL),
    CONSTRAINT chk_doctor_fee CHECK (consultation_fee >= 0),
    CONSTRAINT chk_doctor_experience CHECK (years_experience >= 0),
    CONSTRAINT chk_doctor_availability
        CHECK (availability_status IN ('AVAILABLE', 'UNAVAILABLE'))
);

-- TABLE 3: PATIENTS

CREATE TABLE patients
(
    patient_id NUMBER GENERATED ALWAYS AS IDENTITY,
    first_name VARCHAR2(50) NOT NULL,
    last_name VARCHAR2(50) NOT NULL,
    date_of_birth DATE,
    gender VARCHAR2(10) NOT NULL,
    phone VARCHAR2(20) NOT NULL,
    email VARCHAR2(100),
    address VARCHAR2(250),
    blood_group VARCHAR2(5),
    emergency_contact_name VARCHAR2(100),
    emergency_contact_phone VARCHAR2(20),
    patient_status VARCHAR2(10) DEFAULT 'ACTIVE' NOT NULL,
    registered_at TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL,

    CONSTRAINT pk_patients PRIMARY KEY (patient_id),
    CONSTRAINT uq_patient_email UNIQUE (email),
    CONSTRAINT chk_patient_gender
        CHECK (gender IN ('MALE', 'FEMALE', 'OTHER')),
    CONSTRAINT chk_patient_blood
        CHECK (
            blood_group IN ('A+', 'A-', 'B+', 'B-',
                            'AB+', 'AB-', 'O+', 'O-')
            OR blood_group IS NULL
        ),
    CONSTRAINT chk_patient_status
        CHECK (patient_status IN ('ACTIVE', 'INACTIVE'))
);

-- TABLE 4: USERS

CREATE TABLE users
(
    user_id NUMBER GENERATED ALWAYS AS IDENTITY,
    username VARCHAR2(50) NOT NULL,
    password_hash VARCHAR2(255) NOT NULL,
    full_name VARCHAR2(100) NOT NULL,
    email VARCHAR2(100),
    role VARCHAR2(20) NOT NULL,
    doctor_id NUMBER,
    is_active CHAR(1) DEFAULT 'Y' NOT NULL,
    created_at TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL,

    CONSTRAINT pk_users PRIMARY KEY (user_id),
    CONSTRAINT uq_username UNIQUE (username),
    CONSTRAINT uq_user_email UNIQUE (email),
    CONSTRAINT uq_user_doctor UNIQUE (doctor_id),
    CONSTRAINT fk_user_doctor
        FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id),
    CONSTRAINT chk_user_role
        CHECK (role IN (
            'ADMIN', 'RECEPTIONIST', 'DOCTOR',
            'PHARMACIST', 'ACCOUNTANT'
        )),
    CONSTRAINT chk_user_active CHECK (is_active IN ('Y', 'N'))
);

-- ==========================================
-- MEDTRACK DATABASE
-- TABLES 5 TO 8
-- ==========================================


-- 5. APPOINTMENTS TABLE

CREATE TABLE appointments
(
    appointment_id NUMBER GENERATED ALWAYS AS IDENTITY,
    patient_id NUMBER NOT NULL,
    doctor_id NUMBER NOT NULL,
    registered_by NUMBER,
    appointment_date DATE NOT NULL,
    appointment_time VARCHAR2(10) NOT NULL,
    token_number NUMBER(5),
    reason VARCHAR2(250),
    appointment_status VARCHAR2(15) DEFAULT 'BOOKED' NOT NULL,
    created_at TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL,

    CONSTRAINT pk_appointments PRIMARY KEY (appointment_id),

    CONSTRAINT fk_appointment_patient
        FOREIGN KEY (patient_id) REFERENCES patients(patient_id),

    CONSTRAINT fk_appointment_doctor
        FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id),

    CONSTRAINT fk_appointment_user
        FOREIGN KEY (registered_by) REFERENCES users(user_id),

    CONSTRAINT chk_appointment_status
        CHECK (appointment_status IN
        ('BOOKED', 'CONFIRMED', 'COMPLETED', 'CANCELLED', 'NO_SHOW')),

    CONSTRAINT chk_appointment_token
        CHECK (token_number IS NULL OR token_number > 0)
);


-- 6. VISITS TABLE

CREATE TABLE visits
(
    visit_id NUMBER GENERATED ALWAYS AS IDENTITY,
    appointment_id NUMBER NOT NULL,
    patient_id NUMBER NOT NULL,
    doctor_id NUMBER NOT NULL,
    visit_date DATE DEFAULT SYSDATE NOT NULL,
    symptoms VARCHAR2(500),
    diagnosis VARCHAR2(500),
    treatment_notes VARCHAR2(1000),
    follow_up_date DATE,
    created_at TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL,

    CONSTRAINT pk_visits PRIMARY KEY (visit_id),

    CONSTRAINT fk_visit_appointment
        FOREIGN KEY (appointment_id)
        REFERENCES appointments(appointment_id),

    CONSTRAINT fk_visit_patient
        FOREIGN KEY (patient_id) REFERENCES patients(patient_id),

    CONSTRAINT fk_visit_doctor
        FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id),

    CONSTRAINT uq_visit_appointment UNIQUE (appointment_id)
);


-- 7. MEDICINES TABLE

CREATE TABLE medicines
(
    medicine_id NUMBER GENERATED ALWAYS AS IDENTITY,
    medicine_name VARCHAR2(100) NOT NULL,
    category VARCHAR2(50),
    manufacturer VARCHAR2(100),
    unit_price NUMBER(10,2) NOT NULL,
    stock_quantity NUMBER(8) DEFAULT 0 NOT NULL,
    reorder_level NUMBER(8) DEFAULT 10 NOT NULL,
    expiry_date DATE,
    medicine_status VARCHAR2(10) DEFAULT 'ACTIVE' NOT NULL,
    created_at TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL,

    CONSTRAINT pk_medicines PRIMARY KEY (medicine_id),

    CONSTRAINT chk_medicine_price CHECK (unit_price >= 0),

    CONSTRAINT chk_medicine_stock CHECK (stock_quantity >= 0),

    CONSTRAINT chk_medicine_reorder CHECK (reorder_level >= 0),

    CONSTRAINT chk_medicine_status
        CHECK (medicine_status IN ('ACTIVE', 'INACTIVE'))
);


-- 8. PRESCRIPTIONS TABLE

CREATE TABLE prescriptions
(
    prescription_id NUMBER GENERATED ALWAYS AS IDENTITY,
    visit_id NUMBER NOT NULL,
    patient_id NUMBER NOT NULL,
    doctor_id NUMBER NOT NULL,
    prescription_date DATE DEFAULT SYSDATE NOT NULL,
    instructions VARCHAR2(1000),
    created_at TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL,

    CONSTRAINT pk_prescriptions PRIMARY KEY (prescription_id),

    CONSTRAINT fk_prescription_visit
        FOREIGN KEY (visit_id) REFERENCES visits(visit_id),

    CONSTRAINT fk_prescription_patient
        FOREIGN KEY (patient_id) REFERENCES patients(patient_id),

    CONSTRAINT fk_prescription_doctor
        FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id)
);


-- END OF TABLES 5 TO 8

-- ==========================================
-- MEDTRACK DATABASE
-- TABLES 9 TO 12
-- ==========================================


-- 9. PRESCRIPTION_ITEMS TABLE

CREATE TABLE prescription_items
(
    item_id NUMBER GENERATED ALWAYS AS IDENTITY,
    prescription_id NUMBER NOT NULL,
    medicine_id NUMBER NOT NULL,
    dosage VARCHAR2(100) NOT NULL,
    frequency VARCHAR2(100) NOT NULL,
    duration_days NUMBER(3) NOT NULL,
    quantity NUMBER(6) NOT NULL,
    instructions VARCHAR2(500),

    CONSTRAINT pk_prescription_items PRIMARY KEY (item_id),

    CONSTRAINT fk_item_prescription
        FOREIGN KEY (prescription_id)
        REFERENCES prescriptions(prescription_id),

    CONSTRAINT fk_item_medicine
        FOREIGN KEY (medicine_id)
        REFERENCES medicines(medicine_id),

    CONSTRAINT chk_item_duration
        CHECK (duration_days > 0),

    CONSTRAINT chk_item_quantity
        CHECK (quantity > 0)
);


-- 10. WARDS TABLE

CREATE TABLE wards
(
    ward_id NUMBER GENERATED ALWAYS AS IDENTITY,
    ward_name VARCHAR2(100) NOT NULL,
    ward_type VARCHAR2(50) NOT NULL,
    floor_no NUMBER(2) NOT NULL,
    total_beds NUMBER(4) DEFAULT 0 NOT NULL,
    ward_status VARCHAR2(10) DEFAULT 'ACTIVE' NOT NULL,

    CONSTRAINT pk_wards PRIMARY KEY (ward_id),

    CONSTRAINT uq_ward_name UNIQUE (ward_name),

    CONSTRAINT chk_ward_floor
        CHECK (floor_no >= 0),

    CONSTRAINT chk_ward_beds
        CHECK (total_beds >= 0),

    CONSTRAINT chk_ward_status
        CHECK (ward_status IN ('ACTIVE', 'INACTIVE'))
);


-- 11. BEDS TABLE

CREATE TABLE beds
(
    bed_id NUMBER GENERATED ALWAYS AS IDENTITY,
    ward_id NUMBER NOT NULL,
    bed_number VARCHAR2(20) NOT NULL,
    bed_type VARCHAR2(50),
    bed_status VARCHAR2(15) DEFAULT 'AVAILABLE' NOT NULL,

    CONSTRAINT pk_beds PRIMARY KEY (bed_id),

    CONSTRAINT fk_bed_ward
        FOREIGN KEY (ward_id) REFERENCES wards(ward_id),

    CONSTRAINT uq_ward_bed
        UNIQUE (ward_id, bed_number),

    CONSTRAINT chk_bed_status
        CHECK (bed_status IN
        ('AVAILABLE', 'OCCUPIED', 'MAINTENANCE'))
);


-- 12. ADMISSIONS TABLE

CREATE TABLE admissions
(
    admission_id NUMBER GENERATED ALWAYS AS IDENTITY,
    patient_id NUMBER NOT NULL,
    bed_id NUMBER NOT NULL,
    admitted_by NUMBER,
    admission_date DATE DEFAULT SYSDATE NOT NULL,
    discharge_date DATE,
    admission_reason VARCHAR2(500),
    admission_status VARCHAR2(15) DEFAULT 'ADMITTED' NOT NULL,
    discharge_notes VARCHAR2(1000),

    CONSTRAINT pk_admissions PRIMARY KEY (admission_id),

    CONSTRAINT fk_admission_patient
        FOREIGN KEY (patient_id) REFERENCES patients(patient_id),

    CONSTRAINT fk_admission_bed
        FOREIGN KEY (bed_id) REFERENCES beds(bed_id),

    CONSTRAINT fk_admission_user
        FOREIGN KEY (admitted_by) REFERENCES users(user_id),

    CONSTRAINT chk_admission_status
        CHECK (admission_status IN
        ('ADMITTED', 'DISCHARGED', 'CANCELLED')),

    CONSTRAINT chk_discharge_date
        CHECK (discharge_date IS NULL OR discharge_date >= admission_date)
);


-- END OF TABLES 9 TO 12

-- ==========================================
-- MEDTRACK DATABASE
-- TABLES 13 TO 15
-- ==========================================


-- 13. INVOICES TABLE

CREATE TABLE invoices
(
    invoice_id NUMBER GENERATED ALWAYS AS IDENTITY,
    patient_id NUMBER NOT NULL,
    visit_id NUMBER,
    admission_id NUMBER,
    invoice_date DATE DEFAULT SYSDATE NOT NULL,
    total_amount NUMBER(12,2) DEFAULT 0 NOT NULL,
    discount_amount NUMBER(12,2) DEFAULT 0 NOT NULL,
    tax_amount NUMBER(12,2) DEFAULT 0 NOT NULL,
    net_amount NUMBER(12,2) DEFAULT 0 NOT NULL,
    invoice_status VARCHAR2(15) DEFAULT 'UNPAID' NOT NULL,

    CONSTRAINT pk_invoices PRIMARY KEY (invoice_id),

    CONSTRAINT fk_invoice_patient
        FOREIGN KEY (patient_id) REFERENCES patients(patient_id),

    CONSTRAINT fk_invoice_visit
        FOREIGN KEY (visit_id) REFERENCES visits(visit_id),

    CONSTRAINT fk_invoice_admission
        FOREIGN KEY (admission_id) REFERENCES admissions(admission_id),

    CONSTRAINT chk_invoice_total CHECK (total_amount >= 0),

    CONSTRAINT chk_invoice_discount CHECK (discount_amount >= 0),

    CONSTRAINT chk_invoice_tax CHECK (tax_amount >= 0),

    CONSTRAINT chk_invoice_net CHECK (net_amount >= 0),

    CONSTRAINT chk_invoice_status
        CHECK (invoice_status IN
        ('UNPAID', 'PARTIAL', 'PAID', 'CANCELLED'))
);


-- 14. INVOICE_ITEMS TABLE

CREATE TABLE invoice_items
(
    invoice_item_id NUMBER GENERATED ALWAYS AS IDENTITY,
    invoice_id NUMBER NOT NULL,
    item_description VARCHAR2(200) NOT NULL,
    item_type VARCHAR2(30) NOT NULL,
    quantity NUMBER(8) DEFAULT 1 NOT NULL,
    unit_price NUMBER(10,2) NOT NULL,
    subtotal NUMBER(12,2) NOT NULL,

    CONSTRAINT pk_invoice_items PRIMARY KEY (invoice_item_id),

    CONSTRAINT fk_invoice_item_invoice
        FOREIGN KEY (invoice_id) REFERENCES invoices(invoice_id),

    CONSTRAINT chk_invoice_item_type
        CHECK (item_type IN
        ('CONSULTATION', 'MEDICINE', 'BED', 'LAB_TEST', 'OTHER')),

    CONSTRAINT chk_invoice_item_quantity CHECK (quantity > 0),

    CONSTRAINT chk_invoice_item_price CHECK (unit_price >= 0),

    CONSTRAINT chk_invoice_item_subtotal CHECK (subtotal >= 0)
);


-- 15. PAYMENTS TABLE

CREATE TABLE payments
(
    payment_id NUMBER GENERATED ALWAYS AS IDENTITY,
    invoice_id NUMBER NOT NULL,
    payment_date TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL,
    amount_paid NUMBER(12,2) NOT NULL,
    payment_method VARCHAR2(20) NOT NULL,
    transaction_reference VARCHAR2(100),
    payment_status VARCHAR2(15) DEFAULT 'COMPLETED' NOT NULL,

    CONSTRAINT pk_payments PRIMARY KEY (payment_id),

    CONSTRAINT fk_payment_invoice
        FOREIGN KEY (invoice_id) REFERENCES invoices(invoice_id),

    CONSTRAINT chk_payment_amount CHECK (amount_paid > 0),

    CONSTRAINT chk_payment_method
        CHECK (payment_method IN
        ('CASH', 'CARD', 'BANK_TRANSFER', 'ONLINE')),

    CONSTRAINT chk_payment_status
        CHECK (payment_status IN
        ('COMPLETED', 'PENDING', 'FAILED', 'REFUNDED'))
);


-- ==========================================
-- END OF ALL 15 MEDTRACK TABLES
-- ==========================================
