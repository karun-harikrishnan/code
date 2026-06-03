-- Connect to the database as the admin user:
-- psql -h localhost -d sample_db -U admin

-- Switch to sample_db if already connected to the server:
\c sample_db

-- List tables
SELECT tablename FROM pg_catalog.pg_tables WHERE schemaname = 'public';

CREATE EXTENSION system_stats;

-- View department records
SELECT * FROM departments;

-- View employee records with department names
SELECT e.id, e.name, e.role, e.salary, e.hired_at, d.name AS department
FROM employees e
LEFT JOIN departments d ON e.department_id = d.id
ORDER BY e.id;

-- Add a new employee
INSERT INTO employees (name, role, salary, department_id)
VALUES ('Dana Lee', 'Product Designer', 112000.00, 1);

-- Update an employee salary
UPDATE employees
SET salary = salary * 1.05
WHERE name = 'Alice Johnson';

-- Delete a department
DELETE FROM departments WHERE name = 'HR';
