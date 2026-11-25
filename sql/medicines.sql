
SET SQLBLANKLINES ON;

-- ==========================================
-- MEDTRACK SAMPLE DATA
-- 7. MEDICINES
-- ==========================================

INSERT INTO medicines
(medicine_name, category, manufacturer, unit_price,
 stock_quantity, reorder_level, expiry_date)
VALUES
('Paracetamol', 'Painkiller', 'GSK',
 25, 500, 50, DATE '2027-12-31');

INSERT INTO medicines
(medicine_name, category, manufacturer, unit_price,
 stock_quantity, reorder_level, expiry_date)
VALUES
('Amoxicillin', 'Antibiotic', 'Pfizer',
 80, 200, 30, DATE '2027-10-31');

INSERT INTO medicines
(medicine_name, category, manufacturer, unit_price,
 stock_quantity, reorder_level, expiry_date)
VALUES
('Ibuprofen', 'Painkiller', 'Abbott',
 45, 300, 40, DATE '2028-03-31');

INSERT INTO medicines
(medicine_name, category, manufacturer, unit_price,
 stock_quantity, reorder_level, expiry_date)
VALUES
('Cetirizine', 'Antihistamine', 'Getz Pharma',
 35, 150, 25, DATE '2027-08-31');

INSERT INTO medicines
(medicine_name, category, manufacturer, unit_price,
 stock_quantity, reorder_level, expiry_date)
VALUES
('Omeprazole', 'Antacid', 'Sami Pharmaceuticals',
 60, 250, 40, DATE '2028-01-31');

INSERT INTO medicines
(medicine_name, category, manufacturer, unit_price,
 stock_quantity, reorder_level, expiry_date)
VALUES
('Azithromycin', 'Antibiotic', 'Pfizer',
 120, 100, 20, DATE '2027-11-30');

INSERT INTO medicines
(medicine_name, category, manufacturer, unit_price,
 stock_quantity, reorder_level, expiry_date)
VALUES
('Vitamin C', 'Supplement', 'Nutrifactor',
 50, 180, 30, DATE '2028-05-31');

INSERT INTO medicines
(medicine_name, category, manufacturer, unit_price,
 stock_quantity, reorder_level, expiry_date)
VALUES
('Metformin', 'Antidiabetic', 'Getz Pharma',
 40, 15, 50, DATE '2027-09-30');

INSERT INTO medicines
(medicine_name, category, manufacturer, unit_price,
 stock_quantity, reorder_level, expiry_date)
VALUES
('Aspirin', 'Painkiller', 'Bayer',
 30, 8, 30, DATE '2027-06-30');

INSERT INTO medicines
(medicine_name, category, manufacturer, unit_price,
 stock_quantity, reorder_level, expiry_date)
VALUES
('Calcium Tablets', 'Supplement', 'Sami Pharmaceuticals',
 70, 120, 25, DATE '2028-04-30');

COMMIT;

-- ==========================================
-- VERIFY MEDICINE RECORDS
-- ==========================================

SELECT
    medicine_id,
    medicine_name,
    category,
    manufacturer,
    unit_price,
    stock_quantity,
    reorder_level,
    expiry_date
FROM medicines
ORDER BY medicine_id;
