
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import RegisterRequest, LoginRequest, AuthResponse
from app.security import hash_password, verify_password


router = APIRouter(prefix="/auth", tags=["Authentication"])


# User Registration
@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED
)
def register(
    data: RegisterRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    email = str(data.email).lower().strip()
    username = data.username.strip()

    if db.query(User).filter(User.email == email).first():
        raise HTTPException(
            status_code=409,
            detail="Email is already registered."
        )

    if db.query(User).filter(User.username == username).first():
        raise HTTPException(
            status_code=409,
            detail="Username is already taken."
        )

    user = User(
        username=username,
        email=email,
        hashed_password=hash_password(data.password)
    )

    db.add(user)

    try:
        db.commit()
        db.refresh(user)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Could not create account. Try another email or username."
        )

    request.session.clear()
    request.session["user_id"] = user.id

    return AuthResponse(
        message="Account created successfully.",
        username=user.username,
        email=user.email
    )


# User Login
@router.post("/login", response_model=AuthResponse)
def login(
    data: LoginRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    email = str(data.email).lower().strip()

    user = db.query(User).filter(User.email == email).first()

    if not user or not verify_password(
        data.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    request.session.clear()
    request.session["user_id"] = user.id

    return AuthResponse(
        message="Login successful.",
        username=user.username,
        email=user.email
    )


# User Logout
@router.post("/logout")
def logout(request: Request):
    request.session.clear()

    return {
        "message": "Logged out successfully."
    }


# Current Logged-in User
@router.get("/me", response_model=AuthResponse)
def get_current_user(
    request: Request,
    db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")

    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Please log in first."
        )

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        request.session.clear()
        raise HTTPException(
            status_code=401,
            detail="User session is invalid."
        )

    return AuthResponse(
        message="User authenticated.",
        username=user.username,
        email=user.email
    )
