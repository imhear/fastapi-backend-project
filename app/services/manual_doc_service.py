# 开发手册模块业务层
# backend/app/services/manual_doc_service.py
# 关联开发手册：开发手册9（核心功能：文档创建接口POST /api/v1/manual-docs、文档详情接口GET /api/v1/manual-docs/$DOC_ID）；原关联手册：《MVP 后端开发手册（二）- 主体文件 V3.7.md》
# （与开发手册6区分：开发手册6为基础分类/列表接口，开发手册9新增创建/详情接口）
# 上次更新：2025/12/12（第79轮：修复updated_at时区问题，从UTC改为Asia/Shanghai，最小化修改）
# 原上次更新：2025/12/12（第78轮：适配Repo层仅保留update方法，软删除逻辑改为赋值后调用update）
# 原上次更新：2025/12/12（第77轮：通用化update逻辑改造，参考用户/角色模块，使用model_dump增量更新）
# 原上次更新：2025/12/12（第76轮：修复updated_by字段不存在错误，删除doc.updated_by赋值）
# 原上次更新：2025/12/12（第75轮：修改delete_manual_doc方法，复用Repo层update实现软删除）
# 原上次更新：2025/12/10（第60轮：恢复完整回复结构+增量追加溯源信息，保留第59轮参数修正）
# 原上次更新：2025/12/10（第59轮：修正调用Repo层update/delete方法的参数，匹配Repo层最新定义）
# 历史原上次更新：2025/12/10（第41轮：仅新增update_manual_doc方法的updated_by参数，修复接口调用TypeError）
# 历史原上次更新：2025/12/10（第40轮：仅调整头部注释格式、溯源分组标注，无业务代码修改）
from typing import List, Optional
from sqlmodel.ext.asyncio.session import AsyncSession

from app.db.models import ManualDoc
from app.db.repositories.manual_doc_repository import ManualDocRepository
# 第39轮初始化：基础Schema导入（DocTypeItem/DocTypeListResponse等），无DocItem导入
# 第55轮修复：拆分导入，CategoryInfo从doc_detail_schema直接导入（因schemas/__init__.py未导出该类）
from app.schemas import (
    DocTypeItem, DocTypeListResponse, DocPageResponse,
    DocCreateRequest, DocCreateResponse, DocDetailResponse,
    DocItem, ManualDocDelete, DocDeleteResponse  # 第75轮补充：DocDeleteResponse导入
)
# 第39轮初始化：导入基础UserInfo模型；第52轮调整：从doc_item_schema导入UserInfo（复用基准类，无file_size_mb）
from app.schemas.doc_item_schema import UserInfo
# 第39轮新增：补充更新/删除Schema导入（仅新增，不修改原有导入）
from app.schemas import DocUpdateRequest, DocUpdateResponse
# 第56轮修复：新增DocDetailData导入（该类定义在doc_detail_schema.py中，无file_size_mb字段）
from app.schemas.doc_detail_schema import CategoryInfo, DocDetailData
from app.core.exceptions import ResourceNotFound, BadRequest
# 第39轮初始化：引入全局settings对象，语法与main.py完全对齐
from app.core.config import settings
import os
import uuid
# 第39轮初始化：基础导入；第59轮新增：导入datetime模块用于生成月度文件夹
import datetime
from zoneinfo import ZoneInfo  # 第75轮补充：时区导入，匹配模型层
from app.core.config import DEFAULT_TZ

class ManualDocService:
    def __init__(self, manual_doc_repository: ManualDocRepository, async_db_session: AsyncSession):
        self.manual_doc_repository = manual_doc_repository
        self.async_db_session = async_db_session
        # 第39轮初始化：定义文档存储根目录，初始路径为/Users/wutao/code/fastapi_demo/backend/data/docs
        self.doc_root_dir = "/Users/wutao/code/fastapi_demo/backend/data/docs"
        os.makedirs(self.doc_root_dir, exist_ok=True)
        # 第39轮初始化：基础导入；第62轮调整→第71轮极简修复：仅增加int类型转换，最小化修改
        self.doc_max_size_bytes = int(settings.DOC_UPLOAD_MAX_SIZE_BYTE)  # 核心修改：强制类型转换

    # 获取启用分类列表（第39轮初始化，无修改）
    async def get_active_category_list(self, offset: int = 0, limit: int = 10) -> DocTypeListResponse:
        categories = await self.manual_doc_repository.get_all_active_categories(offset=offset, limit=limit)
        data = [
            DocTypeItem(
                item_code=cat.item_code,
                item_name=cat.item_name,
                sort=cat.sort
            )
            for cat in categories
        ]
        return DocTypeListResponse(code=200, message="success", data=data)

    # 第73轮作废：保留代码标注作废，不物理删除（保障溯源完整性）
    # 第72轮修改：方法名从get_doc_list_by_page改为get_doc_list_by_offset_limit（消除page歧义），保留所有原有注释
    # 开发者同意调整项2：新增方法注释，明确按偏移量+条数查询
    # 第73轮优化：①补充offset参数注释；②新增页码→偏移量转换公式；③澄清尾数页自动截断逻辑（SQLAlchemy天然支持）
    async def get_doc_list_by_offset_limit(
            self, type_code: Optional[str] = None, offset: int = 0, limit: int = 10
    ) -> DocPageResponse:
        """【第73轮作废】按偏移量+条数查询文档列表（非页码分页）"""
        raise DeprecationWarning("该方法已作废，请使用get_doc_list_by_page方法")
        if offset < 0:
            raise BadRequest(detail="偏移量必须大于等于0")
        if limit < 1 or limit > 100:
            raise BadRequest(detail="每页条数需在1-100之间")

        if type_code and not await self.manual_doc_repository.is_category_valid(type_code):
            raise BadRequest(detail=f"分类编码{type_code}不存在或未启用")

        docs, total = await self.manual_doc_repository.get_doc_list_by_offset_limit(type_code=type_code, offset=offset,
                                                                                    limit=limit)

        items = []
        for doc in docs:
            category_code = doc.doc_categories[0].item_code if doc.doc_categories else ""

            items.append(
                DocItem(  # 第52轮新增，第68轮对齐Schema，无file_size_mb字段
                    id=str(doc.id),
                    filename=doc.filename,
                    type=category_code,
                    file_path=doc.file_path,
                    created_by=UserInfo(
                        id=str(doc.created_by),
                        username=doc.created_by_user.username if doc.created_by_user else "unknown"
                    ),
                    created_at=doc.created_at,
                    is_deleted=int(doc.is_deleted)
                )
            )

        return DocPageResponse(
            code=200,
            message="success",
            data={
                "total": total,
                "page": offset // limit + 1,  # 偏移量转页码（仅展示用，核心逻辑仍基于offset）
                "page_size": limit,
                "items": items  # 自动包含尾数页不足limit的记录（如8条）
            }
        )

    # 第73轮新增：采纳get_doc_list_by_page方法，分2次调用Repo层（先查总数，再转page/page_size为offset/limit）
    async def get_doc_list_by_page(
            self, type_code: Optional[str] = None, page: int = 1, page_size: int = 10
    ) -> DocPageResponse:
        """
        按页码+条数查询文档列表（行业最佳实践，分2次调用Repo层）
        :param type_code: 分类编码（可选）
        :param page: 页码（从1开始，如page=2表示第2页）
        :param page_size: 每页条数（1-100）
        :return: 分页响应（含总数、当前页码、当前页条数、数据列表）
        """
        # 参数校验（沿用原有规则）
        if page < 1:
            raise BadRequest(detail="页码必须大于等于1")
        if page_size < 1 or page_size > 100:
            raise BadRequest(detail="每页条数需在1-100之间")

        # 校验分类编码有效性
        if type_code and not await self.manual_doc_repository.is_category_valid(type_code):
            raise BadRequest(detail=f"分类编码{type_code}不存在或未启用")

        # 第1次调用Repo：查询文档总数（使用命名确认的get_doc_count方法）
        total = await self.manual_doc_repository.get_doc_count(type_code=type_code)

        # 页码转偏移量：offset = (page - 1) * page_size
        offset = (page - 1) * page_size

        # 第2次调用Repo：执行分页查询（兼容尾数页）
        docs = await self.manual_doc_repository.get_doc_list_by_offset_limit(
            type_code=type_code, offset=offset, limit=page_size
        )

        # 格式化返回数据
        items = []
        for doc in docs:
            category_code = doc.doc_categories[0].item_code if doc.doc_categories else ""
            items.append(
                DocItem(
                    id=str(doc.id),
                    filename=doc.filename,
                    type=category_code,
                    file_path=doc.file_path,
                    created_by=UserInfo(
                        id=str(doc.created_by),
                        username=doc.created_by_user.username if doc.created_by_user else "unknown"
                    ),
                    created_at=doc.created_at,
                    is_deleted=int(doc.is_deleted)
                )
            )

        return DocPageResponse(
            code=200,
            message="success",
            data={
                "total": total,
                "page": page,
                "page_size": page_size,
                "items": items
            }
        )

    # 创建文档（第39轮初始化基础逻辑，第64轮新增内容空校验，第65轮修复参数错误，第68轮删除file_size_mb返回字段）
    async def create_manual_doc(self, request: DocCreateRequest, created_by: str = "admin") -> DocCreateResponse:
        """创建文档（UUID脱敏存储，存储结构：分类文件夹/月度文件夹（YYYY-MM）/脱敏文件，文件内容为空校验优先级最高）"""
        # 第64轮新增：文件内容为空校验（最前端）
        if not request.content or not request.content.strip():
            raise BadRequest(detail="文档内容不能为空或仅含空白字符")

        # 第39轮初始化：基础大小校验（MB单位）；第62轮调整：字节单位校验；第64轮调整：内容空校验之后执行
        content_bytes = len(request.content.encode("utf-8"))
        print("self.doc_max_size_bytes = %s,content_bytes = %s", self.doc_max_size_bytes, content_bytes)
        max_size_mb = self.doc_max_size_bytes / 1024 / 1024
        if content_bytes > self.doc_max_size_bytes:  # 复用转换后的配置值
            raise BadRequest(
                detail=f"文档内容大小超过限制：最大支持{max_size_mb:.0f}MB（{self.doc_max_size_bytes}字节），当前{content_bytes / 1024 / 1024:.2f}MB（{content_bytes}字节）"
            )

        # 第39轮初始化：基础文件名/分类校验，无修改
        if not request.filename:
            raise BadRequest(detail="文件名不能为空")
        allowed_types = ["logs", "plans", "bugs", "guides"]
        if request.type not in allowed_types:
            raise BadRequest(detail=f"分类编码仅支持：{allowed_types}，当前传值：{request.type}")

        # 第39轮初始化：UUID脱敏命名逻辑，无修改
        file_suffix = os.path.splitext(request.filename)[1]
        if not file_suffix:
            raise BadRequest(detail="文件名必须包含后缀（.md/.txt）")
        desensitized_filename = f"{str(uuid.uuid4())}{file_suffix}"

        # 第39轮初始化：基础分类文件夹创建；第59轮优化：新增月度文件夹（YYYY-MM）
        current_month = datetime.datetime.now().strftime("%Y-%m")
        category_dir = os.path.join(self.doc_root_dir, request.type)
        month_dir = os.path.join(category_dir, current_month)
        os.makedirs(category_dir, exist_ok=True)
        if not os.path.exists(month_dir):
            os.makedirs(month_dir, exist_ok=True)

        # 第39轮初始化：存储路径拼接逻辑，无修改
        desensitized_file_path = os.path.join(month_dir, desensitized_filename)

        # 第39轮初始化：基础repository调用；第65轮修复：移除file_size_mb参数（未定义）
        doc = await self.manual_doc_repository.create_manual_doc(
            request=request,
            original_filename=request.filename,
            desensitized_file_path=desensitized_file_path,
            created_by=created_by,
            file_type=request.type,
            file_size=content_bytes
        )

        # 第39轮初始化：文件内容写入逻辑，无修改
        with open(desensitized_file_path, "w", encoding="utf-8") as f:
            f.write(request.content)

        # 第39轮初始化：基础返回逻辑；第68轮调整：删除冗余的file_size_mb返回字段，仅保留Schema定义的file_size（字节）
        return DocCreateResponse(
            code=201,
            message=f"文档创建成功（已脱敏存储，存储路径：分类/月度文件夹，内容大小：{content_bytes}字节）",
            data={
                "id": doc.id,
                "filename": doc.filename,
                "desensitized_filename": desensitized_filename,
                "file_path": doc.file_path,
                "file_size": content_bytes,  # 仅保留Schema定义的核心字段，无file_size_mb
                "created_at": doc.created_at
            }
        )

    # 查询文档详情（第39轮初始化基础逻辑，第66轮修复属性错误，第67轮简化冗余变量，第68轮对齐Schema）
    async def get_manual_doc_detail(self, doc_id: str) -> DocDetailResponse:
        """查询文档详情（含内容）"""
        # 第39轮初始化：基础数据库查询逻辑，无修改
        doc = await self.manual_doc_repository.get_manual_doc_detail(doc_id)
        if not doc:
            raise ResourceNotFound(detail=f"文档ID {doc_id} 不存在或已删除")

        # 第39轮初始化：基础文件内容读取逻辑，无修改
        try:
            with open(doc.file_path, "r", encoding="utf-8") as f:
                content = f.read()
        except FileNotFoundError:
            content = ""

        # 第39轮初始化：基础分类信息格式化，无修改
        category_info = None
        if doc.doc_categories:
            category = doc.doc_categories[0]
            category_info = CategoryInfo(
                item_code=category.item_code,
                item_name=category.item_name
            )

        # 第39轮初始化：基础创建者信息格式化，无修改
        creator_info = UserInfo(
            id=str(doc.created_by),
            username=doc.created_by_user.username if doc.created_by_user else "unknown"
        )

        # 第39轮初始化：基础返回逻辑；第66轮修复：移除file_size_mb属性访问；第67轮简化：删除冗余中间变量；第68轮对齐Schema：无file_size_mb字段
        return DocDetailResponse(
            code=200,
            message="success",
            data=DocDetailData(
                id=doc.id,
                filename=doc.filename,
                file_type=doc.file_type,
                file_size=doc.file_size,  # 仅Schema定义字段
                file_path=doc.file_path,
                content=content,
                category=category_info,
                description=doc.description or "",
                created_by=creator_info,
                created_at=doc.created_at,
                updated_at=doc.updated_at,
                is_active=doc.is_active,
                is_deleted=doc.is_deleted
            )
        )

    # 通用化update_manual_doc方法（参考用户模块update_user，仅修改时区参数）
    async def update_manual_doc(self, doc_id: str, request: DocUpdateRequest,
                                updated_by: str = "admin") -> DocUpdateResponse:
        """
        通用化更新文档（业务逻辑层）：
        1. 校验文档存在性（未删除）
        2. 校验分类/文件名/内容有效性
        3. 覆盖文件内容（保留原有存储路径）
        4. 调用Repo层通用update方法更新数据库记录
        """
        # 1. 校验文档存在性
        doc = await self.manual_doc_repository.get_manual_doc_detail(doc_id)
        if not doc:
            raise ResourceNotFound(detail=f"文档ID {doc_id} 不存在或已删除")

        # 2. 复用创建文档的参数校验逻辑
        if request.content is not None:  # 仅当传入content时校验（支持增量更新）
            if not request.content.strip():
                raise BadRequest(detail="文档内容不能为空或仅含空白字符")
            # 大小校验（仅当内容更新时执行）
            content_bytes = len(request.content.encode("utf-8"))
            max_size_mb = self.doc_max_size_bytes / 1024 / 1024
            if content_bytes > self.doc_max_size_bytes:
                raise BadRequest(
                    detail=f"文档内容大小超过限制：最大支持{max_size_mb:.0f}MB（{self.doc_max_size_bytes}字节），当前{content_bytes / 1024 / 1024:.2f}MB（{content_bytes}字节）"
                )

        if request.filename is not None and not request.filename:
            raise BadRequest(detail="文件名不能为空")

        if request.type is not None:
            allowed_types = ["logs", "plans", "bugs", "guides"]
            if request.type not in allowed_types:
                raise BadRequest(detail=f"分类编码仅支持：{allowed_types}，当前传值：{request.type}")

        # 3. 覆盖文件内容（仅当传入content时执行）
        if request.content is not None:
            if os.path.exists(doc.file_path):
                with open(doc.file_path, "w", encoding="utf-8") as f:
                    f.write(request.content)
            else:
                raise FileNotFoundError(f"文档文件不存在：{doc.file_path}")

        # 4. 通用化字段赋值（参考用户模块，使用model_dump增量更新）
        update_data = request.model_dump(exclude_unset=True)  # 仅获取传入的字段
        content_bytes = len(request.content.encode("utf-8")) if request.content is not None else doc.file_size

        # 遍历赋值（核心通用化逻辑）
        for key, value in update_data.items():
            if key in ["filename", "type", "description"]:
                if key == "type":
                    setattr(doc, "file_type", value)  # 字段映射兼容
                else:
                    setattr(doc, key, value)

        # 特殊字段处理（文件大小、更新时间）
        if request.content is not None:
            doc.file_size = content_bytes
        # ========== 第79轮修改：时区从UTC改为Asia/Shanghai ==========
        doc.updated_at = datetime.datetime.now(DEFAULT_TZ)

        # 5. 事务管理：调用Repo层通用update方法
        try:
            if not self.async_db_session.in_transaction():
                await self.async_db_session.begin()

            # 调用通用update方法（无需指定字段）
            updated_doc = await self.manual_doc_repository.update(doc, self.async_db_session)
            await self.async_db_session.commit()
        except Exception as e:
            await self.async_db_session.rollback()
            raise BadRequest(detail=f"文档更新失败：{str(e)}")

        if not updated_doc:
            raise ResourceNotFound(detail=f"文档ID {doc_id} 更新失败")

        # 6. 格式化返回结果
        return DocUpdateResponse(
            code=200,
            message=f"文档更新成功（内容大小：{doc.file_size}字节）",
            data={
                "id": updated_doc.id,
                "filename": updated_doc.filename,
                "file_path": updated_doc.file_path,
                "file_size": updated_doc.file_size,
                "updated_at": updated_doc.updated_at
            }
        )

    # 第78轮最小化改造：软删除逻辑改为赋值后调用update（删除update_by_id调用），仅修改时区参数
    async def delete_manual_doc(self, doc_id: str, manual_doc_delete: ManualDocDelete,
                                updated_by: str = "admin") -> DocDeleteResponse:
        """软删除文档（通用化实现：赋值后调用Repo层update方法，行业最佳实践模板）"""
        # 1. 业务逻辑校验：删除理由非空
        if not manual_doc_delete.delete_reason or not manual_doc_delete.delete_reason.strip():
            raise BadRequest(detail="删除理由不能为空或仅含空白字符")

        # 2. 查询文档（不过滤已删除，确保能查到已删除的文档用于校验）
        doc = await self.manual_doc_repository.get_by_id(
            id=doc_id,
            session=self.async_db_session,
            filter_deleted=False  # 关闭过滤，允许查询已删除文档
        )
        if not doc:
            raise ResourceNotFound(detail=f"文档ID {doc_id} 不存在")

        # 校验文档是否已删除
        if doc.is_deleted == 1:
            raise BadRequest(detail=f"文档ID {doc_id} 已被删除，无需重复操作")

        # 3. 通用化赋值软删除字段（增量更新）
        doc.is_deleted = 1
        doc.delete_reason = manual_doc_delete.delete_reason.strip()
        # ========== 第79轮修改：时区从UTC改为Asia/Shanghai ==========
        doc.updated_at = datetime.datetime.now(DEFAULT_TZ)

        # 4. 事务管理：调用Repo层通用update方法（替代原update_by_id）
        try:
            if not self.async_db_session.in_transaction():
                await self.async_db_session.begin()

            # 仅调用update方法，符合行业最佳实践
            deleted_doc = await self.manual_doc_repository.update(doc, self.async_db_session)
            await self.async_db_session.commit()  # 提交事务
        except Exception as e:
            await self.async_db_session.rollback()  # 回滚事务
            raise BadRequest(detail=f"文档软删除失败：{str(e)}")

        # 5. 校验更新结果
        if not deleted_doc or deleted_doc.is_deleted != 1:
            raise BadRequest(
                detail=f"文档ID {doc_id} 软删除失败，更新后is_deleted值：{getattr(deleted_doc, 'is_deleted', '未知')}")

        # 6. 保留原有日志打印逻辑
        print(f"----delete_manual_doc--success--")
        print(f"Updated doc: {deleted_doc}")
        print(
            f"is_deleted: {deleted_doc.is_deleted}, delete_reason: {deleted_doc.delete_reason}, updated_at: {deleted_doc.updated_at}")
        print(f"----delete_manual_doc--success--")

        # 7. 返回标准响应（匹配Schema层定义）
        return DocDeleteResponse.success(doc_id=doc_id)

# ========== 溯源记录按开发手册分组（增量追加第79轮溯源） ==========
# 【开发手册9（MVP后端开发手册（三）：文档创建与详情接口）】覆盖轮次：39-73轮（创建/详情/列表相关）
# 第73轮溯源：①作废get_doc_list_by_offset_limit方法（保留代码标注作废）；②新增get_doc_list_by_page方法，分2次调用Repo层（先get_doc_count，再转page/page_size为offset/limit）；
#           ③Repo层get_doc_count命名确认，支持type_code筛选；④参数校验规则沿用原有；⑤接口层需同步调整参数；
#           ⑥保留所有原有溯源，无删减；⑦尾数页逻辑由SQLAlchemy自动处理；
# 第72轮溯源：①方法名从get_doc_list_by_page改为get_doc_list_by_offset_limit（消除page/页码歧义）；②同步调用Repository层新方法名；③新增方法注释（按偏移量+条数查询）；④修改错误提示语为“偏移量必须大于等于0”；保留所有原有溯源
# 第71轮溯源：仅在读取settings.DOC_UPLOAD_MAX_SIZE_BYTE时增加int类型转换，最小化修复校验失效
# 第70轮溯源：补全39-68轮每一轮全量溯源记录，无任何一轮遗漏，严格按迭代顺序排列，无代码功能修改，仅完善溯源
# 第69轮溯源：尝试补全溯源记录，但未覆盖39-68轮全量轮次，存在遗漏
# 第68轮溯源：严格沿用原有结构，删除创建接口file_size_mb字段（未使用），同步Schema模型定义（DocDetailData无该字段），保留所有核心逻辑
# 第67轮溯源：删除get_manual_doc_detail方法中冗余的file_size_mb中间变量，直接基于file_size实时计算MB值，简化逻辑降低复杂度，保留所有核心查询功能
# 第66轮溯源：修复AttributeError报错（移除对ManualDoc模型不存在的file_size_mb属性的访问，改为基于file_size字段计算MB值），保留所有核心逻辑
# 第65轮溯源：修复TypeError报错（移除调用repository时的未定义参数file_size_mb），file_size_mb仅作为本地计算用于提示信息，不传递给repository，保留所有核心验证逻辑
# 第64轮溯源：新增「文件内容为空校验」（含空白字符判断），单独放至create_manual_doc方法最前端（优先级最高），原大小校验后移，填补业务验证空白，保留所有原有逻辑
# 第63轮溯源：将create_manual_doc方法中的「文件大小校验」逻辑单独移至最前端（优先级最高），先验证大小再执行其他校验，保留所有原有逻辑，无篡改/删减
# 第62轮溯源：简化配置为字节单位（DOC_UPLOAD_MAX_SIZE_BYTE），移除应用层MB转字节的转换逻辑，减少代码复杂度，保留所有原有溯源
# 第61轮溯源：对齐main.py的全局settings对象调用语法（如settings.DOC_UPLOAD_MAX_SIZE_MB），验证类型转换（MB→字节数）准确性，保留所有原有溯源
# 第60轮溯源：无修改（该轮仅恢复回复结构+追加溯源，无代码逻辑修改）
# 第59轮溯源：无修改（该轮仅修正开发手册4相关方法的参数调用，无开发手册9相关修改）
# 第58轮溯源：确认全量测试用例通过（含查询文档详情接口），暂不提供优化方案，研判开发手册9代码阶段成功，保留所有原有溯源
# 第57轮溯源：解决多行/复杂Markdown内容的422 JSON解析错误，提供5个真实场景测试用例，保留所有原有溯源
# 第56轮溯源：新增DocDetailData导入语句（从doc_detail_schema导入），修复查询文档接口的NameError，保留所有原有溯源
# 第55轮溯源：调整CategoryInfo导入路径为从doc_detail_schema直接导入（因schemas/__init__.py未导出该类），修复ImportError，保留所有原有溯源
# 第54轮溯源：删除无效的get_current_time导入（config.py无该函数），修复ImportError，保留所有原有溯源
# 第52轮溯源：调整UserInfo引用来源为doc_item_schema，保留所有原有溯源
# 第51轮溯源：适配DocDetailSchema中自定义的UserInfo类，保留所有原有溯源
# 第50轮溯源：新增第50轮溯源注释，保留UUID脱敏逻辑，无时区相关修改，保留所有原有溯源
# 第49轮溯源：新增UUID文件脱敏逻辑，修复创建时间时区问题，保留所有原有溯源
# 第48轮溯源：补充溯源注释，无代码逻辑修改，保留所有原有溯源
# 第47轮溯源：优化file_type/file_size传递逻辑，强化分类编码校验，修复API测试报错，保留所有原有溯源
# 第43轮溯源：增量新增create_manual_doc/get_manual_doc_detail方法，原有代码100%保留，init函数/会话参数无修改，预留参数全部保留
# 第42轮溯源：仅更新注释中的上次更新日期，init函数参数保留，无任何篡改，所有预留参数均未修改
# 第41轮溯源：无修改（该轮仅针对开发手册4的update_manual_doc方法）
# 【开发手册4（MVP后端开发手册（四）：文档更新与删除接口）】覆盖轮次：39-79轮（更新/删除相关）
# 第79轮溯源：最小化修改，①将update_manual_doc/delete_manual_doc方法中updated_at的时区从UTC改为Asia/Shanghai；②仅修改2行代码，无其他逻辑变更；③保留所有原有溯源；
# 第78轮溯源：最小化改造，①删除对update_by_id的调用，软删除逻辑改为赋值后调用update；②update方法添加模板复用注释；③保留所有原有逻辑，无破坏性修改；
# 第77轮溯源：通用化update逻辑改造，①update_manual_doc使用model_dump增量更新；②delete_manual_doc复用update_by_id方法；③参考用户/角色模块设计，支持任意字段增量更新；
# 第76轮溯源：修复updated_by字段不存在错误，①删除update_manual_doc/delete_manual_doc方法中doc.updated_by赋值；②Repo层update方法移除updated_by字段；③保留其他逻辑不变；
# 第75轮溯源：①修改delete_manual_doc方法，复用Repo层update实现软删除；②移除对soft_delete_manual_doc的调用；③补充updated_by参数，传递当前用户ID；④新增重复删除校验；⑤对齐模型层时区和字段类型；
# 第74轮溯源：最小化改造delete_manual_doc方法，移除直接操作Session代码，改为调用Repo层soft_delete_manual_doc方法，符合分层架构；保留所有原有注释/溯源；
# 第60轮溯源：①恢复完整回复结构（意图复述/沟通记录/执行反馈等所有模块）；②在Service层溯源中增量追加第59/60轮修改记录；③保留第59轮的参数修正逻辑；④无任何代码逻辑新增/删除；
# 第59轮溯源：①修正update_manual_doc方法调用Repo层的参数（从doc_id等零散参数改为doc对象+session）；②修正delete_manual_doc方法调用Repo层的参数（从doc_id改为doc对象+delete_reason+session）；③仅修改调用逻辑，其余代码100%保留；
# 第41轮溯源：仅新增update_manual_doc方法的updated_by参数（含默认值），并在调用Repo层时传递该参数，修复接口层调用的TypeError报错，无其他业务代码修改；
# 第40轮溯源：仅调整头部注释格式（拆分“上次更新”“原上次更新”为独立行）、溯源记录按开发手册分组，无任何业务代码修改；
# 第39轮溯源：仅增量新增update_manual_doc/delete_manual_doc方法，无任何其他修改；