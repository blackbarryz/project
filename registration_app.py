import sqlite3
import pickle
import datetime

from registration_database import RegistrationDatabase
from data_loader import DataLoader
from enrollment import Enrollment

# File path constants
DATABASE_NAME = 'registration.db'
STUDENTS_FILE = 'data/students.dat'
COURSES_FILE = 'data/courses.dat'


def main():
    # Initialize the database connection and data loader objects
    db = RegistrationDatabase(DATABASE_NAME)
    loader = DataLoader(db)

    # Load initial student and course data from pickled files at startup
    load_students(loader, db)
    load_courses(loader, db)

    # Main menu loop to handle user actions until exit
    while True:
        display_menu()
        choice = read_int('Enter your choice: ')

        if choice == 1:
            enroll_student(db)
        elif choice == 2:
            view_all_students(db)
        elif choice == 3:
            view_all_courses(db)
        elif choice == 4:
            view_all_enrollments(db)
        elif choice == 5:
            view_students_in_course(db)
        elif choice == 6:
            view_courses_for_student(db)
        elif choice == 7:
            load_students(loader, db)
        elif choice == 8:
            load_courses(loader, db)
        elif choice == 9:
            # Close the database connection cleanly before exiting
            db.close()
            print('Exiting College Registration System. Goodbye!')
            break
        else:
            print('Invalid choice. Please enter a number between 1 and 9.')


def display_menu():
    # Display available system operations
    print('\n--- College Registration System ---')
    print('1. Enroll a student in a course')
    print('2. View all students')
    print('3. View all courses')
    print('4. View all enrollments')
    print('5. View students in a course')
    print('6. View courses for a student')
    print('7. Reload students from file')
    print('8. Reload courses from file')
    print('9. Exit')


def read_int(prompt):
    # Prompt user for input and safely convert to an integer
    raw = input(prompt).strip()
    try:
        return int(raw)
    except ValueError:
        print('Invalid input. Please enter a valid integer.')
        return None


def load_students(loader, db):
    # Attempt to load students from file; roll back transaction on file or database errors
    try:
        inserted, updated = loader.load_students(STUDENTS_FILE)
        print(f'Students loaded: {inserted} added, {updated} updated.')
    except (FileNotFoundError, pickle.UnpicklingError, sqlite3.Error) as err:
        db.rollback()
        print(f'Error loading students: {err}')


def load_courses(loader, db):
    # Attempt to load courses from file; roll back transaction on file or database errors
    try:
        inserted, updated = loader.load_courses(COURSES_FILE)
        print(f'Courses loaded: {inserted} added, {updated} updated.')
    except (FileNotFoundError, pickle.UnpicklingError, sqlite3.Error) as err:
        db.rollback()
        print(f'Error loading courses: {err}')


def enroll_student(db):
    # Display all students and validate the entered StudentID
    view_all_students(db)
    student_id = read_int('\nEnter Student ID: ')
    if student_id is None:
        return
    if not db.student_exists(student_id):
        print(f'Student ID {student_id} does not exist.')
        return

    # Display all courses and validate the entered CourseID
    view_all_courses(db)
    course_id = read_int('\nEnter Course ID: ')
    if course_id is None:
        return
    if not db.course_exists(course_id):
        print(f'Course ID {course_id} does not exist.')
        return

    # Create an Enrollment object using today's date in YYYY-MM-DD format
    enroll_date = datetime.date.today().isoformat()
    enrollment = Enrollment(student_id, course_id, enroll_date)

    # Attempt to insert the enrollment; catch duplicate enrollments or general DB errors
    try:
        db.add_enrollment(enrollment)
        print(f'Success: Student {student_id} enrolled in Course {course_id} on {enroll_date}.')
    except sqlite3.IntegrityError:
        db.rollback()
        print(f'Enrollment failed: Student {student_id} is already enrolled in Course {course_id}.')
    except sqlite3.Error as err:
        db.rollback()
        print(f'Database error during enrollment: {err}')


def view_all_students(db):
    # Fetch and display every student in the Students table
    students = db.get_all_students()
    print('\n--- All Students ---')
    if not students:
        print('No students found.')
        return
    for s in students:
        print(f'ID: {s.get_student_id()} | Name: {s.get_name()} | Major: {s.get_major()}')


def view_all_courses(db):
    # Fetch and display every course in the Courses table
    courses = db.get_all_courses()
    print('\n--- All Courses ---')
    if not courses:
        print('No courses found.')
        return
    for c in courses:
        print(f'ID: {c.get_course_id()} | Title: {c.get_title()} | Dept: {c.get_department()} | Credits: {c.get_credits()}')


def view_all_enrollments(db):
    # Fetch and display all joined student-course enrollment pairs
    enrollments = db.get_all_enrollments()
    print('\n--- All Enrollments ---')
    if not enrollments:
        print('No enrollments found.')
        return
    for student_name, course_title in enrollments:
        print(f'Student: {student_name}   Course: {course_title}')


def view_students_in_course(db):
    # Prompt for a CourseID and display all students enrolled in that course
    view_all_courses(db)
    course_id = read_int('\nEnter Course ID: ')
    if course_id is None:
        return

    course_title, student_names = db.get_students_in_course(course_id)
    if course_title is None:
        print(f'Course ID {course_id} does not exist.')
        return

    print(f'\n--- Students in "{course_title}" ---')
    if not student_names:
        print('No students enrolled in this course.')
        return
    for name in student_names:
        print(f'- {name}')


def view_courses_for_student(db):
    # Prompt for a StudentID and display all courses that student is enrolled in
    view_all_students(db)
    student_id = read_int('\nEnter Student ID: ')
    if student_id is None:
        return

    student_name, course_titles = db.get_courses_for_student(student_id)
    if student_name is None:
        print(f'Student ID {student_id} does not exist.')
        return

    print(f'\n--- Courses for {student_name} ---')
    if not course_titles:
        print('This student is not enrolled in any courses.')
        return
    for title in course_titles:
        print(f'- {title}')


# Execute the main function when the script runs directly
if __name__ == '__main__':
    main()
