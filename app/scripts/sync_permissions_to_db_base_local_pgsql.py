#!/usr/bin/env python3
"""
权限枚举同步脚本：将 backend/app/enums/permissions.py 中的权限枚举同步到数据库 permissions 表
核心功能：
1. 读取枚举中的所有系统权限
2. 对比数据库现有权限，实现「新增+更新」（不删除手动添加的权限）
3. 标记枚举权限为「系统内置」，避免误编辑/删除
4. 按权限代码自动分类（如 user:xxx 归为 user_management）
backend/app/scripts/sync_permissions_to_db.py
上次更新：2025/12/1
"""

import asyncio
from typing import Dict, List, Tuple
from sqlalchemy import text  # 【修复】导入 text 函数，用于包装原生SQL
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# 导入项目核心配置和模型
from app.core.config import settings
from app.db.models.permission import Permission  # 数据库权限模型
from app.enums.permissions import PermissionCode  # 权限枚举类


# ------------------------------
# 1. 初始化数据库会话（与项目配置保持一致）
# ------------------------------
def create_async_db_session() -> sessionmaker[AsyncSession]:
    """
    创建异步数据库会话工厂
    复用项目 settings 中的数据库配置，避免硬编码
    """
    # 初始化异步引擎（与 DI 容器中的配置一致）
    async_engine = create_async_engine(
        str(settings.SQLALCHEMY_DATABASE_URI),
        echo=False,  # 生产环境可设为 False，避免日志冗余
        pool_pre_ping=settings.DB_POOL_PRE_PING,
        pool_size=settings.DB_POOL_SIZE,
        max_overflow=settings.DB_MAX_OVERFLOW,
        pool_recycle=settings.DB_POOL_RECYCLE,
    )

    # 创建会话工厂（每次调用生成新会话）
    async_session_factory = sessionmaker(
        bind=async_engine,
        class_=AsyncSession,
        expire_on_commit=False,  # 提交后不失效数据，提升性能
        autoflush=False,  # 关闭自动刷新，减少数据库交互
    )
    return async_session_factory


# ------------------------------
# 2. 核心逻辑：读取枚举权限
# ------------------------------
def get_enum_permissions() -> List[Dict]:
    """
    从 PermissionCode 枚举中读取所有权限，转换为数据库模型可用的格式
    返回格式：[{code, name, description, category, is_system, is_active}, ...]
    """
    enum_perms = []
    for perm_enum in PermissionCode.get_all():
        # 按权限代码前缀自动分类（如 user:read → 分类为 user_management）
        perm_code = perm_enum.value
        category = perm_code.split(":")[0] + "_management" if ":" in perm_code else "general"

        enum_perms.append({
            "code": perm_code,
            "name": perm_enum.display_name,  # 枚举中的显示名称映射到模型的 name 字段
            "description": perm_enum.description,
            "category": category,  # 自动分类，便于前端展示
            "is_system": True,  # 枚举权限标记为「系统内置」，禁止手动删除
            "is_active": True  # 枚举权限默认激活
        })
    return enum_perms


# ------------------------------
# 3. 核心逻辑：对比并同步权限到数据库
# ------------------------------
async def sync_permissions(session: AsyncSession) -> Tuple[int, int]:
    """
    对比枚举权限与数据库权限，执行同步操作
    逻辑：
    - 数据库中存在的枚举权限：更新 name/description/category（允许枚举更新后同步）
    - 数据库中不存在的枚举权限：新增到数据库
    - 数据库中手动添加的非枚举权限：不处理（仅同步枚举中的权限）

    参数：
        session: 异步数据库会话（带事务上下文）
    返回：
        (新增权限数量, 更新权限数量)
    """
    # 步骤1：读取枚举权限和数据库现有权限
    enum_perms = get_enum_permissions()
    enum_perm_codes = {perm["code"] for perm in enum_perms}  # 枚举权限代码集合（用于快速对比）

    # 步骤2：查询数据库中所有权限（按 code 分组，便于查找）
    # 【修复】使用 sqlalchemy.text() 包装原生SQL字符串
    db_perms_query = await session.execute(
        text("SELECT code, name, description, category FROM permissions")
    )
    db_perms = db_perms_query.mappings().all()  # 映射为字典列表
    db_perm_map: Dict[str, dict] = {perm["code"]: perm for perm in db_perms}

    # 步骤3：初始化统计变量
    added_count = 0  # 新增权限数
    updated_count = 0  # 更新权限数

    # 步骤4：遍历枚举权限，执行新增/更新
    for enum_perm in enum_perms:
        perm_code = enum_perm["code"]

        # 情况A：数据库中不存在该枚举权限 → 新增
        if perm_code not in db_perm_map:
            new_perm = Permission(**enum_perm)  # 直接用枚举数据创建模型实例
            session.add(new_perm)
            added_count += 1
            print(f"✅ 新增权限：code={perm_code}, name={enum_perm['name']}")

        # 情况B：数据库中存在该枚举权限 → 检查是否需要更新（仅当字段不一致时更新）
        else:
            db_perm = db_perm_map[perm_code]
            # 需要更新的字段：name/description/category（这三个字段可能从枚举中变更）
            need_update = False
            if db_perm["name"] != enum_perm["name"]:
                need_update = True
            if db_perm["description"] != enum_perm["description"]:
                need_update = True
            if db_perm["category"] != enum_perm["category"]:
                need_update = True

            # 执行更新（仅更新需要变更的字段）
            if need_update:
                # 【修复】使用 text() 包装更新SQL
                await session.execute(
                    text("""
                    UPDATE permissions 
                    SET name = :name, description = :description, category = :category, updated_at = NOW()
                    WHERE code = :code
                    """),
                    {
                        "name": enum_perm["name"],
                        "description": enum_perm["description"],
                        "category": enum_perm["category"],
                        "code": perm_code
                    }
                )
                updated_count += 1
                print(f"🔄 更新权限：code={perm_code}（name/description/category 已同步）")

    # 步骤5：提交事务（确保所有操作原子性）
    await session.commit()
    return added_count, updated_count


# ------------------------------
# 4. 脚本入口：整合所有逻辑
# ------------------------------
async def main():
    """
    脚本主函数：初始化会话 → 执行同步 → 输出结果
    """
    print("=" * 60)
    print("📌 开始同步权限枚举到数据库（app/enums/permissions.py → permissions 表）")
    print("=" * 60)

    try:
        # 步骤1：创建数据库会话工厂
        async_session_factory = create_async_db_session()

        # 步骤2：进入事务上下文，执行同步
        async with async_session_factory() as session:
            async with session.begin():  # 自动管理事务（成功提交，失败回滚）
                added, updated = await sync_permissions(session)

        # 步骤3：输出同步结果
        print("=" * 60)
        print("🎉 权限同步完成！")
        print(f"📊 统计：新增权限 {added} 个，更新权限 {updated} 个")
        print(f"⚠️  提示：仅同步枚举中的权限，不删除数据库中手动添加的非枚举权限")
        print("=" * 60)

    except Exception as e:
        # 捕获异常并友好提示（避免脚本崩溃时输出冗余堆栈）
        print("=" * 60)
        print(f"❌ 权限同步失败！错误原因：{str(e)[:200]}")  # 仅显示前200字符，避免日志过长
        print("⚠️  请检查：1. 数据库连接是否正常 2. 枚举类格式是否正确 3. 模型字段是否匹配")
        print("=" * 60)
        raise  # 重新抛出异常（便于调试时查看完整堆栈）


# ------------------------------
# 5. 执行脚本（仅当直接运行时触发）
# ------------------------------
if __name__ == "__main__":
    # 运行异步主函数（与项目异步环境保持一致）
    asyncio.run(main())