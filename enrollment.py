class Enrollment:
    """Represents a student's enrollment in a specific course."""

    def __init__(self, student_id, course_id, enroll_date, enrollment_id=None):
        # Initialize private attributes; enrollment_id defaults to None since SQLite auto-increments it
        self.__enrollment_id = enrollment_id
        self.__student_id = student_id
        self.__course_id = course_id
        self.__enroll_date = enroll_date

    # ---------------- Accessor (Getter) Methods ----------------

    def get_enrollment_id(self):
        return self.__enrollment_id

    def get_student_id(self):
        return self.__student_id

    def get_course_id(self):
        return self.__course_id

    def get_enroll_date(self):
        return self.__enroll_date

    def __str__(self):
        return f'Student ID: {self.__student_id} | Course ID: {self.__course_id} | Date: {self.__enroll_date}'
