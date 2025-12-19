-- Seed data for UniAssist Pro

INSERT INTO students (id, name, email, program, year, gpa) VALUES
('STU2024001', 'Sarah Johnson', 'sarah.johnson@techedu.edu', 'Computer Science', 3, 3.7),
('STU2024002', 'Michael Chen', 'michael.chen@techedu.edu', 'Engineering', 2, 3.5),
('STU2024003', 'Emily Rodriguez', 'emily.r@techedu.edu', 'Business', 4, 3.9);

INSERT INTO financial_aid (student_id, status, amount, disbursement_date) VALUES
('STU2024001', 'Active', 15000, '2025-01-15'),
('STU2024002', 'Active', 12000, '2025-01-15'),
('STU2024003', 'Active', 18000, '2025-01-15');

INSERT INTO courses (code, name, credits) VALUES
('CS301', 'Data Structures', 4),
('CS302', 'Algorithms', 4),
('MATH301', 'Linear Algebra', 3);

INSERT INTO enrollments (student_id, course_id, grade, semester) VALUES
('STU2024001', 1, 'A', 'Fall 2024'),
('STU2024001', 2, 'A-', 'Fall 2024');

INSERT INTO housing (student_id, building, room, move_in_date) VALUES
('STU2024001', 'West Hall', '204B', '2024-08-15');