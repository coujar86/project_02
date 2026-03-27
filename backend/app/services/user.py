import jwt
from fastapi import HTTPException
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import User
from app.db.crud import UserCrud, TopicCrud
from app.db.schemas import UserLogin, UserCreate, UserRead
from app.auth.password import hash_password, verify_password
from app.auth.jwt_handler import (
    create_token_context,
    create_tokens,
    verify_refresh_token,
)
from app.auth.session_store import (
    store_refresh_session,
    verify_refresh_session,
    delete_refresh_session,
    rotate_session,
)
from app.core.membership_manager import MembershipManager


class UserService:
    @staticmethod
    async def get_user(db: AsyncSession, user_id: int) -> UserRead:
        db_user = await UserCrud.get_by_id(db, user_id=user_id)
        if not db_user:
            raise HTTPException(detail="사용자를 찾을 수 없습니다.", status_code=404)
        return await UserService._build_user_read(db, db_user)

    @staticmethod
    async def signup(db: AsyncSession, user: UserCreate) -> UserRead:
        if await UserCrud.get_by_username(db, username=user.username):
            raise HTTPException(
                detail="이미 사용 중인 사용자 이름입니다.", status_code=400
            )
        if await UserCrud.get_by_email(db, email=user.email):
            raise HTTPException(detail="이미 사용 중인 이메일입니다.", status_code=400)

        hashed_pw = hash_password(user.password)
        user_info = UserCreate(
            username=user.username, email=user.email, password=hashed_pw
        )
        try:
            db_user = await UserCrud.create(db, user=user_info)
            await db.commit()
            await db.refresh(db_user)
            return await UserService._build_user_read(db, db_user)
        except Exception:
            await db.rollback()
            raise HTTPException(
                detail="회원가입 처리 중 오류가 발생했습니다.", status_code=500
            )

    @staticmethod
    async def login(
        db: AsyncSession, redis: Redis, user: UserLogin
    ) -> tuple[UserRead, str, str]:
        db_user = await UserCrud.get_by_email(db, email=user.email)
        if not db_user or not verify_password(user.password, db_user.password):
            raise HTTPException(
                detail="잘못된 이메일 또는 비밀번호입니다.", status_code=401
            )

        jti, now, refresh_exp = create_token_context()
        access_token, refresh_token = create_tokens(
            user_id=db_user.user_id, jti=jti, now=now, refresh_exp=refresh_exp
        )

        await store_refresh_session(redis, user_id=db_user.user_id, jti=jti, now=now)

        return (
            await UserService._build_user_read(db, db_user),
            access_token,
            refresh_token,
        )

    @staticmethod
    async def logout(redis: Redis, refresh_token: str | None = None) -> bool:
        if refresh_token is None:
            return False

        try:
            user_id, jti = verify_refresh_token(refresh_token)
        except jwt.InvalidTokenError:
            return False

        if not await verify_refresh_session(redis, user_id=user_id, jti=jti):
            return False

        return await delete_refresh_session(redis, user_id=user_id, jti=jti)

    @staticmethod
    async def rotate_refresh_token(
        redis: Redis, refresh_token: str | None = None
    ) -> tuple[str, str]:
        if refresh_token is None:
            raise HTTPException(detail="토큰이 유효하지 않음", status_code=401)

        try:
            user_id, old_jti = verify_refresh_token(refresh_token)
        except jwt.InvalidTokenError:
            raise HTTPException(detail="토큰 검증 오류", status_code=401)

        new_jti, now, new_refresh_exp = create_token_context()
        if not await rotate_session(
            redis, user_id=user_id, old_jti=old_jti, new_jti=new_jti, now=now
        ):
            raise HTTPException(
                detail="토큰이 유효하지 않거나 이미 사용됨", status_code=401
            )

        new_access_token, new_refresh_token = create_tokens(
            user_id=user_id, jti=new_jti, now=now, refresh_exp=new_refresh_exp
        )
        return new_access_token, new_refresh_token

    @staticmethod
    async def _build_user_read(db: AsyncSession, user: User) -> UserRead:
        post_count = await TopicCrud.count_by_user_id(db, user_id=user.user_id)
        post_limit = await MembershipManager.get_user_post_limit(user)

        return UserRead(
            user_id=user.user_id,
            username=user.username,
            email=user.email,
            password=user.password,
            membership_level=user.membership_level,
            created_at=user.created_at,
            post_count=post_count,
            post_limit=post_limit,
        )
