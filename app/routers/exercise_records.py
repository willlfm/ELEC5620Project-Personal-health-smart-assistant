from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models import ExerciseRecord
from app.schemas import ExerciseRecordCreate, ExerciseRecordResponse
from app.auth import get_current_user

router = APIRouter(
    prefix="/api/exercise-records",
    tags=["Exercise Records"]
)


def get_current_user_id(current_user=Depends(get_current_user)):
    """
    get user id from JWT
    """
    return current_user.id

@router.post("/add")
def add_exercise(
    record: ExerciseRecordCreate,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """record an exercise"""
    new_exercise = ExerciseRecord(
        user_id=user_id,
        exercise_type=record.exercise_type,
        duration_min=record.duration_min,
        calories_burned=record.calories_burned,
        created_at=datetime.utcnow()
    )

    db.add(new_exercise)
    db.commit()
    db.refresh(new_exercise)

    return {
        "message": "Exercise record saved successfully",
        "exercise_id": new_exercise.id
    }

@router.get("/all", response_model=list[ExerciseRecordResponse])
def get_all_exercises(
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """get all exercise records of the current user"""
    exercises = (
        db.query(ExerciseRecord)
        .filter(ExerciseRecord.user_id == user_id)
        .order_by(ExerciseRecord.created_at.desc())
        .all()
    )


    return [
        ExerciseRecordResponse(
            exercise_type=e.exercise_type,
            duration_min=e.duration_min,
            calories_burned=e.calories_burned,
            created_at=e.created_at.isoformat()
        )
        for e in exercises
    ]