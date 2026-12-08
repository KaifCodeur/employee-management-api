from typing import Literal, Optional

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.schemas import EmployeeCreate, EmployeeResponse, EmployeeUpdate

router = APIRouter(prefix="/employees", tags=["Employees"])


@router.post("", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(data: EmployeeCreate, db: Session = Depends(get_db)):
    return crud.create_employee(db, data)


@router.get("", response_model=list[EmployeeResponse])
def list_employees(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(10, ge=1, le=100, description="Max records to return"),
    department: Optional[str] = Query(None, description="Filter by department"),
    name: Optional[str] = Query(None, min_length=1, description="Search by name (partial, case-insensitive)"),
    sort_by: Literal["id", "name", "salary", "department"] = Query("id", description="Field to sort by"),
    order: Literal["asc", "desc"] = Query("asc", description="Sort direction"),
    db: Session = Depends(get_db),
):
    return crud.get_employees(
        db, skip=skip, limit=limit, department=department,
        name=name, sort_by=sort_by, order=order,
    )


@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(employee_id: int, db: Session = Depends(get_db)):
    return crud.get_employee(db, employee_id)


@router.put("/{employee_id}", response_model=EmployeeResponse)
@router.patch("/{employee_id}", response_model=EmployeeResponse)
def update_employee(employee_id: int, data: EmployeeUpdate, db: Session = Depends(get_db)):
    return crud.update_employee(db, employee_id, data)


@router.delete("/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(employee_id: int, db: Session = Depends(get_db)):
    crud.delete_employee(db, employee_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)