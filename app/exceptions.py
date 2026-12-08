class EmployeeNotFoundError(Exception):
    """Raised when an employee id does not exist."""

    def __init__(self, employee_id: int):
        self.employee_id = employee_id
        super().__init__(f"Employee with id {employee_id} not found")


class DuplicateEmailError(Exception):
    """Raised when an email is already used by another employee."""

    def __init__(self, email: str):
        self.email = email
        super().__init__(f"Email '{email}' is already registered")