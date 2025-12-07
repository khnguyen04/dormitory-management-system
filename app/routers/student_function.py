from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.templating import Jinja2Templates
from typing import Annotated
from app.models.account import Account
from app.models.request import Request_Student
from app.models.fee import Fee 
from app.models.student import Student 
from app.models.rental_information import RentalInformation
from app.routers.authenticate import get_current_active_user
from fastapi.responses import HTMLResponse
from fastapi.responses import RedirectResponse
from app.database import get_db
from sqlalchemy.orm import Session
from app.models import ViewInformation, ViewUtility, ViewManager, ViewFee, ViewRequest
from pydantic import BaseModel, computed_field
from typing import Annotated, List, Optional
from sqlalchemy import asc 

router = APIRouter(prefix="/student", tags=["student"])
templates = Jinja2Templates(directory="app/templates")

# ============================================================
# CHECK STUDENT
# ============================================================
async def get_current_student(
    current_user: Annotated[Account, Depends(get_current_active_user)]
) -> Account:
    if current_user.role != "student":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized as student"
        )
    return current_user

# ============================================================
# PAGE
# ============================================================
@router.get("/", response_class=HTMLResponse, include_in_schema=False)
async def student_page(request: Request):
    return templates.TemplateResponse("student.html", {"request": request, "role": "student"})


@router.get("/dashboard")
async def student_dashboard(
    current_user: Annotated[Account, Depends(get_current_student)]
):
    return {"msg": f"Welcome student {current_user.fullname}"}

# ============================================================
# Pydantic Schemas
# ============================================================
class ManagerInfor(BaseModel):
    fullname: str
    phone: str
    email: str

class UtilitiesInfor(BaseModel):
    room_id: str
    year: int
    month: int
    num_electricity_new: float
    num_electricity_old: float
    num_water_new: float
    num_water_old: float



class FeeInfor(BaseModel):
    room_id: str
    year: int
    month: int

    room_fee: float
    electricity_fee: float
    water_fee: float
    total_fee: float
    is_paid: bool
  
class RequestCreate(BaseModel):
    message: str
# ============================================================
# API
# ============================================================
def get_account_id(db: Annotated[Session, Depends(get_db)], username: str):
    account = db.query(Account).filter_by(username=username).first()
    if not account:
        raise HTTPException(status_code=404, detail=f"Account with username '{username}' not found")
    return account.account_id

def get_room_id(db: Annotated[Session, Depends(get_db)], account_id: int):
    query = db.query(RentalInformation).filter_by(account_id=account_id).first()
    if not query:
        raise HTTPException(status_code=404, detail=f"Room not found")
    return query.room_id

@router.get("/view/manager", response_model=List[ManagerInfor])
async def manager_information(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_student)]
):
    query = db.query(ViewManager).all()
    return query
    
@router.get("/view/room")
async def room_information(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_student)]
):
    account_id = get_account_id(db, current_user.username)
    room_id = get_room_id(db, account_id)

    rows = db.query(ViewInformation).filter(ViewInformation.room_id == room_id).all()
    
    if not rows:
        raise HTTPException(status_code=404, detail="Room not found")
    
    # Thông tin phòng (lấy từ row đầu tiên, vì tất cả row cùng phòng)
    room_info = {
        "room_id": rows[0].room_id,
        "price_per_month": rows[0].price_per_month,
        "max_people": rows[0].max_people,
        "current_people": rows[0].current_people,
    }
    
    # Danh sách sinh viên thuê phòng
    students = []
    for row in rows:
        student = {
            "account_id": row.account_id,
            "fullname": row.fullname,
            "phone": row.phone,
            "email": row.email,
            "gender": row.gender,
            "room_rental_date": row.room_rental_date
        }
        students.append(student)
    
    return {
        "room": room_info,
        "students": students
    }

@router.get("/view/utility", response_model=List[UtilitiesInfor])
async def utilities_information(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_student)]
):
    account_id = get_account_id(db, current_user.username)
    room_id = get_room_id(db, account_id)

    query  = db.query(ViewUtility).filter(ViewUtility.room_id == room_id).all()

    if not query:
        raise HTTPException(status_code=404, detail="No utility records found")

    return query

@router.get("/total_fee/{year}/{month}", response_model=FeeInfor)
async def student_total_fee(
    year: int,
    month: int,
    db: Session = Depends(get_db),
    current_user: Account = Depends(get_current_student)
):
    account_id = get_account_id(db, current_user.username)
    room_id = get_room_id(db, account_id)

    fee_info = (
        db.query(
            ViewFee
        )
        .filter(
            ViewFee.room_id == room_id,
            ViewFee.year == year,
            ViewFee.month == month
        )
        .first()  
    )

    if not fee_info:
        raise HTTPException(status_code=404, detail="Fee record not found")
    return fee_info

@router.post("/create_request")
async def create_request(
    data: RequestCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_student)]
):
    account_id = get_account_id(db, current_user.username)
    room_id = get_room_id(db, account_id)

    new_request = Request_Student(
        account_id=account_id,
        room_id=room_id,
        message=data.message
    )
    db.add(new_request)
    db.commit()
    db.refresh(new_request)
    return new_request

@router.get("/request")
async def get_request_by_id(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_student)],
):
    account_id = get_account_id(db, current_user.username)
    requests = db.query(ViewRequest).filter(ViewRequest.account_id == account_id).order_by(asc(ViewRequest.status)).all()
    return requests



@router.put("/pay_fee/{year}/{month}")
async def pay_fee(
    year: int,
    month: int,
    db: Session = Depends(get_db),
    current_user: Account = Depends(get_current_student)
):
    # Lấy account_id
    account_id = get_account_id(db, current_user.username)

    # Lấy room_id
    room_id = get_room_id(db, account_id)

    # Lấy bản ghi fee
    fee_record = (
        db.query(Fee)
        .filter(
            Fee.room_id == room_id,
            Fee.year == year,
            Fee.month == month
        )
        .first()
    )

    if not fee_record:
        raise HTTPException(status_code=404, detail="Fee record not found")

    if fee_record.is_paid:
        raise HTTPException(status_code=400, detail="This fee has already been paid")

    # Lấy bản ghi student để kiểm tra số dư
    student = db.query(Student).filter(Student.account_id == account_id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student info not found")

    # Kiểm tra số dư
    if student.balance < fee_record.total_fee:
        raise HTTPException(
            status_code=400,
            detail=f"Insufficient balance. Your balance: {student.balance}, Fee: {fee_record.total_fee}"
        )

    try:
        student.balance -= fee_record.total_fee
        fee_record.is_paid = True
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Payment failed")

    db.refresh(student)
    db.refresh(fee_record)

    return {
        "message": "Payment successful",
        "room_id": room_id,
        "year": year,
        "month": month,
        "fee_paid": fee_record.total_fee,
        "new_balance": student.balance
    }

@router.get("/balance")
async def get_balance(
    db: Session = Depends(get_db),
    current_user: Account = Depends(get_current_student)
):
    account_id = get_account_id(db, current_user.username)

    student = db.query(Student).filter(Student.account_id == account_id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    return { "balance": student.balance }

