-- 1. Departments (4 rows)
INSERT INTO departments (name) VALUES
('CSE'),
('ECE'),
('EEE'),
('MECH');

-- 2. Students (20 rows)
INSERT INTO students (name, email, department_id, admission_year) VALUES
('Krishna Sai', 'krishna@college.edu', 1, 2023),
('Rahul Sharma', 'rahul@college.edu', 2, 2023),
('Ananya Reddy', 'ananya@college.edu', 1, 2022),
('Vikram Rao', 'vikram@college.edu', 3, 2023),
('Sneha Patel', 'sneha@college.edu', 1, 2024),
('Arjun Nair', 'arjun@college.edu', 2, 2022),
('Divya Menon', 'divya@college.edu', 4, 2023),
('Karthik Verma', 'karthik@college.edu', 1, 2022),
('Meera Iyer', 'meera@college.edu', 2, 2024),
('Rohan Gupta', 'rohan@college.edu', 3, 2022),
('Pooja Joshi', 'pooja@college.edu', 1, 2023),
('Aditya Kumar', 'aditya@college.edu', 4, 2024),
('Neha Singh', 'neha@college.edu', 2, 2023),
('Siddharth Das', 'siddharth@college.edu', 1, 2024),
('Kavya Pillai', 'kavya@college.edu', 3, 2023),
('Harsha Vardhan', 'harsha@college.edu', 4, 2022),
('Tanya Kapoor', 'tanya@college.edu', 1, 2023),
('Nikhil Jain', 'nikhil@college.edu', 2, 2022),
('Swathi Raj', 'swathi@college.edu', 3, 2024),
('Varun Teja', 'varun@college.edu', 4, 2023);

-- 3. Courses (8 rows)
INSERT INTO courses (course_name, department_id, credits) VALUES
('DBMS', 1, 4),
('Operating Systems', 1, 4),
('Computer Networks', 1, 3),
('Digital Electronics', 2, 4),
('Signals and Systems', 2, 3),
('Power Systems', 3, 4),
('Control Systems', 3, 3),
('Thermodynamics', 4, 4);

-- 4. Faculty (8 rows)
INSERT INTO faculty (name, department_id) VALUES
('Dr. Ramesh Babu', 1),
('Prof. Sunita Kulkarni', 1),
('Dr. Maheshwari Devi', 2),
('Prof. Suresh Menon', 2),
('Dr. Prakash Reddy', 3),
('Prof. Anita Desai', 3),
('Dr. Venkatesh Murthy', 4),
('Prof. Kiranmai Rao', 4);

-- 5. Enrollments (52 rows; Students 19 & 20 intentionally have 0 enrollments)
INSERT INTO enrollments (student_id, course_id, semester, marks) VALUES
(1, 1, 3, 92.50), (1, 2, 3, 88.00), (1, 3, 4, 91.00), (1, 4, 4, 85.00),
(2, 4, 3, 76.00), (2, 5, 3, 81.50), (2, 1, 4, 74.00),
(3, 1, 5, 95.00), (3, 2, 5, 91.50), (3, 3, 6, 89.00), (3, 5, 6, 87.00),
(4, 6, 3, 68.00), (4, 7, 3, 72.50), (4, 4, 4, 70.00),
(5, 1, 1, 84.00), (5, 2, 1, 79.50), (5, 3, 2, 86.00),
(6, 4, 5, 89.00), (6, 5, 5, 92.00), (6, 1, 6, 83.50), (6, 7, 6, 80.00),
(7, 8, 3, 77.00), (7, 6, 3, 73.00),
(8, 1, 5, 96.00), (8, 2, 5, 94.00), (8, 3, 6, 90.50), (8, 4, 6, 88.50),
(9, 4, 1, 65.00), (9, 5, 1, 71.00),
(10, 6, 5, 82.00), (10, 7, 5, 85.50), (10, 8, 6, 79.00),
(11, 1, 3, 87.00), (11, 2, 3, 83.00), (11, 3, 4, 88.50),
(12, 8, 1, 69.50), (12, 7, 1, 74.00),
(13, 4, 3, 91.00), (13, 5, 3, 86.50), (13, 1, 4, 82.00),
(14, 1, 1, 78.00), (14, 2, 1, 75.50),
(15, 6, 3, 88.00), (15, 7, 3, 90.00),
(16, 8, 5, 84.50), (16, 6, 5, 81.00),
(17, 1, 3, 93.00), (17, 2, 3, 90.00), (17, 3, 4, 94.50), (17, 5, 4, 89.00),
(18, 4, 5, 79.00), (18, 5, 5, 83.00);

-- 6. Attendance (52 rows matching enrollments; several below 75%)
INSERT INTO attendance (student_id, course_id, classes_held, classes_attended) VALUES
(1, 1, 40, 38), (1, 2, 40, 36), (1, 3, 35, 33), (1, 4, 40, 34),
(2, 4, 40, 28), (2, 5, 35, 29), (2, 1, 40, 31),
(3, 1, 40, 39), (3, 2, 40, 37), (3, 3, 35, 32), (3, 5, 35, 30),
(4, 6, 40, 26), (4, 7, 35, 25), (4, 4, 40, 30),
(5, 1, 40, 35), (5, 2, 40, 33), (5, 3, 35, 29),
(6, 4, 40, 36), (6, 5, 35, 33), (6, 1, 40, 32), (6, 7, 35, 28),
(7, 8, 40, 31), (7, 6, 40, 27),
(8, 1, 40, 40), (8, 2, 40, 38), (8, 3, 35, 34), (8, 4, 40, 36),
(9, 4, 40, 24), (9, 5, 35, 22),
(10, 6, 40, 33), (10, 7, 35, 31), (10, 8, 40, 29),
(11, 1, 40, 36), (11, 2, 40, 34), (11, 3, 35, 31),
(12, 8, 40, 25), (12, 7, 35, 26),
(13, 4, 40, 37), (13, 5, 35, 32), (13, 1, 40, 33),
(14, 1, 40, 30), (14, 2, 40, 28),
(15, 6, 40, 35), (15, 7, 35, 32),
(16, 8, 40, 34), (16, 6, 40, 31),
(17, 1, 40, 39), (17, 2, 40, 37), (17, 3, 35, 33), (17, 5, 35, 31),
(18, 4, 40, 32), (18, 5, 35, 30);