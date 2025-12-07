from fastapi import Depends, HTTPException, status
from app.routers.authenticate import get_current_active_user
from app.models import Account

def get_current_manager(current_user: Account = Depends(get_current_active_user)):
    if not current_user.manager:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized as manager"
        )
    return current_user


def get_current_student(current_user: Account = Depends(get_current_active_user)):
    if not current_user.student:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized as student"
        )
    return current_user
