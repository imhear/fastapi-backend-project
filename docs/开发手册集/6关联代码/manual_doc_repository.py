# 独立源码文件2：数据访问层（Repo）
## 对应项目文件路径：/Users/wutao/code/fastapi_demo/backend/app/db/repositories/manual_doc_repository.py（功能+层名，自解释命名）
## 代码类型：超20行核心源码（可直接复制落地）
## 关联手册：《MVP 后端开发手册（二）- 主体文件 V3.7.md》
## 代码块4项校验：☑ 无```标记 ☑ 标记完整 ☑ 语法类型正确 ☑ 内容无省略
## 代码完整性校验：☑ 导入语句完整 ☑ 核心逻辑无缺失 ☑ 可直接复制运行 ☑ 模型关联配置合规

# 项目根目录：/Users/wutao/code/fastapi_demo/backend/app/db/repositories/manual_doc_repository.py
from typing import List, Tuple, Optional
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload
from app.db.models.manual_doc import ManualDoc
from app.db.models.base_dict_item import BaseDictItem
from app.db.models.base_dict_type import BaseDictType
from app.db.models.user import User


class ManualDocRepository:  # 类名同步自解释命名
    def __init__(self, db: AsyncSession):
        """通过DI注入数据库会话（来自deps.py的AsyncSessionDep）"""
        self.db = db

    async def get_all_active_categories(self) -> List[BaseDictItem]:
        """查询所有启用的文档分类（关联基础字典类型）"""
        stmt = (
            select(BaseDictItem)
            .join(
                BaseDictType,
                BaseDictItem.type_id == BaseDictType.id
            )
            .where(
                BaseDictType.code == "manual_doc_type",
                BaseDictItem.status == 1,
                BaseDictItem.is_deleted == 0,
                BaseDictType.status == 1,
                BaseDictType.is_deleted == 0
            )
            .order_by(BaseDictItem.sort.asc())
        )
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_doc_list_with_pagination(
            self, type_code: Optional[str] = None, page: int = 1, page_size: int = 10
    ) -> Tuple[List[ManualDoc], int]:
        """文档分页查询（支持分类筛选）"""
        filters = [ManualDoc.is_deleted == 0]
        if type_code:
            filters.append(ManualDoc.type == type_code)

        # 总条数查询
        count_stmt = select(func.count(ManualDoc.id)).where(*filters)
        total = await self.db.scalar(count_stmt) or 0

        # 分页数据查询
        offset = (page - 1) * page_size
        data_stmt = (
            select(ManualDoc)
            .where(*filters)
            .options(joinedload(ManualDoc.created_by_user))
            .order_by(ManualDoc.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        result = await self.db.execute(data_stmt)
        return result.scalars().unique().all(), total

    async def is_category_valid(self, type_code: str) -> bool:
        """校验分类编码是否存在且启用"""
        stmt = (
            select(BaseDictItem)
            .join(BaseDictType, BaseDictItem.type_id == BaseDictType.id)
            .where(
                BaseDictItem.item_code == type_code,
                BaseDictType.code == "manual_doc_type",
                BaseDictItem.status == 1,
                BaseDictItem.is_deleted == 0
            )
        )
        return await self.db.scalar(stmt) is not None
