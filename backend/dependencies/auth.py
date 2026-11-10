import jwt

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy import text

from database import get_db
from config import JWT_SECRET_KEY, JWT_ALGORITHM

#Ini digunakan FastAPI untuk membaca token dari HTTP header.
security = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):

    # 1. Pastikan token dikirim
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Token tidak ditemukan"
        )

    # 2. Ambil token
    token = credentials.credentials

    # 3. Validasi JWT
    try:
        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM]
        )

        user_id = int(payload.get("sub"))

    except (jwt.InvalidTokenError, TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Token tidak valid atau sudah expired"
        )

    # 4. Periksa apakah user masih ada dan aktif
    user = db.execute(
        text("""
            SELECT id, email, is_active
            FROM users
            WHERE id = :user_id
            LIMIT 1
        """),
        {
            "user_id": user_id
        }
    ).mappings().first()

    if not user or not user["is_active"]:
        raise HTTPException(
            status_code=401,
            detail="User tidak ditemukan atau tidak aktif"
        )

    # 5. Kembalikan identitas user
    return dict(user)