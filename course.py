class Course:
    """Represents a course record in the College Registration System."""

    def __init__(self, course_id, title, department, credits):
        # Initialize private attributes for a course
        self.__course_id = course_id
        self.__title = title
        self.__department = department
        self.__credits = credits

    # ---------------- Accessor (Getter) Methods ----------------

    def get_course_id(self):
        return self.__course_id

    def get_title(self):
        return self.__title

    def get_department(self):
        return self.__department

    def get_credits(self):
        return self.__credits

    def __str__(self):
        return f'ID: {self.__course_id} | Title: {self.__title} | Dept: {self.__department} | Credits: {self.__credits}'
