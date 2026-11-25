
SET SQLBLANKLINES ON;

-- ==========================================
-- MEDTRACK SAMPLE DATA
-- 5. APPOINTMENTS
-- ==========================================

-- Appointment 1: Ali Ahmed with Dr. Ayesha Khan
INSERT INTO appointments
(patient_id, doctor_id, registered_by, appointment_date,
 appointment_time, token_number, reason, appointment_status)
VALUES
(
    (SELECT patient_id FROM patients WHERE email = 'ali.ahmed@gmail.com'),
    (SELECT doctor_id FROM doctors WHERE email = 'ayesha.khan@medtrack.demo'),
    (SELECT user_id FROM users WHERE username = 'reception1'),
    DATE '2026-11-24', '09:00 AM', 1,
    'Chest pain and discomfort', 'CONFIRMED'
);

-- Appointment 2: Ayesha Malik with Dr. Hamza Ali
INSERT INTO appointments
(patient_id, doctor_id, registered_by, appointment_date,
 appointment_time, token_number, reason, appointment_status)
VALUES
(
    (SELECT patient_id FROM patients WHERE email = 'ayesha.malik@gmail.com'),
    (SELECT doctor_id FROM doctors WHERE email = 'hamza.ali@medtrack.demo'),
    (SELECT user_id FROM users WHERE username = 'reception1'),
    DATE '2026-11-24', '09:30 AM', 2,
    'Frequent headaches', 'BOOKED'
);

-- Appointment 3: Usman Khan with Dr. Sara Ahmed
INSERT INTO appointments
(patient_id, doctor_id, registered_by, appointment_date,
 appointment_time, token_number, reason, appointment_status)
VALUES
(
    (SELECT patient_id FROM patients WHERE email = 'usman.khan@gmail.com'),
    (SELECT doctor_id FROM doctors WHERE email = 'sara.ahmed@medtrack.demo'),
    (SELECT user_id FROM users WHERE username = 'reception1'),
    DATE '2026-11-24', '10:00 AM', 3,
    'Knee pain', 'CONFIRMED'
);

-- Appointment 4: Fatima Noor with Dr. Fatima Noor
INSERT INTO appointments
(patient_id, doctor_id, registered_by, appointment_date,
 appointment_time, token_number, reason, appointment_status)
VALUES
(
    (SELECT patient_id FROM patients WHERE email = 'fatima.noor@gmail.com'),
    (SELECT doctor_id FROM doctors WHERE email = 'fatima.noor@medtrack.demo'),
    (SELECT user_id FROM users WHERE username = 'reception1'),
    DATE '2026-11-24', '10:30 AM', 4,
    'Fever and body pain', 'BOOKED'
);

-- Appointment 5: Hamza Raza with Dr. Usman Raza
INSERT INTO appointments
(patient_id, doctor_id, registered_by, appointment_date,
 appointment_time, token_number, reason, appointment_status)
VALUES
(
    (SELECT patient_id FROM patients WHERE email = 'hamza.raza@gmail.com'),
    (SELECT doctor_id FROM doctors WHERE email = 'usman.raza@medtrack.demo'),
    (SELECT user_id FROM users WHERE username = 'reception1'),
    DATE '2026-11-25', '11:00 AM', 1,
    'Child health checkup', 'BOOKED'
);

-- Appointment 6: Sara Javed with Dr. Ayesha Khan
INSERT INTO appointments
(patient_id, doctor_id, registered_by, appointment_date,
 appointment_time, token_number, reason, appointment_status)
VALUES
(
    (SELECT patient_id FROM patients WHERE email = 'sara.javed@gmail.com'),
    (SELECT doctor_id FROM doctors WHERE email = 'ayesha.khan@medtrack.demo'),
    (SELECT user_id FROM users WHERE username = 'reception1'),
    DATE '2026-11-25', '11:30 AM', 2,
    'Blood pressure checkup', 'CONFIRMED'
);

-- Appointment 7: Bilal Hussain with Dr. Hamza Ali
INSERT INTO appointments
(patient_id, doctor_id, registered_by, appointment_date,
 appointment_time, token_number, reason, appointment_status)
VALUES
(
    (SELECT patient_id FROM patients WHERE email = 'bilal.hussain@gmail.com'),
    (SELECT doctor_id FROM doctors WHERE email = 'hamza.ali@medtrack.demo'),
    (SELECT user_id FROM users WHERE username = 'reception1'),
    DATE '2026-11-25', '12:00 PM', 3,
    'Dizziness', 'BOOKED'
);

-- Appointment 8: Zainab Akram with Dr. Sara Ahmed
INSERT INTO appointments
(patient_id, doctor_id, registered_by, appointment_date,
 appointment_time, token_number, reason, appointment_status)
VALUES
(
    (SELECT patient_id FROM patients WHERE email = 'zainab.akram@gmail.com'),
    (SELECT doctor_id FROM doctors WHERE email = 'sara.ahmed@medtrack.demo'),
    (SELECT user_id FROM users WHERE username = 'reception1'),
    DATE '2026-11-25', '12:30 PM', 4,
    'Back pain', 'BOOKED'
);

COMMIT;

-- ==========================================
-- VERIFY APPOINTMENTS
-- ==========================================

SELECT
    a.appointment_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    d.first_name || ' ' || d.last_name AS doctor_name,
    dep.dept_name,
    a.appointment_date,
    a.appointment_time,
    a.token_number,
    a.appointment_status
FROM appointments a
JOIN patients p
    ON a.patient_id = p.patient_id
JOIN doctors d
    ON a.doctor_id = d.doctor_id
JOIN departments dep
    ON d.dept_id = dep.dept_id
ORDER BY a.appointment_date, a.token_number;
