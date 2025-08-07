from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.core.security import create_access_token, verify_password
from pydantic import BaseModel
import hashlib

router = APIRouter()

class BarcodeLoginRequest(BaseModel):
    barcode: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str

class BarcodeLoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

def generate_user_barcode(user_id: int, username: str) -> str:
    """Generate a unique barcode for a user"""
    # Combine user_id and username for uniqueness
    data = f"USER_{user_id}_{username}"
    # Create hash for barcode
    barcode = hashlib.md5(data.encode()).hexdigest()[:12].upper()
    return f"AGV{barcode}"

def parse_barcode(barcode: str) -> dict:
    """Parse barcode to extract user information"""
    try:
        # Remove AGV prefix if exists
        if barcode.startswith("AGV"):
            barcode = barcode[3:]
        
        # For now, we'll try to match the barcode directly
        # In a real system, you might decode the barcode to get user_id
        return {"barcode_hash": barcode}
    except Exception as e:
        raise HTTPException(status_code=400, detail="Invalid barcode format")

@router.post("/barcode-login", response_model=BarcodeLoginResponse)
async def barcode_login(request: BarcodeLoginRequest, db: Session = Depends(get_db)):
    """
    Login using barcode scanning
    """
    try:
        # Parse the barcode
        parsed_data = parse_barcode(request.barcode)
        
        # Find user by recreating barcode for all users and matching
        users = db.query(User).all()
        matched_user = None
        
        for user in users:
            user_barcode = generate_user_barcode(user.id, user.username)
            if user_barcode == request.barcode or user_barcode[3:] == parsed_data.get("barcode_hash"):
                matched_user = user
                break
        
        if not matched_user:
            raise HTTPException(
                status_code=401,
                detail="Invalid barcode. User not found."
            )
        
        # Create access token
        access_token = create_access_token(data={"sub": matched_user.username})
        
        return BarcodeLoginResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse(
                id=matched_user.id,
                username=matched_user.username,
                email=matched_user.email
            )
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Login failed: {str(e)}")

@router.get("/generate-barcode/{user_id}")
async def generate_barcode_for_user(user_id: int, db: Session = Depends(get_db)):
    """
    Generate barcode for a specific user (for testing or admin purposes)
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    barcode = generate_user_barcode(user.id, user.username)
    
    return {
        "user_id": user.id,
        "username": user.username,
        "barcode": barcode,
        "message": "Use this barcode for login via scanner"
    }
