#整合 根据Token查询用户，返回用户
from fastapi import Header, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from config.db_conf import get_db
from crud import users

async def get_current_user(
        authorization:str = Header(...,alias="Authorization"),
        db:AsyncSession = Depends(get_db)
):
    token = authorization
    print(f"使用的 token: '{token}'")
    user = await users.get_user_by_token(db,token)
    print(f"查询到的用户: {user}")

    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效的令牌或已经过期的令牌")

    return user
