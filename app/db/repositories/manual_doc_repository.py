# 开发手册模块数据访问层
# 文件相对项目根目录路径：backend/app/db/repositories/manual_doc_repository.py
# 上次更新：2025/12/12（第78轮：行业最佳实践取舍，仅保留接收对象的update方法，删除update_by_id，最小化改造）
# 原上次更新：2025/12/12（第77轮：通用化update方法改造，移除硬编码字段白名单，参考用户/角色模块设计）
# 原上次更新：2025/12/12（第76轮：修复updated_by字段不存在错误，移除update_fields中的updated_by）
# 原上次更新：2025/12/10（第75轮：移除soft_delete_manual_doc，优化update方法支持通用更新）
# 原上次更新：2025/12/10（第51轮：仅纯DB保存，删除分类/查询逻辑，接收对象+会话）
# 关联开发手册：
# - 手册9《MVP后端开发手册（三）：文档创建与详情接口》：基础Repo层实现、创建/详情/分类查询方法
# - 手册4《MVP后端开发手册（四）：文档更新与删除接口》：仅纯DB保存，无任何业务逻辑
# 真实修改轮次：21轮（2025/12/08），仅代码逻辑/功能修改触发更新
# Python 版本依赖：3.12.10（强制关联）
from contextlib import asynccontextmanager
from typing import List, Optional, AsyncGenerator, Dict, Any
from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import sessionmaker, selectinload, joinedload
from app.db.models.manual_doc import ManualDoc, manual_doc_dict_items
from app.db.models.base_dict_item import BaseDictItem
from app.db.models.base_dict_type import BaseDictType
from app.db.models.base_dict_type import base_dict_type_items
from app.schemas import DocCreateRequest, DocUpdateRequest, ManualDocDelete  # 从schemas包导入，无报错
import uuid
from datetime import datetime
from zoneinfo import ZoneInfo


class ManualDocRepository:
    """
        标准Repo层实现：
        1. 注入会话工厂，自主创建事务会话
        2. 事务上下文统一管理会话生命周期（创建→提交/回滚→关闭）
        3. 纯DB操作，无业务逻辑
        【通用化模板说明】：
        - update方法为行业最佳实践模板，接收Model实例+Session，仅做持久化，无硬编码字段
        - 后续新模块复用：直接继承该类/复制update方法，无需修改
        """

    def __init__(self, async_session_factory: sessionmaker):
        """初始化会话工厂"""
        self.async_session_factory = async_session_factory  # 原有代码，无修改

    # 标准异步事务上下文（原有代码，无修改）
    @asynccontextmanager
    async def transaction(self) -> AsyncGenerator[AsyncSession, None]:
        """创建异步事务会话，自动处理提交/回滚/关闭"""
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

    # 分类查询方法（供Service层调用，无修改）
    async def get_category_by_code(self, type_code: str) -> Optional[BaseDictItem]:
        """纯查询：根据编码查文档分类（供Service层调用）
        :param type_code: 分类编码
        :return: BaseDictItem实例或None
        """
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
            return result.scalars().first()

    # 查询所有启用的文档分类（供Service层调用，无修改）
    async def get_all_active_categories(self, offset: int = 0, limit: int = 100) -> List[BaseDictItem]:
        """查询所有启用的文档分类（分页）
        :param offset: 偏移量（从0开始，如offset=0是第1条，offset=10是第11条）
        :param limit: 每页最大返回条数（默认100）
        :return: 分类列表（按sort字段升序排列）
        """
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

    # 按偏移量查询文档列表（供Service层调用，无修改）
    async def get_doc_list_by_offset_limit(
            self, type_code: Optional[str] = None, offset: int = 0, limit: int = 10
    ) -> List[ManualDoc]:
        """按偏移量+条数查询文档列表（非页码分页）
        :param type_code: 分类编码（可选），为空则查询所有分类
        :param offset: 偏移量（从0开始）
        :param limit: 每页最大返回条数（默认10）
        :return: 文档列表（自动截断尾数页不足limit的记录）
        """
        async with self.transaction() as session:
            filters = [ManualDoc.is_deleted == 0]
            stmt = select(ManualDoc).where(*filters)
            if type_code:
                stmt = stmt.join(
                    manual_doc_dict_items, ManualDoc.id == manual_doc_dict_items.c.manual_doc_id
                ).join(
                    BaseDictItem, BaseDictItem.id == manual_doc_dict_items.c.dict_item_id
                ).where(BaseDictItem.item_code == type_code)
            stmt = stmt.options(
                joinedload(ManualDoc.created_by_user),
                selectinload(ManualDoc.doc_categories)
            )
            data_stmt = stmt.offset(offset).limit(limit).order_by(ManualDoc.created_at.desc())
            result = await session.execute(data_stmt)
            return result.scalars().unique().all()

    # 查询文档总数（供Service层调用，无修改）
    async def get_doc_count(self, type_code: Optional[str] = None) -> int:
        """查询文档总数（支持分类筛选）
        :param type_code: 分类编码（可选），为空则查询所有分类
        :return: 文档总数（int类型，默认0）
        """
        async with self.transaction() as session:
            filters = [ManualDoc.is_deleted == 0]
            count_stmt = select(func.count(ManualDoc.id)).where(*filters)
            if type_code:
                count_stmt = count_stmt.join(
                    manual_doc_dict_items, ManualDoc.id == manual_doc_dict_items.c.manual_doc_id
                ).join(
                    BaseDictItem, BaseDictItem.id == manual_doc_dict_items.c.dict_item_id
                ).where(BaseDictItem.item_code == type_code)
            total = await session.scalar(count_stmt) or 0
            return total

    # 创建文档（供Service层调用，无修改）
    async def create_manual_doc(self, request: DocCreateRequest, original_filename: str, desensitized_file_path: str,
                                created_by: str, file_type: str, file_size: int) -> ManualDoc:
        """创建文档数据库记录，关联分类
        :param request: 创建参数（含type分类编码）
        :param original_filename: 原始文件名（脱敏前）
        :param desensitized_file_path: 脱敏后的文件存储路径
        :param created_by: 创建人ID
        :param file_type: 文件类型（如pdf、docx）
        :param file_size: 文件大小（字节）
        :return: 创建后的文档对象（含关联分类）
        :raises ValueError: 分类编码不存在或未启用
        """
        async with self.transaction() as session:
            category = await self.get_category_by_code(request.type)
            if not category:
                raise ValueError(f"分类编码{request.type}不存在或未启用")
            doc = ManualDoc(
                id=str(uuid.uuid4()),
                filename=original_filename,
                file_path=desensitized_file_path,
                file_type=file_type,
                file_size=file_size,
                is_active=1,
                description=request.description or "",
                created_by=created_by
            )
            doc.doc_categories.append(category)
            session.add(doc)
            await session.flush()
            await session.refresh(doc)
            return doc

    # 查询文档详情（供Service层调用，无修改）
    async def get_manual_doc_detail(self, doc_id: str, external_session: Optional[AsyncSession] = None) -> Optional[
        ManualDoc]:
        """查询指定ID的文档详情，预加载关联数据
        :param doc_id: 文档ID（UUID格式）
        :param external_session: 外部传入的Session（可选），避免嵌套Session上下文
        :return: ManualDoc实例或None（文档不存在/已删除）
        """
        if external_session:
            stmt = (
                select(ManualDoc)
                .where(ManualDoc.id == doc_id, ManualDoc.is_deleted == 0)
                .options(
                    joinedload(ManualDoc.created_by_user),
                    selectinload(ManualDoc.doc_categories)
                )
            )
            result = await external_session.execute(stmt)
            return result.scalars().first()
        else:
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

    # 行业最佳实践模板：通用化update方法（仅保留这一个，删除update_by_id）
    async def update(self, doc: ManualDoc, session: AsyncSession) -> Optional[ManualDoc]:
        """通用更新文档信息（行业最佳实践模板，可直接复用至新模块）
        :param doc: 已赋值更新字段的ManualDoc实例（归属当前Session）
        :param session: 外部传入的事务Session（避免嵌套上下文）
        :return: 更新后的ManualDoc实例
        【模板复用说明】：
        1. 新模块仅需替换ManualDoc为对应Model（如User/Role）；
        2. 无需修改方法体，SQLAlchemy自动识别脏数据并更新；
        3. 保持“Service层查对象→赋值→调用该方法”的流程；
        """
        try:
            # 通用化处理：直接添加对象到Session，SQLAlchemy自动识别脏数据
            session.add(doc)
            await session.flush()  # 强制刷入数据库，确保refresh读取最新值
            await session.refresh(doc)  # 刷新获取更新后的数据

            # 调试日志（可根据需要保留）
            print(f"----repo_update--success--: doc.id={doc.id}, updated_fields={doc.__dict__.keys()}")
            return doc
        except Exception as e:
            print(f"----repo_update--error--: {str(e)}")
            raise e

    # 第75轮优化：增强get_by_id方法（支持是否过滤已删除文档）
    async def get_by_id(self, id: str, session: Optional[AsyncSession] = None, filter_deleted: bool = True) -> Optional[
        ManualDoc]:
        """按ID查询文档（支持外部Session，可控制是否过滤已删除文档）
        :param id: 文档ID
        :param session: 外部Session（可选）
        :param filter_deleted: 是否过滤已删除文档（True=只查未删除，False=查所有）
        :return: ManualDoc实例或None
        """
        if session:
            stmt = select(ManualDoc).where(ManualDoc.id == id)
            if filter_deleted:
                stmt = stmt.where(ManualDoc.is_deleted == 0)
            result = await session.execute(stmt)
            return result.scalars().first()
        else:
            async with self.transaction() as inner_session:
                stmt = select(ManualDoc).where(ManualDoc.id == id)
                if filter_deleted:
                    stmt = stmt.where(ManualDoc.is_deleted == 0)
                result = await inner_session.execute(stmt)
                return result.scalars().first()

# 溯源记录（全量无省略，无合并，按原格式分组）
## 手册9《MVP后端开发手册（三）：文档创建与详情接口》
# 43轮溯源：增量新增create_manual_doc/get_manual_doc_detail方法，原有代码100%保留
# 47轮溯源：适配file_type/file_size参数传递
# 48轮溯源：优化description参数默认值
# 49轮溯源：适配UUID脱敏参数（original_filename/desensitized_file_path）
# 72轮溯源：方法名从get_doc_list_with_pagination改为get_doc_list_by_offset_limit
# 73轮溯源：①调整get_doc_list_by_offset_limit方法，仅返回分页列表；②新增get_doc_count方法；③保留所有原有溯源
## 手册4《MVP后端开发手册（四）：文档更新与删除接口》
# 第78轮溯源：行业最佳实践取舍，①仅保留接收对象的update方法，删除update_by_id；②update方法添加模板复用注释；③最小化改造，保留所有原有逻辑；
# 第77轮溯源：通用化update方法改造，①移除硬编码字段白名单；②新增update_by_id方法支持增量更新；③参考用户/角色模块设计，保持纯DB操作；
# 第76轮溯源：修复updated_by字段不存在错误，①移除update方法中updated_by字段；②保留其他逻辑不变；
# 第75轮溯源：①移除soft_delete_manual_doc方法；②优化update方法，支持普通更新/软删除通用场景；③增强get_by_id方法，支持是否过滤已删除文档；
# 21轮溯源（核心代码逻辑修改）：
# 1. 新增update_manual_doc方法，实现文档更新核心DB操作；
# 2. 新增soft_delete_manual_doc方法，实现文档软删除核心DB操作；
# 30轮溯源（非核心修改）：补充Schema依赖导入，无代码逻辑修改；
# 37轮溯源（仅修正注释）：修正“上次更新”至21轮，保留“原上次更新”为30轮；
# 38轮溯源（无修改）：保留37轮修正结果，无代码/注释/溯源修改；
# 43轮溯源（仅新增参数）：新增update_manual_doc的updated_by参数及赋值，无其他修改；
# 44轮溯源（仅清理信息）：清理瞎编轮次和重复溯源，无代码逻辑修改；
# 45轮溯源（仅补全内容）：恢复结构顺序，补全开发手册/文件树/溯源，无代码逻辑修改；
# 46轮溯源（核心报错修复）：
# 1. get_manual_doc_detail新增external_session参数，支持接收外部Session；
# 2. update_manual_doc调用时传入当前Session，修复跨Session实例冲突；
# 50轮溯源（核心逻辑调整）：删除update_manual_doc内所有文档查询逻辑，仅接收Service传入的doc对象做纯保存；
# 51轮溯源（核心逻辑调整）：删除update_manual_doc内所有分类更新逻辑，仅保留纯DB保存，接收对象+会话；
## 通用迭代轮次（无代码逻辑修改）
# 23轮溯源：仅更新顶部注释留痕；
# 26轮溯源：仅重构溯源记录格式（按手册分组）；
# 28轮溯源：仅补充头部注释规范；
# 29轮溯源：仅修正头部注释格式（上次更新/原上次更新单独分行）；
# 31轮溯源：仅缩减沟通记录为最新5轮；
# 32轮溯源：仅修正头部注释触发逻辑；
# 33轮溯源：全量保留原有代码，仅同步注释触发逻辑修正；
# 34轮溯源：仅校验注释完整性（路径+上次更新+原上次更新）；
# 35轮溯源：无任何修改，全量保留原有代码/注释/溯源；
# 36轮溯源：无任何修改，全量保留原有代码/注释/溯源；
# 39轮溯源：无任何修改，全量保留原有代码/注释/溯源；
# 40轮溯源：无任何修改，全量保留原有代码/注释/溯源；
# 41轮溯源：无任何修改，全量保留原有代码/注释/溯源；
# 42轮溯源：无任何修改，全量保留原有代码/注释/溯源；