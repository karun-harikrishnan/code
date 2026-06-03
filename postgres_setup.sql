-- Create a new login role
CREATE ROLE admin WITH LOGIN PASSWORD 'admin';

-- Create a sample database owned by admin
CREATE DATABASE sample_db OWNER admin;

\connect sample_db

-- Create department and employee tables
CREATE TABLE departments (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    location TEXT NOT NULL
);

CREATE TABLE employees (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    role TEXT NOT NULL,
    salary NUMERIC(10,2) NOT NULL,
    hired_at DATE NOT NULL DEFAULT CURRENT_DATE,
    department_id INTEGER REFERENCES departments(id)
);

-- Seed sample data
INSERT INTO departments (name, location) VALUES
  ('Engineering', 'San Francisco'),
  ('Sales', 'New York'),
  ('HR', 'Austin');

INSERT INTO employees (name, role, salary, department_id) VALUES
  ('Alice Johnson', 'Software Engineer', 135000.00, 1),
  ('Bob Smith', 'Sales Manager', 98000.00, 2),
  ('Cara Evans', 'HR Specialist', 78000.00, 3);

-- Grant privileges to admin user on the sample database and its tables
GRANT ALL PRIVILEGES ON DATABASE sample_db TO admin;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO admin;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO admin;
