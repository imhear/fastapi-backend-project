"""
超级用户初始化脚本：创建系统第一个超级用户（从config.py读取配置）
核心逻辑：
1. 检查超级用户是否已存在（避免重复创建）
2. 不存在则创建（密码加密存储，标记is_superuser=True）
3. 存在则提示，不执行重复操作
backend/app/scripts/init_superuser.py
"""
import asyncio
from typing import Optional
from app.core.config import settings
from app.core.security import get_password_hash  # 复用密码加密工具（已上传）
from app.db.models.user import User  # 复用用户模型（已上传）
from app.di.container import Container  # 复用DI容器的数据库连接（已上传）
from sqlalchemy import select


async def init_superuser():
    """初始化超级用户：从环境变量读取配置，创建或跳过"""
    print("=" * 60)
    print("📌 开始初始化系统超级用户")
    print(f"ℹ️  配置信息：邮箱={settings.FIRST_SUPERUSER}，密码=***（从.env读取）")
    print("=" * 60)

    # 初始化DI容器，复用项目的数据库连接配置
    container = Container()
    session = await container.async_db()
    try:
        # 步骤1：检查超级用户是否已存在
        result = await session.execute(
            select(User).where(User.email == settings.FIRST_SUPERUSER)
        )
        existing_user: Optional[User] = result.scalar_one_or_none()

        if existing_user:
            # 情况1：用户已存在，提示并退出
            print(f"ℹ️  超级用户已存在：{settings.FIRST_SUPERUSER}（ID：{existing_user.id}）")
            print(f"⚠️  跳过创建，若需重置密码，请手动修改数据库或使用密码重置功能")
            return

        # 步骤2：用户不存在，创建超级用户
        hashed_password = get_password_hash(settings.FIRST_SUPERUSER_PASSWORD)
        superuser = User(
            email=settings.FIRST_SUPERUSER,
            username=settings.FIRST_SUPERUSER.split("@")[0],  # 用邮箱前缀作为用户名
            hashed_password=hashed_password,
            is_superuser=True,  # 标记为超级用户（拥有所有权限）
            is_active=True,     # 默认激活
            full_name="系统超级管理员"  # 默认全名
        )

        # 步骤3：提交到数据库
        session.add(superuser)
        await session.commit()
        print(f"🎉 超级用户创建成功！")
        print(f"📋 登录信息：")
        print(f"   - 邮箱/用户名：{settings.FIRST_SUPERUSER}")
        print(f"   - 密码：{settings.FIRST_SUPERUSER_PASSWORD}（请妥善保管）")
        print(f"   - 用户ID：{superuser.id}")

    except Exception as e:
        # 异常处理：回滚事务，提示错误
        await session.rollback()
        print(f"❌ 超级用户创建失败！错误原因：{str(e)[:200]}")
        print("⚠️  请检查：")
        print("   1. 数据库连接是否正常（.env中的数据库配置是否正确）")
        print("   2. FIRST_SUPERUSER和FIRST_SUPERUSER_PASSWORD是否已配置")
        print("   3. 数据库users表是否已创建（可运行db_migrate脚本）")
        raise  # 重新抛出异常，便于调试
    finally:
        # 【新增】：关闭会话，释放资源
        await session.close()


if __name__ == "__main__":
    # 运行异步主函数（与项目异步环境保持一致）
    asyncio.run(init_superuser())