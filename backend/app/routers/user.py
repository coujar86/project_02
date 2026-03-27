from fastapi import APIRouter, Request, Response, HTTPException, Depends
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession
from app.auth.dependencies import set_auth_cookies, get_user_id
from app.db.database import get_db, get_redis
from app.db.schemas import UserLogin, UserRead, UserCreate
from app.services.user import UserService


router = APIRouter(prefix="/users", tags=["User"])


@router.get("/me", response_model=UserRead)
async def get_user(
    user_id: int = Depends(get_user_id), db: AsyncSession = Depends(get_db)
):
    return await UserService.get_user(db, user_id)


@router.post("/signup", response_model=UserRead)
async def signup(user: UserCreate, db: AsyncSession = Depends(get_db)):
    db_user = await UserService.signup(db, user)
    return db_user


@router.post("/login", response_model=UserRead)
async def login(
    response: Response,
    user: UserLogin,
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    db_user, access_token, refresh_token = await UserService.login(db, redis, user)
    set_auth_cookies(response, access_token, refresh_token)
    return db_user


@router.post("/logout")
async def logout(
    request: Request, response: Response, redis: Redis = Depends(get_redis)
):
    refresh_token = request.cookies.get("refresh_token")
    await UserService.logout(redis, refresh_token)

    response.delete_cookie(key="access_token", path="/")
    response.delete_cookie(key="refresh_token", path="/")
    return {"status": "logout success"}


@router.post("/refresh")
async def refresh(
    request: Request, response: Response, redis: Redis = Depends(get_redis)
):
    try:
        old_refresh_token = request.cookies.get("refresh_token")
        access_token, refresh_token = await UserService.rotate_refresh_token(
            redis, old_refresh_token
        )

        set_auth_cookies(response, access_token, refresh_token)
        return {"status": "refresh success"}

    except HTTPException:
        response.delete_cookie(key="access_token", path="/")
        response.delete_cookie(key="refresh_token", path="/")
        raise
