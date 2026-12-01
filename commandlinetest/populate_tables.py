from commandlinetest.helpers import run_statements

STATEMENTS = [


# =====================================================
# ACCOUNTS
# =====================================================

"INSERT INTO Account VALUES ('A1001', 'John Smith', 'jsmith', 'pass1')",
"INSERT INTO Account VALUES ('A1002', 'Sarah Lee', 'slee', 'pass2')",
"INSERT INTO Account VALUES ('A1003', 'Mike Chen', 'mchen', 'pass3')",
"INSERT INTO Account VALUES ('A1004', 'Emma Davis', 'edavis', 'pass4')",
"INSERT INTO Account VALUES ('A1005', 'David Brown', 'dbrown', 'pass5')",
"INSERT INTO Account VALUES ('A1006', 'Sophia Wilson', 'swilson', 'pass6')",

# =====================================================
# ADMINS
# =====================================================

"INSERT INTO Admin VALUES ('A1001')",
"INSERT INTO Admin VALUES ('A1002')",

# =====================================================
# FACULTY
# =====================================================

"INSERT INTO Faculty VALUES (1, 'Science', 'Kerr Hall')",
"INSERT INTO Faculty VALUES (2, 'Engineering', 'ENG Building')",
"INSERT INTO Faculty VALUES (3, 'Business', 'TRSM')",

# =====================================================
# DEPARTMENTS
# =====================================================

"INSERT INTO Department VALUES (101, 'Computer Science', 1)",
"INSERT INTO Department VALUES (102, 'Mathematics', 1)",
"INSERT INTO Department VALUES (201, 'Electrical Engineering', 2)",
"INSERT INTO Department VALUES (301, 'Accounting', 3)",

# =====================================================
# FACULTY USES ADMIN
# =====================================================

"INSERT INTO FacultyUsesAdmin VALUES (1, 'A1001')",
"INSERT INTO FacultyUsesAdmin VALUES (2, 'A1001')",
"INSERT INTO FacultyUsesAdmin VALUES (3, 'A1002')",

# =====================================================
# DEPARTMENT USES ADMIN
# =====================================================

"INSERT INTO DepartmentUsesAdmin VALUES (101, 'A1001')",
"INSERT INTO DepartmentUsesAdmin VALUES (102, 'A1001')",
"INSERT INTO DepartmentUsesAdmin VALUES (201, 'A1002')",
"INSERT INTO DepartmentUsesAdmin VALUES (301, 'A1002')",

# =====================================================
# COURSE CATALOGS
# =====================================================

"INSERT INTO CourseCatalog VALUES (1, 'Fall 2026 Catalog')",
"INSERT INTO CourseCatalog VALUES (2, 'Winter 2027 Catalog')",

# =====================================================
# ADMIN MANAGES
# =====================================================

"INSERT INTO AdminManages VALUES ('A1001', 1, 'Created Catalog', TIMESTAMP '2026-08-01 10:00:00')",
"INSERT INTO AdminManages VALUES ('A1002', 2, 'Updated Catalog', TIMESTAMP '2026-08-15 14:30:00')",

# =====================================================
# PROFESSORS
# =====================================================

"INSERT INTO Professor VALUES (1001, 'Dr. Kumar', 101)",
"INSERT INTO Professor VALUES (1002, 'Dr. Wilson', 101)",
"INSERT INTO Professor VALUES (1003, 'Dr. Johnson', 102)",
"INSERT INTO Professor VALUES (1004, 'Dr. Taylor', 201)",
"INSERT INTO Professor VALUES (1005, 'Dr. Anderson', 301)",
"INSERT INTO Professor VALUES (1006, 'Dr. Martinez', 201)",
"INSERT INTO Professor VALUES (1007, 'Dr. Roberts', 102)",

# =====================================================
# STUDENTS
# =====================================================

"INSERT INTO Student VALUES ('A1003', 'Computer Science', 2, DATE '2005-03-15', 50001)",
"INSERT INTO Student VALUES ('A1004', 'Computer Science', 3, DATE '2004-09-20', 50002)",
"INSERT INTO Student VALUES ('A1005', 'Mathematics', 1, DATE '2006-01-11', 50003)",
"INSERT INTO Student VALUES ('A1006', 'Computer Science', 4, DATE '2003-11-25', 50004)",

# =====================================================
# COURSES
# =====================================================

# Computer Science
"INSERT INTO Course VALUES ('CPS510', 'Database Systems', 4.0, 101)",
"INSERT INTO Course VALUES ('CPS420', 'Discrete Mathematics', 3.0, 101)",
"INSERT INTO Course VALUES ('CPS305', 'Software Engineering', 3.0, 101)",
"INSERT INTO Course VALUES ('CPS406', 'Artificial Intelligence', 4.0, 101)",

# Mathematics
"INSERT INTO Course VALUES ('MTH110', 'Calculus I', 3.0, 102)",
"INSERT INTO Course VALUES ('MTH220', 'Linear Algebra', 3.0, 102)",

# Electrical Engineering
"INSERT INTO Course VALUES ('ELE202', 'Circuit Analysis', 4.0, 201)",
"INSERT INTO Course VALUES ('ELE301', 'Digital Systems', 4.0, 201)",
"INSERT INTO Course VALUES ('ELE404', 'Embedded Systems', 4.0, 201)",

# Accounting
"INSERT INTO Course VALUES ('ACC100', 'Financial Accounting', 3.0, 301)",
"INSERT INTO Course VALUES ('ACC200', 'Managerial Accounting', 3.0, 301)",

# =====================================================
# COURSE ENTRIES
# =====================================================

# Fall 2026
"INSERT INTO CourseEntry VALUES (1, 'CPS510')",
"INSERT INTO CourseEntry VALUES (1, 'CPS420')",
"INSERT INTO CourseEntry VALUES (1, 'MTH110')",
"INSERT INTO CourseEntry VALUES (1, 'CPS305')",
"INSERT INTO CourseEntry VALUES (1, 'MTH220')",
"INSERT INTO CourseEntry VALUES (1, 'ELE301')",
"INSERT INTO CourseEntry VALUES (1, 'ACC100')",

# Winter 2027
"INSERT INTO CourseEntry VALUES (2, 'CPS510')",
"INSERT INTO CourseEntry VALUES (2, 'ELE202')",
"INSERT INTO CourseEntry VALUES (2, 'CPS406')",
"INSERT INTO CourseEntry VALUES (2, 'ELE404')",
"INSERT INTO CourseEntry VALUES (2, 'ACC200')",
"INSERT INTO CourseEntry VALUES (2, 'MTH220')",

# =====================================================
# PREREQUISITES
# =====================================================

"INSERT INTO Prerequisite VALUES ('CPS510', 'CPS420')",
"INSERT INTO Prerequisite VALUES ('CPS305', 'CPS420')",
"INSERT INTO Prerequisite VALUES ('CPS406', 'CPS305')",
"INSERT INTO Prerequisite VALUES ('MTH220', 'MTH110')",
"INSERT INTO Prerequisite VALUES ('ELE301', 'ELE202')",
"INSERT INTO Prerequisite VALUES ('ELE404', 'ELE301')",
"INSERT INTO Prerequisite VALUES ('ACC200', 'ACC100')",

# =====================================================
# ANTIREQUISITES
# =====================================================

# No antirequisites in the initial population.

# =====================================================
# SECTIONS
# =====================================================

# Fall 2026
"INSERT INTO Section VALUES ('CPS510', 1, 2026, 'Fall')",
"INSERT INTO Section VALUES ('CPS510', 2, 2026, 'Fall')",
"INSERT INTO Section VALUES ('CPS420', 1, 2026, 'Fall')",
"INSERT INTO Section VALUES ('MTH110', 1, 2026, 'Fall')",
"INSERT INTO Section VALUES ('ELE202', 1, 2026, 'Fall')",
"INSERT INTO Section VALUES ('CPS305', 1, 2026, 'Fall')",
"INSERT INTO Section VALUES ('MTH220', 1, 2026, 'Fall')",
"INSERT INTO Section VALUES ('ELE301', 1, 2026, 'Fall')",
"INSERT INTO Section VALUES ('ACC100', 1, 2026, 'Fall')",

# Winter 2027
"INSERT INTO Section VALUES ('CPS406', 1, 2027, 'Winter')",
"INSERT INTO Section VALUES ('ELE404', 1, 2027, 'Winter')",
"INSERT INTO Section VALUES ('ACC200', 1, 2027, 'Winter')",
"INSERT INTO Section VALUES ('MTH220', 2, 2027, 'Winter')",

# =====================================================
# SCHEDULES
# =====================================================

"""INSERT INTO Schedule VALUES ('CPS510', 1, 'Monday',
    INTERVAL '09:00:00' HOUR TO SECOND,
    INTERVAL '12:00:00' HOUR TO SECOND, 'ENG201')""",

"""INSERT INTO Schedule VALUES ('CPS510', 2, 'Wednesday',
    INTERVAL '14:00:00' HOUR TO SECOND,
    INTERVAL '17:00:00' HOUR TO SECOND, 'ENG202')""",

"""INSERT INTO Schedule VALUES ('CPS420', 1, 'Monday',
    INTERVAL '10:00:00' HOUR TO SECOND,
    INTERVAL '12:00:00' HOUR TO SECOND, 'KHE101')""",

"""INSERT INTO Schedule VALUES ('MTH110', 1, 'Friday',
    INTERVAL '08:00:00' HOUR TO SECOND,
    INTERVAL '10:00:00' HOUR TO SECOND, 'KHE202')""",

"""INSERT INTO Schedule VALUES ('ELE202', 1, 'Tuesday',
    INTERVAL '09:00:00' HOUR TO SECOND,
    INTERVAL '12:00:00' HOUR TO SECOND, 'ENG401')""",

"""INSERT INTO Schedule VALUES ('CPS305', 1, 'Tuesday',
    INTERVAL '09:00:00' HOUR TO SECOND,
    INTERVAL '12:00:00' HOUR TO SECOND, 'ENG301')""",

"""INSERT INTO Schedule VALUES ('MTH220', 1, 'Wednesday',
    INTERVAL '10:00:00' HOUR TO SECOND,
    INTERVAL '12:00:00' HOUR TO SECOND, 'KHE301')""",

"""INSERT INTO Schedule VALUES ('ELE301', 1, 'Thursday',
    INTERVAL '09:00:00' HOUR TO SECOND,
    INTERVAL '12:00:00' HOUR TO SECOND, 'ENG402')""",

"""INSERT INTO Schedule VALUES ('ACC100', 1, 'Friday',
    INTERVAL '10:00:00' HOUR TO SECOND,
    INTERVAL '13:00:00' HOUR TO SECOND, 'TRS101')""",

"""INSERT INTO Schedule VALUES ('CPS406', 1, 'Monday',
    INTERVAL '13:00:00' HOUR TO SECOND,
    INTERVAL '16:00:00' HOUR TO SECOND, 'ENG301')""",

"""INSERT INTO Schedule VALUES ('ELE404', 1, 'Tuesday',
    INTERVAL '13:00:00' HOUR TO SECOND,
    INTERVAL '16:00:00' HOUR TO SECOND, 'ENG401')""",

"""INSERT INTO Schedule VALUES ('ACC200', 1, 'Wednesday',
    INTERVAL '14:00:00' HOUR TO SECOND,
    INTERVAL '17:00:00' HOUR TO SECOND, 'TRS101')""",

"""INSERT INTO Schedule VALUES ('MTH220', 2, 'Thursday',
    INTERVAL '14:00:00' HOUR TO SECOND,
    INTERVAL '16:00:00' HOUR TO SECOND, 'KHE301')""",

# =====================================================
# TEACHES
# =====================================================

"INSERT INTO Teaches VALUES (1001, 'CPS510', 1)",
"INSERT INTO Teaches VALUES (1002, 'CPS510', 2)",
"INSERT INTO Teaches VALUES (1001, 'CPS420', 1)",
"INSERT INTO Teaches VALUES (1003, 'MTH110', 1)",
"INSERT INTO Teaches VALUES (1004, 'ELE202', 1)",

"INSERT INTO Teaches VALUES (1002, 'CPS305', 1)",
"INSERT INTO Teaches VALUES (1001, 'CPS406', 1)",
"INSERT INTO Teaches VALUES (1007, 'MTH220', 1)",
"INSERT INTO Teaches VALUES (1007, 'MTH220', 2)",
"INSERT INTO Teaches VALUES (1006, 'ELE301', 1)",
"INSERT INTO Teaches VALUES (1006, 'ELE404', 1)",
"INSERT INTO Teaches VALUES (1005, 'ACC100', 1)",
"INSERT INTO Teaches VALUES (1005, 'ACC200', 1)",

# =====================================================
# TRANSCRIPTS
# =====================================================

"INSERT INTO Transcript VALUES ('A1003', 'CPS420', 2025, 'Fall', 'A')",
"INSERT INTO Transcript VALUES ('A1003', 'CPS510', 2025, 'Fall', 'B-')",

"INSERT INTO Transcript VALUES ('A1004', 'CPS420', 2025, 'Fall', 'B+')",
"INSERT INTO Transcript VALUES ('A1004', 'CPS510', 2025, 'Fall', 'A+')",
"INSERT INTO Transcript VALUES ('A1004', 'MTH110', 2025, 'Fall', 'C+')",

"INSERT INTO Transcript VALUES ('A1005', 'MTH110', 2025, 'Winter', 'A-')",
"INSERT INTO Transcript VALUES ('A1005', 'CPS420', 2025, 'Winter', 'D-')",

"INSERT INTO Transcript VALUES ('A1006', 'CPS420', 2025, 'Fall', 'B')",

# =====================================================
# ENROLLMENTS
# =====================================================

# Sophia (50004)
"INSERT INTO EnrollInto VALUES (50004, 'CPS510', 2)",
"INSERT INTO EnrollInto VALUES (50004, 'CPS305', 1)",

# David (50003)
"INSERT INTO EnrollInto VALUES (50003, 'ACC100', 1)",
"INSERT INTO EnrollInto VALUES (50003, 'MTH220', 1)",

# =====================================================
# WAITLIST
# =====================================================

# Initially empty.
# The API adds students when sections reach capacity.
]


def populate_tables(cursor, conn):
    run_statements(cursor, STATEMENTS)
    conn.commit()
    print("Tables populated.")