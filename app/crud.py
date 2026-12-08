import logging
from typing import Optional

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import DuplicateEmailError, EmployeeNotFoundError
from app.models import Employee
from app.schemas import EmployeeCreate, EmployeeUpdate

logger = logging.getLogger(__name__)

SORTABLE_FIELDS = {
    "id": Employee.id,
    "name": Employee.name,
    "salary": Employee.salary,
    "department": Employee.department,
}


def get_employee(db: Session, employee_id: int) -> Employee:
    employee = db.get(Employee, employee_id)
    if employee is None:
        raise EmployeeNotFoundError(employee_id)
    return employee


def get_employee_by_email(db: Session, email: str) -> Optional[Employee]:
    return db.scalar(select(Employee).where(Employee.email == email))


def get_employees(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    department: Optional[str] = None,
    name: Optional[str] = None,
    sort_by: str = "id",
    order: str = "asc",
) -> list[Employee]:
    query = select(Employee)
    if department:
        query = query.where(Employee.department.ilike(department))
    if name:
        query = query.where(Employee.name.ilike(f"%{name}%"))

    column = SORTABLE_FIELDS.get(sort_by, Employee.id)
    primary = column.desc() if order == "desc" else column.asc()
    # Employee.id as tie-breaker keeps pagination stable when values repeat
    query = query.order_by(primary, Employee.id).offset(skip).limit(limit)
    return list(db.scalars(query).all())


def create_employee(db: Session, data: EmployeeCreate) -> Employee:
    if get_employee_by_email(db, data.email):
        raise DuplicateEmailError(data.email)

    employee = Employee(**data.model_dump())
    db.add(employee)
    try:
        db.commit()
    except IntegrityError:
        # Safety net: DB unique constraint caught a race condition
        db.rollback()
        raise DuplicateEmailError(data.email)
    db.refresh(employee)
    logger.info("Created employee id=%s", employee.id)
    return employee


def update_employee(db: Session, employee_id: int, data: EmployeeUpdate) -> Employee:
    employee = get_employee(db, employee_id)
    changes = data.model_dump(exclude_unset=True)

    new_email = changes.get("email")
    if new_email and new_email != employee.email:
        if get_employee_by_email(db, new_email):
            raise DuplicateEmailError(new_email)

    old_status = employee.status
    for field, value in changes.items():
        setattr(employee, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise DuplicateEmailError(new_email or employee.email)
    db.refresh(employee)

    if old_status != employee.status:
        # Task 2 hook: this is where the "became Inactive" event would be published
        logger.info(
            "Employee id=%s status changed %s -> %s",
            employee.id, old_status.value, employee.status.value,
        )
    logger.info("Updated employee id=%s", employee.id)
    return employee


def delete_employee(db: Session, employee_id: int) -> None:
    employee = get_employee(db, employee_id)
    db.delete(employee)
    db.commit()
    logger.info("Deleted employee id=%s", employee_id)