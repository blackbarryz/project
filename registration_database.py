import sqlite3

from student import Student
from course import Course


class RegistrationDatabase:
    """Handles all SQLite operations for the College Registration System."""

    def __init__(self, db_name='registration.db'):
        # Open a connection to the SQLite database file
        self.__conn = sqlite3.connect(db_name)
        # Enable foreign key constraint enforcement (disabled by default in SQLite)
        self.__conn.execute('PRAGMA foreign_keys = ON')
        # Create a cursor object to execute SQL commands
        self.__cur = self.__conn.cursor()
        # Ensure all required tables exist when the database initializes
        self.__create_tables()

    def __create_tables(self):
        # Create the Students table if it does not already exist
        self.__cur.execute('''
            CREATE TABLE IF NOT EXISTS Students (
                StudentID INTEGER PRIMARY KEY NOT NULL,
                Name TEXT NOT NULL,
                Major TEXT NOT NULL
            )
        ''')

        # Create the Courses table if it does not already exist
        self.__cur.execute('''
            CREATE TABLE IF NOT EXISTS Courses (
                CourseID INTEGER PRIMARY KEY NOT NULL,
                Title TEXT NOT NULL,
                Department TEXT NOT NULL,
                Credits INTEGER NOT NULL
            )
        ''')

        # Create the Enrollments junction table linking Students and Courses
        # UNIQUE(StudentID, CourseID) prevents duplicate enrollments for the same pair
        # FOREIGN KEY constraints ensure StudentID and CourseID exist in their parent tables
        self.__cur.execute('''
            CREATE TABLE IF NOT EXISTS Enrollments (
                EnrollmentID INTEGER PRIMARY KEY AUTOINCREMENT,
                StudentID INTEGER NOT NULL,
                CourseID INTEGER NOT NULL,
                EnrollDate TEXT NOT NULL,
                UNIQUE(StudentID, CourseID),
                FOREIGN KEY (StudentID) REFERENCES Students(StudentID),
                FOREIGN KEY (CourseID) REFERENCES Courses(CourseID)
            )
        ''')
        # Save table creation changes to the database
        self.__conn.commit()

    # ---------------- Students ----------------

    def add_student(self, student):
        # Insert a new student record using parameterized placeholders (?)
        self.__cur.execute('''
            INSERT INTO Students (StudentID, Name, Major)
            VALUES (?, ?, ?)
        ''', (student.get_student_id(), student.get_name(), student.get_major()))

    def update_student(self, student):
        # Update an existing student's name and major matching their StudentID
        self.__cur.execute('''
            UPDATE Students
            SET Name = ?, Major = ?
            WHERE StudentID = ?
        ''', (student.get_name(), student.get_major(), student.get_student_id()))

    def student_exists(self, student_id):
        # Check if a student record with the given ID already exists in the table
        self.__cur.execute('''
            SELECT 1 FROM Students WHERE StudentID = ?
        ''', (student_id,))
        return self.__cur.fetchone() is not None

    def get_all_students(self):
        # Retrieve all students sorted by StudentID and return them as Student objects
        self.__cur.execute('''
            SELECT StudentID, Name, Major FROM Students ORDER BY StudentID
        ''')
        rows = self.__cur.fetchall()
        return [Student(row[0], row[1], row[2]) for row in rows]

    # ---------------- Courses ----------------

    def add_course(self, course):
        # Insert a new course record using parameterized placeholders (?)
        self.__cur.execute('''
            INSERT INTO Courses (CourseID, Title, Department, Credits)
            VALUES (?, ?, ?, ?)
        ''', (course.get_course_id(), course.get_title(), course.get_department(), course.get_credits()))

    def update_course(self, course):
        # Update an existing course's details matching its CourseID
        self.__cur.execute('''
            UPDATE Courses
            SET Title = ?, Department = ?, Credits = ?
            WHERE CourseID = ?
        ''', (course.get_title(), course.get_department(), course.get_credits(), course.get_course_id()))

    def course_exists(self, course_id):
        # Check if a course record with the given ID already exists in the table
        self.__cur.execute('''
            SELECT 1 FROM Courses WHERE CourseID = ?
        ''', (course_id,))
        return self.__cur.fetchone() is not None

    def get_all_courses(self):
        # Retrieve all courses sorted by CourseID and return them as Course objects
        self.__cur.execute('''
            SELECT CourseID, Title, Department, Credits FROM Courses ORDER BY CourseID
        ''')
        rows = self.__cur.fetchall()
        return [Course(row[0], row[1], row[2], row[3]) for row in rows]

    # ---------------- Enrollments ----------------

    def add_enrollment(self, enrollment):
        # Insert a new enrollment record and commit immediately
        # Raises sqlite3.IntegrityError if the StudentID + CourseID pair is a duplicate
        self.__cur.execute('''
            INSERT INTO Enrollments (StudentID, CourseID, EnrollDate)
            VALUES (?, ?, ?)
        ''', (enrollment.get_student_id(), enrollment.get_course_id(), enrollment.get_enroll_date()))
        self.__conn.commit()

    def get_all_enrollments(self):
        # Join Enrollments, Students, and Courses tables using WHERE to match primary and foreign keys
        self.__cur.execute('''
            SELECT Students.Name, Courses.Title
            FROM Enrollments, Students, Courses
            WHERE Enrollments.StudentID = Students.StudentID
              AND Enrollments.CourseID = Courses.CourseID
            ORDER BY Students.Name, Courses.Title
        ''')
        return self.__cur.fetchall()

    def get_students_in_course(self, course_id):
        # First verify the course exists and get its title
        self.__cur.execute('SELECT Title FROM Courses WHERE CourseID = ?', (course_id,))
        course_row = self.__cur.fetchone()
        if course_row is None:
            return (None, [])

        # Join Students and Enrollments to find all students registered in the given CourseID
        course_title = course_row[0]
        self.__cur.execute('''
            SELECT Students.Name
            FROM Students, Enrollments
            WHERE Students.StudentID = Enrollments.StudentID
              AND Enrollments.CourseID = ?
            ORDER BY Students.Name
        ''', (course_id,))
        student_names = [row[0] for row in self.__cur.fetchall()]
        return (course_title, student_names)

    def get_courses_for_student(self, student_id):
        # First verify the student exists and get their name
        self.__cur.execute('SELECT Name FROM Students WHERE StudentID = ?', (student_id,))
        student_row = self.__cur.fetchone()
        if student_row is None:
            return (None, [])

        # Join Courses and Enrollments to find all courses taken by the given StudentID
        student_name = student_row[0]
        self.__cur.execute('''
            SELECT Courses.Title
            FROM Courses, Enrollments
            WHERE Courses.CourseID = Enrollments.CourseID
              AND Enrollments.StudentID = ?
            ORDER BY Courses.Title
        ''', (student_id,))
        course_titles = [row[0] for row in self.__cur.fetchall()]
        return (student_name, course_titles)

    # ---------------- Transaction control ----------------

    def commit(self):
        # Save all pending database modifications
        self.__conn.commit()

    def rollback(self):
        # Undo any uncommitted database changes if an error occurs
        self.__conn.rollback()

    def close(self):
        # Close the database connection when exiting the program
        self.__conn.close()
