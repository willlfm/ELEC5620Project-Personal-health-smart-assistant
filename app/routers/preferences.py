from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models import UserPreference
from app.schemas import PreferenceSetRequest, PreferenceResponse
from app.auth import get_current_user

router = APIRouter(
    prefix="/api/preferences",
    tags=["User Preferences"]
)

def get_current_user_id(current_user=Depends(get_current_user)):
    """
    get user id from JWT
    """
    return current_user.id

@router.post("/set")
def set_preference(
    pref: PreferenceSetRequest,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):


    existing = (
        db.query(UserPreference)
        .filter(UserPreference.user_id == user_id)
        .first()
    )

    if existing:
   
        existing.goal_mode = pref.goal_mode
        existing.target_weight_kg = pref.target_weight_kg
        existing.notes = pref.notes
        existing.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(existing)

        return {
            "message": "Preferences updated",
            "preference_id": existing.id
        }

    else:

        new_pref = UserPreference(
            user_id=user_id,
            goal_mode=pref.goal_mode,
            target_weight_kg=pref.target_weight_kg,
            notes=pref.notes,
            updated_at=datetime.utcnow()
        )

        db.add(new_pref)
        db.commit()
        db.refresh(new_pref)

        return {
            "message": "Preferences saved",
            "preference_id": new_pref.id
        }

@router.get("/me", response_model=PreferenceResponse)
def get_my_preference(
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):


    pref = (
        db.query(UserPreference)
        .filter(UserPreference.user_id == user_id)
        .first()
    )

    if not pref:
        return PreferenceResponse(
            goal_mode="not_set",
            target_weight_kg=None,
            notes="No preference saved yet",
            updated_at=datetime.utcnow().isoformat()
        )

    return PreferenceResponse(
        goal_mode=pref.goal_mode,
        target_weight_kg=pref.target_weight_kg,
        notes=pref.notes,
        updated_at=pref.updated_at.isoformat() if pref.updated_at else ""
    )
