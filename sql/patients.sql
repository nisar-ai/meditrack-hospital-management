
SET SQLBLANKLINES ON;

-- ==========================================
-- MEDTRACK SAMPLE DATA
-- 3. PATIENTS
-- ==========================================

INSERT INTO patients
(first_name, last_name, date_of_birth, gender, phone,
 email, address, blood_group,
 emergency_contact_name, emergency_contact_phone)
VALUES
(
    'Ali', 'Ahmed', TO_DATE('1995-04-12','YYYY-MM-DD'),
    'MALE', '03001111111',
    'ali.ahmed@gmail.com', 'Multan, Pakistan', 'A+',
    'Ahmed Raza', '03002222221'
);

INSERT INTO patients
(first_name, last_name, date_of_birth, gender, phone,
 email, address, blood_group,
 emergency_contact_name, emergency_contact_phone)
VALUES
(
    'Ayesha', 'Malik', TO_DATE('2000-08-25','YYYY-MM-DD'),
    'FEMALE', '03001111112',
    'ayesha.malik@gmail.com', 'Lahore, Pakistan', 'B+',
    'Sana Malik', '03002222222'
);

INSERT INTO patients
(first_name, last_name, date_of_birth, gender, phone,
 email, address, blood_group,
 emergency_contact_name, emergency_contact_phone)
VALUES
(
    'Usman', 'Khan', TO_DATE('1988-11-05','YYYY-MM-DD'),
    'MALE', '03001111113',
    'usman.khan@gmail.com', 'Mian Channun, Pakistan', 'O+',
    'Khalid Khan', '03002222223'
);

INSERT INTO patients
(first_name, last_name, date_of_birth, gender, phone,
 email, address, blood_group,
 emergency_contact_name, emergency_contact_phone)
VALUES
(
    'Fatima', 'Noor', TO_DATE('1998-02-17','YYYY-MM-DD'),
    'FEMALE', '03001111114',
    'fatima.noor@gmail.com', 'Islamabad, Pakistan', 'AB+',
    'Nadia Noor', '03002222224'
);

INSERT INTO patients
(first_name, last_name, date_of_birth, gender, phone,
 email, address, blood_group,
 emergency_contact_name, emergency_contact_phone)
VALUES
(
    'Hamza', 'Raza', TO_DATE('2010-06-20','YYYY-MM-DD'),
    'MALE', '03001111115',
    'hamza.raza@gmail.com', 'Multan, Pakistan', 'O-',
    'Imran Raza', '03002222225'
);

INSERT INTO patients
(first_name, last_name, date_of_birth, gender, phone,
 email, address, blood_group,
 emergency_contact_name, emergency_contact_phone)
VALUES
(
    'Sara', 'Javed', TO_DATE('1975-09-14','YYYY-MM-DD'),
    'FEMALE', '03001111116',
    'sara.javed@gmail.com', 'Lahore, Pakistan', 'A-',
    'Javed Iqbal', '03002222226'
);

INSERT INTO patients
(first_name, last_name, date_of_birth, gender, phone,
 email, address, blood_group,
 emergency_contact_name, emergency_contact_phone)
VALUES
(
    'Bilal', 'Hussain', TO_DATE('1992-12-30','YYYY-MM-DD'),
    'MALE', '03001111117',
    'bilal.hussain@gmail.com', 'Khanewal, Pakistan', 'B-',
    'Aslam Hussain', '03002222227'
);

INSERT INTO patients
(first_name, last_name, date_of_birth, gender, phone,
 email, address, blood_group,
 emergency_contact_name, emergency_contact_phone)
VALUES
(
    'Zainab', 'Akram', TO_DATE('1985-03-08','YYYY-MM-DD'),
    'FEMALE', '03001111118',
    'zainab.akram@gmail.com', 'Islamabad, Pakistan', 'AB-',
    'Akram Ali', '03002222228'
);

COMMIT;

-- ==========================================
-- VERIFY PATIENT RECORDS
-- ==========================================

SELECT
    patient_id,
    first_name || ' ' || last_name AS patient_name,
    gender,
    date_of_birth,
    blood_group,
    phone,
    patient_status
FROM patients
ORDER BY patient_id;
