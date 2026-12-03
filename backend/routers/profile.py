from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from dependencies.auth import get_current_user

from database import get_db
from schemas.profile import (
    ProfileResponse,
    ProfileCreate,
    ProfileMessageResponse,
    ProfileUpdate
)

router = APIRouter(
    prefix="/users",
    tags=["Profile"]
)


@router.get("/profile", response_model=ProfileResponse)
def get_user_profile(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user_id = current_user["id"]

    sql = text("""
        SELECT
            a.id,
            a.user_id,
            COALESCE(a.first_name, '') AS first_name,
            COALESCE(a.last_name, '') AS last_name,
            COALESCE(a.phone, '') AS phone,
            COALESCE(a.address, '') AS address,
            COALESCE(a.bio, '') AS bio,
            COALESCE(b.link_fb, '') AS link_fb,
            COALESCE(b.link_x, '') AS link_x,
            COALESCE(b.link_linkedin, '') AS link_linkedin,
            COALESCE(b.link_ig, '') AS link_ig,
            COALESCE(b.link_github, '') AS link_github
        FROM user_profiles a
        LEFT JOIN user_social_links b
            ON b.user_id = a.user_id
        WHERE a.user_id = :user_id
        LIMIT 1
    """)

    result = db.execute(sql, {"user_id": user_id})
    profile = result.mappings().first()

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Profile tidak ditemukan"
        )

    return profile

@router.post("/profile")
def create_profile(
    profile: ProfileCreate,
    db: Session = Depends(get_db)
):
    try:
        sql_profile = text("""
            INSERT INTO user_profiles (
                user_id,
                first_name,
                last_name,
                phone,
                address,
                bio
            )
            VALUES (
                :user_id,
                :first_name,
                :last_name,
                :phone,
                :address,
                :bio
            ) ; 
        """)
        sql_social_links = text(""" 
            INSERT INTO user_social_links (
                user_id,
                link_fb,
                link_x,
                link_linkedin,
                link_ig,
                link_github

            )
            VALUES (
                :user_id,
                :link_fb,
                :link_x,
                :link_linkedin,
                :link_ig,
                :link_github
            );
        """)

        # Ambil data dari schema
        data = profile.model_dump()

         # Insert ke tabel pertama
        result_profile = db.execute(
            sql_profile,
            {
                "user_id": data["user_id"],
                "first_name": data["first_name"],
                "last_name": data["last_name"],
                "phone": data["phone"],
                "address": data["address"],
                "bio": data["bio"]
            }
        )
        # Insert ke tabel kedua
        result_social = db.execute(
            sql_social_links,
            {
                "user_id": data["user_id"],
                "link_fb": data["link_fb"],
                "link_x": data["link_x"],
                "link_linkedin": data["link_linkedin"],
                "link_ig": data["link_ig"],
                "link_github": data["link_github"]
            }
        )

        # Simpan kedua transaksi
        db.commit()

        return {
            "detail": {
                "status": 201,
                "message": "Data berhasil disimpan",
                "data": {
                    "profile_rows": result_profile.rowcount,
                    "social_rows": result_social.rowcount
                }
            }
        }

    except Exception as e:
        db.rollback()

        # print("ERROR POST PROFILE:", repr(e))

        raise HTTPException(
            status_code=500, # ini yang muncul di return api nya , bukan message
            detail={
                "status": 500,
                "message": "Gagal menyimpan data",
                "error": str(e)
            }
        )

@router.post("/profile/{user_id}")
def create_profile(
    profile: ProfileCreate,
    db: Session = Depends(get_db)
):
    try:
        sql_profile = text("""
            INSERT INTO user_profiles (
                user_id,
                first_name,
                last_name,
                phone,
                address,
                bio
            )
            VALUES (
                :user_id,
                :first_name,
                :last_name,
                :phone,
                :address,
                :bio
            ) ; 
        """)
        sql_social_links = text(""" 
            INSERT INTO user_social_links (
                user_id,
                link_fb,
                link_x,
                link_linkedin,
                link_ig,
                link_github

            )
            VALUES (
                :user_id,
                :link_fb,
                :link_x,
                :link_linkedin,
                :link_ig,
                :link_github
            );
        """)

        # Ambil data dari schema
        data = profile.model_dump()

         # Insert ke tabel pertama
        result_profile = db.execute(
            sql_profile,
            {
                "user_id": data["user_id"],
                "first_name": data["first_name"],
                "last_name": data["last_name"],
                "phone": data["phone"],
                "address": data["address"],
                "bio": data["bio"]
            }
        )
        # Insert ke tabel kedua
        result_social = db.execute(
            sql_social_links,
            {
                "user_id": data["user_id"],
                "link_fb": data["link_fb"],
                "link_x": data["link_x"],
                "link_linkedin": data["link_linkedin"],
                "link_ig": data["link_ig"],
                "link_github": data["link_github"]
            }
        )

        # Simpan kedua transaksi
        db.commit()

        return {
            "detail": {
                "status": 201,
                "message": "Data berhasil disimpan",
                "data": {
                    "profile_rows": result_profile.rowcount,
                    "social_rows": result_social.rowcount
                }
            }
        }

    except Exception as e:
        db.rollback()

        # print("ERROR POST PROFILE:", repr(e))

        raise HTTPException(
            status_code=500, # ini yang muncul di return api nya , bukan message
            detail={
                "status": 500,
                "message": "Gagal menyimpan data",
                "error": str(e)
            }
        )