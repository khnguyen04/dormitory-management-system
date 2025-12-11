from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse
from typing import Annotated, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import asc  , desc  
from datetime import datetime

from pydantic import BaseModel, EmailStr
from enum import Enum

from app.models.account import Account
from app.models.rooms import Rooms
from app.models.student import Student
from app.models.utility import Utility
from app.models.rental_information import RentalInformation
from app.models.fee import Fee
from app.models.request import Request_Student

from app.database import get_db
from app.routers.authenticate import get_current_active_user
from pydantic import BaseModel
from app.models import ViewInformation, ViewRooms, ViewStudent, ViewUtility, ViewFee, ViewRequest, ViewDashboardSummary, ViewRentalInformation
from app.routers.authenticate import pwd_context


router = APIRouter(prefix="/manager", tags=["manager"])
templates = Jinja2Templates(directory="app/templates")

# ============================================================
# CHECK MANAGER
# ============================================================
async def get_current_manager(
    current_user: Annotated[Account, Depends(get_current_active_user)]
) -> Account:
    if current_user.role != "manager":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized as manager"
        )
    return current_user

# ============================================================
# PAGE
# ============================================================
@router.get("/", response_class=HTMLResponse, include_in_schema=False)
async def manager_page(request: Request):
    return templates.TemplateResponse("manager.html", {"request": request})


@router.get("/dashboard")
async def manager_dashboard(
    current_user: Annotated[Account, Depends(get_current_manager)],
    db: Annotated[Session, Depends(get_db)]
):
    summary = db.query(ViewDashboardSummary).first()

    return {
        "fullname": current_user.fullname,
        "total_student": summary.total_student,
        "total_room": summary.total_room,
        "total_room_empty": summary.total_room_empty,
        "total_request": summary.total_request,
        "total_unpaid_this_month": summary.total_unpaid_this_month
    }

@router.get("/rooms", response_class=HTMLResponse, include_in_schema=False)
async def manager_rooms(request: Request):
    return templates.TemplateResponse("manager/rooms.html", {"request": request})

@router.get("/students", response_class=HTMLResponse, include_in_schema=False)
async def manager_students(request: Request):
    return templates.TemplateResponse("manager/students.html", {"request": request})

@router.get("/rents", response_class=HTMLResponse, include_in_schema=False)
async def manager_rents(request: Request):
    return templates.TemplateResponse("manager/rents.html", {"request": request})

@router.get("/room-detail/{room_id}", response_class=HTMLResponse, include_in_schema=False)
async def room_detail(request: Request, room_id: str):
    return templates.TemplateResponse("manager/room-detail.html", {"request": request, "room_id": room_id})

@router.get("/fees", response_class=HTMLResponse, include_in_schema=False)
async def manager_fees(request: Request):
    return templates.TemplateResponse("manager/fees.html", {"request": request})
# ============================================================
# Pydantic Schemas
# ============================================================
class RoomSchema(BaseModel):
    room_id: str 
    room_type: str
    price_per_month: float
    max_people: int
    current_people: int = 0


class RentCreate(BaseModel):
    student_id: str
    room_id: str

class RoomInfoSchema(BaseModel):
    room_id: str
    current_people: int
    max_people: int
    price_per_month: int

class GenderEnum(str, Enum):
    male = "male"
    female = "female"

class StudentCreateByManager(BaseModel):
    student_id: str 
    class_name: str
    fullname: str
    phone: str
    email: EmailStr
    gender: GenderEnum
    balance: float = 0

class RentInfo(BaseModel):
    account_id: int
    room_id: str
    username: str
    fullname: str
    email: EmailStr
    room_rental_date: datetime
    price_per_month: int


class UtilitySchema(BaseModel):
    year: int
    month: int
    room_id: str
    num_electricity_old: float
    num_electricity_new: float
    num_water_old: float
    num_water_new: float

# class UtilityCalculated(BaseModel):
#     year: int
#     month: int
#     room_id: str
#     num_electricity_old: float
#     num_electricity_new: float
#     num_water_old: float
#     num_water_new: float

#     electricity_usage: float = 0
#     water_usage: float = 0

#     @root_validator(pre=True)
#     def calculate_usage(cls, values):
#         values['electricity_usage'] = values['num_electricity_new'] - values['num_electricity_old']
#         values['water_usage'] = values['num_water_new'] - values['num_water_old']
#         return values
class UtilityCreate(BaseModel):
    room_id: str
    year: int
    month: int
    num_elec: float
    num_water: float

class FeeInfo(BaseModel):
    room_id: str
    year: int
    month: int
    total_fee: float
    is_paid: bool

class RequestInfo(BaseModel):
    request_id: int
    account_id: int
    fullname:str
    room_id: str
    message: str
    status: bool
    created_at: datetime

# ============================================================
# ROOM MANAGEMENT
# ============================================================
@router.post("/room/create", response_model=RoomSchema)
async def create_room(
    data: RoomSchema,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)]
):
    # kiểm tra trùng room_id
    check = db.query(Rooms).filter(Rooms.room_id == data.room_id).first()
    if check:
        raise HTTPException(status_code=400, detail="Room ID already exists")

    room = Rooms(
        room_id=data.room_id,
        room_type=data.room_type,
        price_per_month=data.price_per_month,
        max_people=data.max_people,
        current_people=data.current_people
    )

    db.add(room)
    db.commit()
    db.refresh(room)
    return room



@router.get("/room/list", response_model=List[RoomSchema])
async def list_rooms(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)]
):
    return db.query(ViewRooms).all()

@router.get("/room-info/{room_id}")
async def get_room_by_id(
    room_id: str,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)]
):
    room = db.query(ViewRooms).filter(ViewRooms.room_id == room_id).first()
    
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    room_info = {
        "room_id": room.room_id,
        "room_type": room.room_type,
        "price_per_month": room.price_per_month,
        "max_people": room.max_people,
        "current_people": room.current_people,
    }

    return room_info

@router.put("/room/update", response_model=RoomSchema)
async def update_room(
    data: RoomSchema, 
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)]
):
    # Lấy phòng cần cập nhật
    room = db.query(Rooms).filter(Rooms.room_id == data.room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    # Cập nhật các trường 
    room.room_type = data.room_type
    room.price_per_month = data.price_per_month
    room.max_people = data.max_people
    
    db.commit()
    db.refresh(room)
    return room

@router.delete("/room/delete/{room_id}")
async def delete_room(
    room_id: str,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)]
):
    # Lấy phòng theo room_id
    room = db.query(Rooms).filter(Rooms.room_id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    # Xóa phòng
    db.delete(room)
    db.commit()
    return {"detail": f"Room {room_id} đã được xóa thành công"}


# @router.get("/room-detail/{room_id}/all")
# async def get_room_detail_by_id(

@router.get("/room/{room_id}")
async def get_room_detail_by_id(
    room_id: str,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)]
):
    room_records = db.query(ViewInformation).filter(ViewInformation.room_id == room_id).all()
    
    if not room_records:
        raise HTTPException(status_code=404, detail="Room not found")
    
    # Lấy thông tin phòng từ record đầu tiên
    first_room = room_records[0]
    room_info = {
        "room_id": first_room.room_id,
        "price_per_month": first_room.price_per_month,
        "room_type": first_room.room_type,
        "max_people": first_room.max_people,
        "current_people": first_room.current_people
    }

    # Danh sách sinh viên trong phòng
    student_info = []
    for s in room_records:
        student_info.append({
            "account_id": s.account_id,
            "username": s.username,
            "fullname": s.fullname,
            "email": s.email,
            "phone": s.phone
        })

    return {
        "room": room_info,
        "students": student_info
    }


# ============================================================
# STUDENT MANAGEMENT
# ============================================================
@router.post("/student/create")
async def create_student_by_manager(
    data: StudentCreateByManager,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)]
):
    # Kiểm tra student_code đã tồn tại chưa
    existing = db.query(Account).filter(Account.username == data.student_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Student code already exists")

    # Hash password mặc định "123456"
    hashed_password = pwd_context.hash("123456")

    # Tạo Account
    account = Account(
        username=data.student_id,
        password_hash=hashed_password,
        fullname=data.fullname,
        phone=data.phone,
        email=data.email,
        role='student'
    )
    db.add(account)
    db.flush()
    student = Student(
        account_id=account.account_id,
        class_name=data.class_name,
        gender=data.gender,
        balance=data.balance
    )
    db.add(student)
    db.commit()
    db.refresh(student)

    # Trả về thông tin student
    return {
        "student": {
            "account_id": account.account_id,
            "username": account.username,
            "fullname": account.fullname,
            "class": student.class_name,
            "phone": account.phone,
            "email": account.email,
            "gender": student.gender,
            "balance": student.balance
        }
    }


@router.get("/student/list")
async def list_students(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)]
):
    return db.query(ViewStudent).all()

@router.get("/student/{account_id}")
async def get_student_by_id(
    account_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)]
):
    return db.query(ViewStudent).filter(ViewStudent.account_id == account_id).first()

@router.put("/student-update/{account_id}")
async def update_student(
    account_id: int,
    data: StudentCreateByManager,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)]
):
    #
    student = db.query(Student).filter(Student.account_id == account_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    account = db.query(Account).filter(Account.account_id == account_id).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    # Cập nhật các trường 
    account.fullname = data.fullname
    account.phone = data.phone
    account. email = data.email

    student.class_name = data.class_name
    student.gender = data.gender
    student.balance = data.balance

    db.commit()
    db.refresh(student)
    db.refresh(account)
    return {
        "account_id": account_id,
        "fullname": account.fullname,
        "email": account.email,
        "phone": account.phone,
        "class_name": student.class_name,
        "gender": student.gender,
        "balance": student.balance
    }
    
@router.delete("/student-delete/{account_id}")
async def delete_student(
    account_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)]
):
    student = db.query(Student).filter(Student.account_id == account_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    account = db.query(Account).filter(Account.account_id == account_id).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    # Kiểm tra hợp đồng trong view
    rental = db.query(ViewRentalInformation).filter(
        ViewRentalInformation.account_id == account_id
    ).first()
    
    if rental:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot delete Student {account_id} because there is a rental contract for room {rental.room_id}"
        )
    #
    db.delete(student)
    db.delete(account)
    db.commit()
    return {"detail": f"Account {account_id} đã được xóa thành công"}
# ============================================================
# RENTAL MANAGEMENT
# ============================================================
@router.post("/rent/create")
async def create_rental(
    data: RentCreate, 
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)]
):
    student_code = data.student_id
    room_id = data.room_id

    # Lấy Account theo student_code
    account = db.query(Account).filter(Account.username == student_code).first()
    if not account:
        raise HTTPException(status_code=404, detail="Student not found")

    # Lấy Student theo account_id
    student = db.query(Student).filter(Student.account_id == account.account_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    existing_rent = db.query(RentalInformation).filter(RentalInformation.account_id == student.account_id).first()
    if existing_rent:
        raise HTTPException(status_code=400, detail="This student has a rental contract")

    # Lấy phòng
    room = db.query(Rooms).filter(Rooms.room_id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    # Kiểm tra phòng còn slot
    if room.current_people >= room.max_people:
        raise HTTPException(status_code=400, detail="Room is full")

    # Tạo rental
    rent = RentalInformation(
        account_id=student.account_id,
        room_id=room.room_id,
        room_rental_date=datetime.now()
    )
    db.add(rent)

    # Cập nhật số người hiện tại trong phòng
    room.current_people += 1

    db.commit()
    db.refresh(rent)

    return {
        "rental_id": rent.account_id,
        "student": {
            "account_id": student.account_id,
            "fullname": account.fullname,
            "student_code": account.username,
            "class": student.class_name
        },
        "room": {
            "room_id": room.room_id,
            "current_people": room.current_people,
            "max_people": room.max_people
        },
        "room_rental_date": rent.room_rental_date
    }


@router.get("/rent/list", response_model=List[RentInfo])
async def list_active_rentals(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)],
):
    query = db.query(ViewRentalInformation)

    if not query:
        raise 
    return query.all()

@router.delete("/rent-delete/{account_id}")
async def delete_rent(
    account_id: str,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)]
):
    # Lấy hợp đồng thuê theo account_id
    rent = db.query(RentalInformation).filter(RentalInformation.account_id == account_id).first()
    if not rent:
        raise HTTPException(status_code=404, detail="Rent not found")

    # Cập nhật số người hiện tại trong phòng
    if rent.room_id:
        room = db.query(Rooms).filter(Rooms.room_id == rent.room_id).first()
        if room and room.current_people > 0:
            room.current_people -= 1

    # Xóa hợp đồng thuê
    db.delete(rent)
    db.commit()
    return {"detail": f"Hợp đồng đã được xóa thành công"}

# ============================================================
# UTILITIES MANAGEMENT
# ============================================================
@router.get("/utility/all", response_model=List[UtilitySchema])
async def get_all_utilities(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)],
):
    query  = db.query(ViewUtility).all()
    
    if not query:
        raise HTTPException(status_code=404, detail="No utility records found")
    
    return query


@router.post("/utility/create", response_model=UtilitySchema)
async def create_utility(
    utility_in: UtilityCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)],
):
    room_exists = db.query(ViewRooms).filter_by(room_id=utility_in.room_id).first()
    if not room_exists:
        raise HTTPException(status_code=404, detail=f"Room {utility_in.room_id} does not exist")

    # Tính năm/tháng của bản ghi trước
    prev_month = utility_in.month - 1
    prev_year = utility_in.year
    if prev_month == 0:
        prev_month = 12
        prev_year -= 1

    # Lấy bản ghi utility của tháng trước
    prev_utility = db.query(Utility).filter_by(
        year=prev_year,
        month=prev_month,
        room_id=utility_in.room_id
    ).first()

    if prev_utility:
        num_electricity_old = prev_utility.num_electricity_new
        num_water_old = prev_utility.num_water_new
    else:
        # Nếu không có bản ghi tháng trước thì để 0
        num_electricity_old = 0.0
        num_water_old = 0.0

    # Kiểm tra số mới có lớn hơn số cũ không
    if utility_in.num_elec < num_electricity_old:
        raise HTTPException(status_code=400, detail=f"num_elec {utility_in.num_elec} cannot be smaller {num_electricity_old}")

    if utility_in.num_water < num_water_old:
        raise HTTPException(status_code=400, detail=f"num_water {utility_in.num_water} cannot be smaller {num_water_old}")


    # Tạo bản ghi mới
    new_utility = Utility(
        year=utility_in.year,
        month=utility_in.month,
        room_id=utility_in.room_id,
        num_electricity_old=num_electricity_old,
        num_electricity_new=utility_in.num_elec,
        num_water_old=num_water_old,
        num_water_new=utility_in.num_water
    )

    db.add(new_utility)
    ELECTRICITY_PRICE = 3000  # VNĐ/kWh
    WATER_PRICE = 20000       # VNĐ/m3

    electricity_used = new_utility.num_electricity_new - new_utility.num_electricity_old
    water_used = new_utility.num_water_new - new_utility.num_water_old
    curr_people = room_exists.current_people
    room_fee = room_exists.price_per_month  * curr_people
 


    electricity_fee = electricity_used * ELECTRICITY_PRICE
    water_fee = water_used * WATER_PRICE
    total_fee = room_fee + electricity_fee + water_fee

    # Kiểm tra xem đã có bản ghi fee chưa (tránh duplicate)
    existing_fee = db.query(Fee).filter_by(
        room_id=utility_in.room_id,
        year=utility_in.year,
        month=utility_in.month
    ).first()

    if existing_fee:
        # Nếu đã có, cập nhật lại
        existing_fee.room_fee = room_fee
        existing_fee.electricity_fee = electricity_fee
        existing_fee.water_fee = water_fee
        existing_fee.total_fee = total_fee
    else:
        # Nếu chưa có, tạo mới
        new_fee = Fee(
            room_id=utility_in.room_id,
            year=utility_in.year,
            month=utility_in.month,
            electricity_used = electricity_used,
            water_used = water_used,
            room_fee=room_fee,
            electricity_fee=electricity_fee,
            water_fee=water_fee,
            total_fee=total_fee
        )
        db.add(new_fee)
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

    # Tính fee

    return new_utility

@router.get("/fee/list", response_model=List[FeeInfo])
async def list_fees(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)]
):
    return db.query(ViewFee).all()

@router.get("/fee-unpaid")
async def list_fee_unpair(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)]
):
    return db.query(ViewFee).filter(~ViewFee.is_paid).all()

@router.get("/fee/{room_id}")
async def get_fees_by_room(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)],
    room_id: str
):
    records = db.query(ViewFee).filter(
        ViewFee.room_id == room_id
    ).order_by(
        desc(ViewFee.year), 
        desc(ViewFee.month)
    ).all()

    if not records:
        raise HTTPException(status_code=404, detail="No fee records found")
    
    result = []
    for r in records:
        result.append({
            "year": r.year,
            "month": r.month,
            "room_id": r.room_id,
            "electricity_used": r.electricity_used,
            "water_used": r.water_used,
            "room_fee": r.room_fee,
            "electricity_fee": r.electricity_fee,
            "water_fee": r.water_fee,
            "total_fee": r.total_fee,
            "is_paid": r.is_paid
        })
    
    return result

@router.delete("/fee-delete/{room_id}/{year}/{month}")
async def fee_delete(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)],
    room_id: str, year: int, month: int
):
    # --- Xóa Fee ---
    fee = db.query(Fee).filter(
        Fee.room_id == room_id,
        Fee.year == year,
        Fee.month == month
    ).first()

    if not fee:
        raise HTTPException(status_code=404, detail="Fee not found")

    # --- Xóa Utility ---
    utility = db.query(Utility).filter(
        Utility.room_id == room_id,
        Utility.year == year,
        Utility.month == month
    ).first()

    if utility:
        db.delete(utility)

    # Xóa fee cuối cùng
    db.delete(fee)
    db.commit()

    return {"message": "Fee & Utility deleted successfully"}

# ============================================================
# REQUEST
# ============================================================
@router.get("/request/all", response_model=List[RequestInfo])
async def list_request(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)]
):
    requests = db.query(ViewRequest).order_by(asc(ViewRequest.status)).all()
    return requests

@router.put("/request/{request_id}")
async def mark_request_processed(
    request_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[Account, Depends(get_current_manager)]
):
    # Lấy request theo id
    req = db.query(Request_Student).filter(Request_Student.request_id == request_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")
    
    # Đánh dấu đã xử lý
    req.status = True
    db.commit()
    db.refresh(req) 
    return req


