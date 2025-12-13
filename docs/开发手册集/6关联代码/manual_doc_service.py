# 独立源码文件3：业务逻辑层（Service）
## 对应项目文件路径：/Users/wutao/code/fastapi_demo/backend/app/services/manual_doc_service.py（功能+层名，自解释命名）
## 代码类型：超20行核心源码（可直接复制落地）
## 关联手册：《MVP 后端开发手册（二）- 主体文件 V3.7.md》
## 代码块4项校验：☑ 无```标记 ☑ 标记完整 ☑ 语法类型正确 ☑ 内容无省略
## 代码完整性校验：☑ 导入语句完整 ☑ 核心逻辑无缺失 ☑ 可直接复制运行 ☑ 模型关联配置合规

# 项目根目录：/Users/wutao/code/fastapi_demo/backend/app/services/manual_doc_service.py
from typing import List, Optional
from app.db.repositories.manual_doc_repository import ManualDocRepository  # 同步更新：Repo自解释命名
from app.schemas import DocTypeItem, DocTypeListResponse, DocItem, UserInfo, \
    DocPageResponse  # 同步更新：Schema导入（文件名变更不影响导出引用）
from app.core.exceptions import BusinessException


class ManualDocService:  # 类名同步自解释命名
    def __init__(self, doc_repo: ManualDocRepository):
        """通过DI注入Repo实例（来自container.py的绑定配置）"""
        self.doc_repo = doc_repo

    async def get_active_category_list(self) -> DocTypeListResponse:
        """获取启用分类列表（转换为响应模型）"""
        categories = await self.doc_repo.get_all_active_categories()
        data = [
            DocTypeItem(
                item_code=cat.item_code,
                item_name=cat.item_name,
                sort=cat.sort
            )
            for cat in categories
        ]
        return DocTypeListResponse(code=200, message="success", data=data)

    async def get_doc_list_by_page(
            self, type_code: Optional[str] = None, page: int = 1, page_size: int = 10
    ) -> DocPageResponse:
        """文档分页查询（含参数校验与数据转换）"""
        # 分页参数校验
        if page < 1:
            raise BusinessException(status_code=400, detail="页码必须大于等于1")
        if page_size < 1 or page_size > 100:
            raise BusinessException(status_code=400, detail="每页条数需在1-100之间")

        # 分类编码校验
        if type_code and not await self.doc_repo.is_category_valid(type_code):
            raise BusinessException(status_code=404, detail=f"分类编码{type_code}不存在或未启用")

        # 查询数据
        docs, total = await self.doc_repo.get_doc_list_with_pagination(type_code, page, page_size)

        # 转换响应模型
        items = []
        for doc in docs:
            items.append(
                DocItem(
                    id=str(doc.id),
                    filename=doc.filename,
                    type=doc.type,
                    file_path=doc.file_path,
                    created_by=UserInfo(
                        id=str(doc.created_by),
                        username=doc.created_by_user.username if doc.created_by_user else "unknown"
                    ),
                    created_at=doc.created_at,
                    is_deleted=doc.is_deleted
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
