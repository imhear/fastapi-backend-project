# 独立源码文件1：接口路由层（API）
## 对应项目文件路径：/Users/wutao/code/fastapi_demo/backend/app/api/v1/endpoints/manual_doc_endpoint.py（功能+层名，自解释命名）
## 代码类型：超20行核心源码（可直接复制落地）
## 关联手册：《MVP 后端开发手册（二）- 主体文件 V3.7.md》
## 代码块4项校验：☑ 无```标记 ☑ 标记完整 ☑ 语法类型正确 ☑ 内容无省略
## 代码完整性校验：☑ 导入语句完整 ☑ 核心逻辑无缺失 ☑ 可直接复制运行 ☑ 模型关联配置合规


# 项目根目录：/Users/wutao/code/fastapi_demo/backend/app/api/v1/endpoints/manual_doc_endpoint.py
from typing import Optional
from fastapi import APIRouter, Query, Depends, status
from app.schemas import DocTypeListResponse, DocPageResponse
from app.services.manual_doc_service import ManualDocService  # 同步更新：Service自解释命名
from app.api.v1.deps import get_current_active_superuser
from app.utils.permission_decorators import require_permissions
from app.enums.permissions import PermissionEnum
from app.di.container import Container
from app.db.models.user import User

router = APIRouter(prefix="/manual-docs", tags=["文档管理"])
container = Container()

@router.get(
    "/types",
    response_model=DocTypeListResponse,
    summary="获取所有启用的文档分类",
    description="查询文档管理模块所有启用的分类（按排序权重升序），仅管理员可访问",
    status_code=status.HTTP_200_OK
)
@require_permissions([PermissionEnum.MANUAL_DOC_CATEGORY_VIEW])
async def get_doc_category_list(
    current_user: User = Depends(get_current_active_superuser),
    doc_service: ManualDocService = Depends(container.get(ManualDocService))
) -> DocTypeListResponse:
    """
    获取所有启用的文档分类：
    - 权限要求：管理员 + MANUAL_DOC_CATEGORY_VIEW权限
    - 返回数据：分类编码、分类名称、排序权重（按sort升序）
    """
    return await doc_service.get_active_category_list()

@router.get(
    "/list",
    response_model=DocPageResponse,
    summary="获取文档列表（支持分类筛选+分页）",
    description="查询文档列表，支持按分类编码筛选，默认分页（10条/页），仅管理员可访问",
    status_code=status.HTTP_200_OK
)
@require_permissions([PermissionEnum.MANUAL_DOC_LIST_VIEW])
async def get_doc_paginated_list(
    type_code: Optional[str] = Query(None, description="分类编码（如logs/plans/guides/reports，可选）"),
    page: int = Query(1, description="页码，默认1，最小值1", ge=1),
    page_size: int = Query(10, description="每页条数，默认10，范围1-100", ge=1, le=100),
    current_user: User = Depends(get_current_active_superuser),
    doc_service: ManualDocService = Depends(container.get(ManualDocService))
) -> DocPageResponse:
    """
    获取文档列表：
    - 权限要求：管理员 + MANUAL_DOC_LIST_VIEW权限
    - 查询参数：type_code（分类编码）、page（页码）、page_size（每页条数）
    - 返回数据：总条数、当前页码、每页条数、文档列表（含创建人信息）
    """
    return await doc_service.get_doc_list_by_page(type_code, page, page_size)
