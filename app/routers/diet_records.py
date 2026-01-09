from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models import DietRecord
from app.schemas import DietRecordCreate
from app.auth import get_current_user

router = APIRouter(
    prefix="/api/diet-records",
    tags=["Diet Records"]
)


def get_current_user_id(current_user=Depends(get_current_user)):
    """
    get user id from JWT
    """
    return current_user.id

@router.post("/add-meal")
def add_meal(
    record: DietRecordCreate,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    
    new_row = DietRecord(
        user_id=user_id,
        meal_type=record.meal_type,
        food_item=record.food_item,
        calories=record.calories,
        created_at=datetime.utcnow()
    )


    db.add(new_row)
    db.commit()
    db.refresh(new_row)


    return {
        "message": "Meal saved successfully",
        "record_id": new_row.id
    }

@router.get("/my-meals")
def get_my_meals(
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """
    Get all diet records of the currently logged-in user
    """
    records = (
        db.query(DietRecord)
        .filter(DietRecord.user_id == user_id)
        .order_by(DietRecord.created_at.desc())
        .all()
    )

    # 格式化输出
    return [
        {
            "meal_type": r.meal_type,
            "food_item": r.food_item,
            "calories": r.calories,
            "created_at": r.created_at.isoformat()
        }
        for r in records
    ]