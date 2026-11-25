
SET SQLBLANKLINES ON;

-- ==========================================
-- MEDTRACK SAMPLE DATA
-- 4. USERS
-- ==========================================

-- ADMIN
INSERT INTO users
(username, password_hash, full_name, email, role)
VALUES
('admin', 'DEMO_HASH_ADMIN', 'System Administrator',
 'admin@medtrack.demo', 'ADMIN');

-- RECEPTIONIST
INSERT INTO users
(username, password_hash, full_name, email, role)
VALUES
('reception1', 'DEMO_HASH_RECEPTION', 'Ali Receptionist',
 'reception@medtrack.demo', 'RECEPTIONIST');

-- DOCTOR
INSERT INTO users
(username, password_hash, full_name, email, role, doctor_id)
VALUES
(
    'doctor1',
    'DEMO_HASH_DOCTOR',
    'Dr. Ayesha Khan',
    'doctor@medtrack.demo',
    'DOCTOR',
    (SELECT doctor_id FROM doctors
     WHERE email = 'ayesha.khan@medtrack.demo')
);

-- PHARMACIST
INSERT INTO users
(username, password_hash, full_name, email, role)
VALUES
('pharmacist1', 'DEMO_HASH_PHARMACIST', 'Usman Pharmacist',
 'pharmacist@medtrack.demo', 'PHARMACIST');

-- ACCOUNTANT
INSERT INTO users
(username, password_hash, full_name, email, role)
VALUES
('accountant1', 'DEMO_HASH_ACCOUNTANT', 'Sara Accountant',
 'accountant@medtrack.demo', 'ACCOUNTANT');

COMMIT;

-- ==========================================
-- VERIFY USER RECORDS
-- ==========================================

SELECT
    user_id,
    username,
    full_name,
    role,
    doctor_id,
    is_active
FROM users
ORDER BY user_id;
