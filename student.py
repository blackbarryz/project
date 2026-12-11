class Student:
    """Represents a student record in the College Registration System."""

    def __init__(self, student_id, name, major):
        # Initialize private attributes for a student
        self.__student_id = student_id
        self.__name = name
        self.__major = major

    # ---------------- Accessor (Getter) Methods ----------------

    def get_student_id(self):
        return self.__student_id

    def get_name(self):
        return self.__name

    def get_major(self):
        return self.__major

    def __str__(self):
        return f'ID: {self.__student_id} | Name: {self.__name} | Major: {self.__major}'
