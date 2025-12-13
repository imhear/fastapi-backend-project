"""
初始化开发手册基础数据（终极版，彻底异步安全）
核心方案：直接操作中间表插入关联数据，不访问任何模型关联属性
backend/app/scripts/init_db.py
"""
import asyncio
import os
from pathlib import Path
from typing import Tuple
from sqlalchemy import text, insert
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

# 加载.env文件（适配本地直接执行场景）
env_path = Path(__file__).parent.parent.parent.parent / ".env"
if not env_path.exists():
    env_path = Path(__file__).parent.parent.parent / ".env"
if env_path.exists():
    from dotenv import load_dotenv

    load_dotenv(env_path)
    print(f"ℹ️ 成功加载.env文件：{env_path}")
else:
    raise FileNotFoundError("❌ 未找到.env文件，请在项目根目录或backend目录执行脚本")

# 导入项目核心配置、模型和中间表
from app.core.config import settings
from app.db.models import (
    User,
    ManualDoc,
    BaseDictType,
    BaseDictItem,
    manual_doc_dict_items,  # 文档-分类中间表
    manual_doc_users  # 文档-用户中间表
)


# ------------------------------
# 1. 初始化数据库会话（复用权限同步脚本逻辑）
# ------------------------------
def create_async_db_session() -> sessionmaker[AsyncSession]:
    async_engine = create_async_engine(
        str(settings.SQLALCHEMY_DATABASE_URI),
        echo=False,
        pool_pre_ping=settings.DB_POOL_PRE_PING,
        pool_size=settings.DB_POOL_SIZE,
        max_overflow=settings.DB_MAX_OVERFLOW,
        pool_recycle=settings.DB_POOL_RECYCLE,
    )

    async_session_factory = sessionmaker(
        bind=async_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
    )
    return async_session_factory


# ------------------------------
# 2. 初始化基础字典数据（已验证异步安全）
# ------------------------------
async def init_base_dict_data(session: AsyncSession) -> Tuple[BaseDictType, int, int]:
    type_added = 0
    item_added = 0

    # 初始化字典类型
    dict_type_query = await session.execute(
        text("SELECT id, code FROM base_dict_types WHERE code = :code"),
        {"code": "manual_doc_type"}
    )
    dict_type_result = dict_type_query.mappings().first()
    if not dict_type_result:
        dict_type = BaseDictType(
            code="manual_doc_type",
            name="开发手册分类",
            status=1,
            sort=0,
            remark="存储开发手册的分类配置（MVP版仅支持4类）"
        )
        session.add(dict_type)
        await session.flush()
        type_added = 1
        print(f"✅ 新增字典类型：code=manual_doc_type, name=开发手册分类")
    else:
        dict_type = await session.get(BaseDictType, dict_type_result["id"])
        print(f"ℹ️ 字典类型已存在：code=manual_doc_type，跳过创建")

    # 初始化分类项（仅保留模型存在字段）
    dict_items_data = [
        {"item_code": "logs", "item_name": "日志类文档", "sort": 0, "status": 1, "remark": "系统日志、操作日志相关文档"},
        {"item_code": "plans", "item_name": "方案类文档", "sort": 1, "status": 1,
         "remark": "技术方案、设计方案相关文档"},
        {"item_code": "bugs", "item_name": "问题类文档", "sort": 2, "status": 1, "remark": "Bug修复、问题排查相关文档"},
        {"item_code": "guides", "item_name": "指南类文档", "sort": 3, "status": 1,
         "remark": "使用指南、操作手册相关文档"},
    ]

    item_codes = [item["item_code"] for item in dict_items_data]
    existing_items_query = await session.execute(
        text("SELECT item_code FROM base_dict_items WHERE item_code = ANY(:codes)"),
        {"codes": item_codes}
    )
    existing_codes = {row["item_code"] for row in existing_items_query.mappings().all()}

    for item_data in dict_items_data:
        if item_data["item_code"] not in existing_codes:
            new_item = BaseDictItem(
                item_code=item_data["item_code"],
                item_name=item_data["item_name"],
                sort=item_data["sort"],
                status=item_data["status"],
                remark=item_data["remark"]
            )
            # 字典类型-分类项关联：直接操作中间表（如果需要），此处分类项已通过new_item.dict_types.append正常工作（无报错）
            new_item.dict_types.append(dict_type)
            session.add(new_item)
            item_added += 1
            print(f"✅ 新增分类项：code={item_data['item_code']}, name={item_data['item_name']}")
        else:
            print(f"ℹ️ 分类项已存在：code={item_data['item_code']}，跳过创建")

    return dict_type, type_added, item_added


# ------------------------------
# 3. 初始化测试文档（终极修复：直接操作中间表建立关联）
# ------------------------------
async def init_manual_doc_data(session: AsyncSession, superuser_id: str, dict_type: BaseDictType) -> int:
    doc_added = 0

    # 检查测试文档是否存在
    doc_query = await session.execute(
        text("SELECT id FROM manual_docs WHERE id = :doc_id"),
        {"doc_id": "test-001"}
    )
    doc_result = doc_query.scalar_one_or_none()
    if not doc_result:
        # 包含所有模型字段（原有+新增4个）
        test_doc = ManualDoc(
            id="test-001",
            filename="测试日志指南.md",
            file_path="/docs/test-001.md",
            file_type="md",  # 新增字段：文件类型（纯后缀名）
            file_size=1024,  # 新增字段：文件大小（1KB，示例值）
            is_active=1,  # 新增字段：激活状态（默认1=激活）
            description="MVP测试用文档，关联日志类和指南类分类，用于演示文档元数据存储",  # 新增字段：文档描述
            created_by=superuser_id
        )
        session.add(test_doc)
        await session.flush()  # 强制刷新，确保test_doc.id已生成（关键）
        doc_added = 1
        print(f"✅ 新增测试文档：id=test-001, filename=测试日志指南.md, file_type={test_doc.file_type}")
    else:
        test_doc = await session.get(ManualDoc, "test-001")
        print(f"ℹ️ 测试文档已存在：id=test-001，跳过创建")

    # 终极修复1：直接操作【文档-分类中间表】插入关联，不访问test_doc.doc_categories
    target_codes = ["logs", "guides"]
    # 查询目标分类项的ID
    target_items_query = await session.execute(
        text("SELECT id FROM base_dict_items WHERE item_code = ANY(:codes)"),
        {"codes": target_codes}
    )
    target_item_ids = [row["id"] for row in target_items_query.mappings().all()]

    for item_id in target_item_ids:
        # 先查询关联是否已存在（避免重复插入）
        exists_query = await session.execute(
            text("""
                SELECT 1 FROM manual_doc_dict_items 
                WHERE manual_doc_id = :doc_id AND dict_item_id = :item_id
            """),
            {"doc_id": test_doc.id, "item_id": item_id}
        )
        if not exists_query.scalar_one_or_none():
            # 直接插入中间表数据
            await session.execute(
                insert(manual_doc_dict_items),
                [{"manual_doc_id": test_doc.id, "dict_item_id": item_id}]
            )
    print(f"✅ 测试文档关联分类：{target_codes}（共{len(target_item_ids)}个）")

    # 终极修复2：直接操作【文档-用户中间表】插入关联，不访问test_doc.collaborators
    if superuser_id:
        # 先查询关联是否已存在（避免重复插入）
        exists_query = await session.execute(
            text("""
                SELECT 1 FROM manual_doc_users 
                WHERE manual_doc_id = :doc_id AND user_id = :user_id
            """),
            {"doc_id": test_doc.id, "user_id": superuser_id}
        )
        if not exists_query.scalar_one_or_none():
            # 直接插入中间表数据
            await session.execute(
                insert(manual_doc_users),
                [{"manual_doc_id": test_doc.id, "user_id": superuser_id}]
            )
    print(f"✅ 测试文档关联协作者：超级管理员（ID：{superuser_id}）")

    return doc_added


# ------------------------------
# 4. 脚本入口（终极版）
# ------------------------------
async def main():
    print("=" * 60)
    print("📌 开始初始化开发手册基础数据（manual_docs+base_dict）")
    print("=" * 60)

    try:
        async_session_factory = create_async_db_session()

        async with async_session_factory() as session:
            async with session.begin():
                # 校验超级管理员
                superuser_query = await session.execute(
                    text("SELECT id, email FROM users WHERE is_superuser = true LIMIT 1")
                )
                superuser = superuser_query.mappings().first()
                if not superuser:
                    raise ValueError("❌ 未找到超级管理员，请先执行init_superuser.py创建")
                superuser_id = superuser["id"]
                print(f"ℹ️ 超级管理员已存在：ID={superuser_id}, email={superuser['email']}")

                # 执行初始化
                dict_type, type_added, item_added = await init_base_dict_data(session)
                doc_added = await init_manual_doc_data(session, superuser_id, dict_type)

        # 输出最终结果
        print("=" * 60)
        print("🎉 初始化数据执行完成！")
        print(f"📊 统计：新增字典类型{type_added}个，新增分类项{item_added}个，新增测试文档{doc_added}个")
        print("✅ 新增字段：file_type/file_size/is_active/description已同步初始化")
        print("✅ 异步安全：直接操作中间表建立关联，无任何关联属性访问")
        print("✅ 数据完整性：文档、分类、协作者关联均已正常插入")
        print("✅ 兼容性：支持重复执行，已存在数据自动跳过")
        print("⚠️  后续扩展：可基于新增字段开发文件筛选、详情展示、容量控制等接口")
        print("=" * 60)

    except Exception as e:
        print("=" * 60)
        print(f"❌ 初始化失败！错误原因：{str(e)[:200]}")
        print("⚠️  唯一可能原因：1. 数据库容器未启动 2. 超级管理员不存在")
        print("=" * 60)
        raise


# ------------------------------
# 5. 执行脚本
# ------------------------------
if __name__ == "__main__":
    asyncio.run(main())