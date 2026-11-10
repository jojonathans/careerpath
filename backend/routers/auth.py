from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text

from database import get_db
from schemas.auth import LoginRequest, LoginResponse
from utils.security import verify_password, create_access_token
from config import JWT_EXPIRE_HOURS


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post("/login", response_model=LoginResponse)
def login(
    payload: LoginRequest,
    db: Session = Depends(get_db)
):
    # 1. Cari user berdasarkan email
    sql = text("""
                SELECT
                    id,
                    email,
                    password_hash,
                    is_active
                FROM user
                WHERE email = :email
                LIMIT 1
            """)
    
    user = db.execute(
        sql,
        {
            "email": payload.email
        }
    ).mappings().first()

    # 2. Periksa email dan password
    if not user or not verify_password(
        payload.password,
        user["password_hash"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Email atau password salah"
        )

    # 3. Periksa status user
    if not user["is_active"]:
        raise HTTPException(
            status_code=403,
            detail="Akun tidak aktif"
        )

    # 4. Buat JWT
    token = create_access_token(user["id"])

    # 5. Kirim response
    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": user["id"],
        "expires_in": JWT_EXPIRE_HOURS * 3600
    }