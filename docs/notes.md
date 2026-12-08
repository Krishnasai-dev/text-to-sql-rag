-- a. List all students
SELECT * FROM students;

-- b. List students in the CSE department
SELECT s.*
FROM students s
JOIN departments d ON s.department_id = d.department_id
WHERE d.name = 'CSE';

-- c. How many students are in each department?
SELECT d.name AS department, COUNT(s.student_id) AS student_count
FROM departments d
LEFT JOIN students s ON d.department_id = s.department_id
GROUP BY d.department_id, d.name;

-- d. Who got the highest marks in a particular course (DBMS)?
SELECT s.name, e.marks
FROM enrollments e
JOIN students s ON e.student_id = s.student_id
JOIN courses c ON e.course_id = c.course_id
WHERE c.course_name = 'DBMS'
ORDER BY e.marks DESC
LIMIT 1;

-- e. Average marks per course
SELECT c.course_name, ROUND(AVG(e.marks), 2) AS avg_marks
FROM courses c
JOIN enrollments e ON c.course_id = e.course_id
GROUP BY c.course_id, c.course_name;

-- f. Top 5 students by total marks
SELECT s.name, SUM(e.marks) AS total_marks
FROM students s
JOIN enrollments e ON s.student_id = e.student_id
GROUP BY s.student_id, s.name
ORDER BY total_marks DESC
LIMIT 5;

-- g. Students with no enrollments
SELECT s.*
FROM students s
LEFT JOIN enrollments e ON s.student_id = e.student_id
WHERE e.enrollment_id IS NULL;

-- h. Courses with more than 5 students
SELECT c.course_name, COUNT(e.student_id) AS student_count
FROM courses c
JOIN enrollments e ON c.course_id = e.course_id
GROUP BY c.course_id, c.course_name
HAVING COUNT(e.student_id) > 5;

-- i. Average marks of CSE students
SELECT ROUND(AVG(e.marks), 2) AS cse_avg_marks
FROM enrollments e
JOIN students s ON e.student_id = s.student_id
JOIN departments d ON s.department_id = d.department_id
WHERE d.name = 'CSE';

-- j. Students whose attendance is below 75 percent
SELECT DISTINCT s.student_id, s.name, c.course_name,
       ROUND((a.classes_attended::NUMERIC / a.classes_held) * 100, 2) AS attendance_pct
FROM attendance a
JOIN students s ON a.student_id = s.student_id
JOIN courses c ON a.course_id = c.course_id
WHERE (a.classes_attended::NUMERIC / a.classes_held) * 100 < 75;

-- k. Number of courses each faculty member's department offers
SELECT f.name AS faculty_name, d.name AS department, COUNT(c.course_id) AS course_count
FROM faculty f
JOIN departments d ON f.department_id = d.department_id
LEFT JOIN courses c ON d.department_id = c.department_id
GROUP BY f.faculty_id, f.name, d.name;

-- l. Students who scored above the average in a course (DBMS)
SELECT s.name, e.marks
FROM enrollments e
JOIN students s ON e.student_id = s.student_id
JOIN courses c ON e.course_id = c.course_id
WHERE c.course_name = 'DBMS'
  AND e.marks > (
      SELECT AVG(e2.marks)
      FROM enrollments e2
      JOIN courses c2 ON e2.course_id = c2.course_id
      WHERE c2.course_name = 'DBMS'
  );

-- m. Department with the highest average marks
SELECT d.name AS department, ROUND(AVG(e.marks), 2) AS avg_marks
FROM departments d
JOIN students s ON d.department_id = s.department_id
JOIN enrollments e ON s.student_id = e.student_id
GROUP BY d.department_id, d.name
ORDER BY avg_marks DESC
LIMIT 1;

-- n. Students enrolled in more than 3 courses
SELECT s.name, COUNT(e.course_id) AS course_count
FROM students s
JOIN enrollments e ON s.student_id = e.student_id
GROUP BY s.student_id, s.name
HAVING COUNT(e.course_id) > 3;

-- o. List of students with their department names
SELECT s.student_id, s.name AS student_name, d.name AS department_name
FROM students s
JOIN departments d ON s.department_id = d.department_id;