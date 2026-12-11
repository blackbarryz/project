import pickle
from student import Student
from course import Course


class DataLoader:
    """Reads student and course data from pickled .dat files and loads data into
    the database. Existing rows should be updated and new rows inserted.
    Each file load is committed as a single transaction.
    """

    def __init__(self, db):
        # Store reference to the RegistrationDatabase object
        self.__db = db

    def load_students(self, file_path):
        # Open the binary file and unpickle the list of (StudentID, Name, Major) tuples
        with open(file_path, 'rb') as file:
            records = pickle.load(file)

        inserted_count = 0
        updated_count = 0

        # Loop through each student tuple and create a Student object
        for student_id, name, major in records:
            student = Student(student_id, name, major)
            # Update existing record if StudentID is already in the database; otherwise insert
            if self.__db.student_exists(student_id):
                self.__db.update_student(student)
                updated_count += 1
            else:
                self.__db.add_student(student)
                inserted_count += 1

        # Commit all student inserts/updates as one single transaction
        self.__db.commit()
        return (inserted_count, updated_count)

    def load_courses(self, file_path):
        # Open the binary file and unpickle the list of (CourseID, Title, Department, Credits) tuples
        with open(file_path, 'rb') as file:
            records = pickle.load(file)

        inserted_count = 0
        updated_count = 0

        # Loop through each course tuple and create a Course object
        for course_id, title, department, credits in records:
            course = Course(course_id, title, department, credits)
            # Update existing record if CourseID is already in the database; otherwise insert
            if self.__db.course_exists(course_id):
                self.__db.update_course(course)
                updated_count += 1
            else:
                self.__db.add_course(course)
                inserted_count += 1

        # Commit all course inserts/updates as one single transaction
        self.__db.commit()
        return (inserted_count, updated_count)
