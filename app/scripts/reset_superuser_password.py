# app/scripts/reset_superuser_password.py（项目根目录，执行一次即可）
import asyncio
from app.core.config import settings
from app.core.security import get_password_hash
from app.di.container import Container
from app.db.repositories.user_repository import UserRepository


async def reset_superuser():
    container = Container()
    async_db = await container.async_db()  # 获取异步会话
    repo = UserRepository(async_db)

    # 查找超级用户（按邮箱）
    user = await repo.get_by_email(settings.FIRST_SUPERUSER)
    if not user:
        print("超级用户不存在，无需重置")
        return

    # 重置密码（使用新的加密逻辑）
    new_password = "your-new-superuser-password"  # 替换为实际密码
    user.hashed_password = get_password_hash(new_password)

    # 保存修改
    async with async_db.begin():
        await repo.update(user)
    print(f"超级用户密码已重置为：{new_password}")


if __name__ == "__main__":
    asyncio.run(reset_superuser())