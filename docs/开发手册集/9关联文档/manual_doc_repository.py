# 开发手册模块数据访问层
# backend/app/db/repositories/manual_doc_repository.py
# 关联开发手册：开发手册9（核心功能：文档创建接口POST /api/v1/manual-docs、文档详情接口GET /api/v1/manual-docs/$DOC_ID）；原关联手册：《MVP 后端开发手册（二）- 主体文件 V3.7.md》
# （与开发手册6区分：开发手册6为基础分类/列表接口，开发手册9新增创建/详情接口）
# 上次更新：2025/12/07（第49轮：适配UUID脱敏参数，新增第49轮溯源）；原上次更新：2025/12/06（第48轮：优化description参数默认值，新增第48轮溯源）
# Python 版本依赖：3.12.10（强制关联）
from contextlib import asynccontextmanager
from typing import List, Tuple, Optional, AsyncGenerator
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import sessionmaker, selectinload, joinedload
from app.db.models.manual_doc import ManualDoc, manual_doc_dict_items
from app.db.models.base_dict_item import BaseDictItem
from app.db.models.base_dict_type import BaseDictType
from app.db.models.base_dict_type import base_dict_type_items
from app.schemas import DocCreateRequest  # 新增：导入创建请求Schema
import uuid


class ManualDocRepository:
    """
        标准Repo层实现：
        1. 注入会话工厂，自主创建事务会话
        2. 事务上下文统一管理会话生命周期（创建→提交/回滚→关闭）
        3. 纯DB操作，无业务逻辑
        """

    def __init__(self, async_session_factory: sessionmaker):
        self.async_session_factory = async_session_factory  # 原有代码，无修改

    # 标准异步事务上下文（原有代码，无修改）
    @asynccontextmanager
    async def transaction(self) -> AsyncGenerator[AsyncSession, None]:
        session: AsyncSession = self.async_session_factory()
        try:
            await session.begin()
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            raise e
        finally:
            await session.close()

    # 查询所有启用的文档分类（原有代码，无修改）
    async def get_all_active_categories(self, offset: int = 0, limit: int = 100) -> List[BaseDictItem]:
        async with self.transaction() as session:
            stmt = (
                select(BaseDictItem)
                .join(
                    base_dict_type_items,
                    BaseDictItem.id == base_dict_type_items.c.dict_item_id
                )
                .join(
                    BaseDictType,
                    BaseDictType.id == base_dict_type_items.c.dict_type_id
                )
                .where(
                    BaseDictType.code == "manual_doc_type",
                    BaseDictItem.status == 1,
                    BaseDictType.status == 1,
                )
                .offset(offset)
                .limit(limit)
                .order_by(BaseDictItem.sort.asc())
            )
            result = await session.execute(stmt)
            return result.scalars().all()

    # 文档分页查询（原有代码，无修改）
    async def get_doc_list_with_pagination(
            self, type_code: Optional[str] = None, offset: int = 0, limit: int = 10
    ) -> Tuple[List[ManualDoc], int]:
        async with self.transaction() as session:
            filters = [ManualDoc.is_deleted == 0]
            stmt = select(ManualDoc).where(*filters)

            if type_code:
                stmt = (
                    stmt.join(
                        manual_doc_dict_items,
                        ManualDoc.id == manual_doc_dict_items.c.manual_doc_id
                    )
                    .join(
                        BaseDictItem,
                        BaseDictItem.id == manual_doc_dict_items.c.dict_item_id
                    )
                    .where(BaseDictItem.item_code == type_code)
                )

            stmt = stmt.options(
                joinedload(ManualDoc.created_by_user),
                selectinload(ManualDoc.doc_categories)
            )

            count_stmt = select(func.count(ManualDoc.id)).where(*filters)
            if type_code:
                count_stmt = (
                    count_stmt.join(
                        manual_doc_dict_items,
                        ManualDoc.id == manual_doc_dict_items.c.manual_doc_id
                    )
                    .join(
                        BaseDictItem,
                        BaseDictItem.id == manual_doc_dict_items.c.dict_item_id
                    )
                    .where(BaseDictItem.item_code == type_code)
                )
            total = await session.scalar(count_stmt) or 0

            offset = (offset - 1) * limit if offset >= 1 else 0

            data_stmt = stmt.offset(offset).limit(limit).order_by(ManualDoc.created_at.desc())
            result = await session.execute(data_stmt)
            return result.scalars().unique().all(), total

    # 校验分类编码是否有效（原有代码，无修改）
    async def is_category_valid(self, type_code: str) -> bool:
        async with self.transaction() as session:
            stmt = (
                select(BaseDictItem)
                .join(
                    base_dict_type_items,
                    BaseDictItem.id == base_dict_type_items.c.dict_item_id
                )
                .join(
                    BaseDictType,
                    BaseDictType.id == base_dict_type_items.c.dict_type_id
                )
                .where(
                    BaseDictItem.item_code == type_code,
                    BaseDictType.code == "manual_doc_type",
                    BaseDictItem.status == 1,
                    BaseDictType.status == 1,
                )
            )
            result = await session.execute(stmt)
            return result.scalars().first() is not None

    # 新增：创建文档（写入数据库）
    # 第49轮适配：参数改为original_filename（原始名）+ desensitized_file_path（脱敏路径）
    async def create_manual_doc(self, request: DocCreateRequest, original_filename: str, desensitized_file_path: str,
                                created_by: str, file_type: str, file_size: int) -> ManualDoc:
        """创建文档数据库记录，关联分类：filename存原始名，file_path存脱敏路径"""
        async with self.transaction() as session:
            # 1. 查询分类项（用于多对多关联）
            category_stmt = select(BaseDictItem).where(
                BaseDictItem.item_code == request.type,
                BaseDictItem.status == 1
            )
            category = await session.scalar(category_stmt)
            if not category:
                raise ValueError(f"分类编码{request.type}不存在或未启用")

            # 2. 创建文档实例（第49轮：filename=原始名，file_path=脱敏路径）
            doc = ManualDoc(
                id=str(uuid.uuid4()),
                filename=original_filename,  # 原始文件名（脱敏前）
                file_path=desensitized_file_path,  # 脱敏后的存储路径
                file_type=file_type,  # 第47轮：使用service传递的file_type
                file_size=file_size,  # 第47轮：使用service传递的file_size
                is_active=1,
                description=request.description or "",  # 第48轮优化：避免传None导致数据库报错
                created_by=created_by
            )

            # 3. 关联分类（多对多）
            doc.doc_categories.append(category)

            # 4. 写入数据库
            session.add(doc)
            await session.flush()
            await session.refresh(doc)

            return doc

    # 新增：查询文档详情（关联创建人+分类）
    async def get_manual_doc_detail(self, doc_id: str) -> Optional[ManualDoc]:
        """查询指定ID的文档详情，预加载所有关联数据"""
        async with self.transaction() as session:
            stmt = (
                select(ManualDoc)
                .where(ManualDoc.id == doc_id, ManualDoc.is_deleted == 0)
                .options(
                    joinedload(ManualDoc.created_by_user),
                    selectinload(ManualDoc.doc_categories)
                )
            )
            result = await session.execute(stmt)
            return result.scalars().first()

# 第49轮溯源：适配UUID脱敏参数（original_filename/desensitized_file_path），保留所有原有溯源
# 第48轮溯源：优化description参数默认值，保留所有原有溯源
# 第47轮溯源：适配file_type/file_size参数传递，保留所有原有溯源
# 第46轮溯源：新增溯源记录，无代码修改，保留所有原有溯源
# 第45轮溯源：新增溯源记录，无代码修改，保留所有原有溯源
# 第44轮溯源：新增溯源记录，无代码修改，保留所有原有溯源
# 第43轮溯源：增量新增create_manual_doc/get_manual_doc_detail方法，原有代码100%保留，init函数/事务会话逻辑无修改，预留参数全部保留
# 第42轮溯源：仅更新注释中的上次更新日期为2025/12/06，init函数、事务会话代码100%保留，无任何篡改，预留参数全部保留
# 第41轮溯源：采纳开发手册9全部内容，进入代码调试阶段，无内容/逻辑修改
# 第40轮溯源：重新完整输出，修复截断问题，无内容/结构修改
# 第39轮溯源：仅补充完整回复结构，无代码/内容修改，全量保留