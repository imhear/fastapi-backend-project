# 开发手册模块接口路由层文件
# backend/app/api/v1/endpoints/manual_doc_endpoint.py
# 上次更新：2025/12/12（第78轮：适配Repo层仅保留update方法，接口层无代码修改）
# 原上次更新：2025/12/12（第77轮：适配通用化update逻辑，保留原有参数传递）
# 原上次更新：2025/12/12（第76轮：保留updated_by参数传递，Service层不再使用）
# 原上次更新：2025/12/12（第75轮：优化delete_manual_doc接口，补充CurrentUser注入）
# 原上次更新：2025/12/10（第29轮：修正头部注释格式，单独分行展示更新信息）
# 关联开发手册：
# - 手册9《MVP后端开发手册（三）：文档创建与详情接口》：基础接口（分类/列表/创建/详情）
# - 手册4《MVP后端开发手册（四）：文档更新与删除接口》：新增更新/删除接口
# 26轮修改：仅调整溯源记录格式（按手册分组），28轮仅补充头部注释规范，29轮仅修正注释分行格式
# Python 版本依赖：3.12.10（强制关联）
from fastapi import APIRouter, Depends, Query, Path, Body, HTTPException
from dependency_injector.wiring import inject, Provide
from typing import Any, List, Optional

from app.di.container import Container
from app.schemas import (
    DocTypeListResponse, DocPageResponse,
    DocCreateRequest, DocCreateResponse, DocDetailResponse,
    DocUpdateRequest, DocUpdateResponse, DocDeleteResponse, ManualDocDelete  # 新增：更新/删除Schema
)
from app.services.manual_doc_service import ManualDocService
from app.enums.permissions import PermissionCode
from app.utils.permission_decorators import permission
from app.utils.permission_checker import permission_checker
from app.api.deps import CurrentSuperuser, CurrentUser, AsyncSessionDep


router = APIRouter(prefix="/manual-docs", tags=["manual-docs"])

# 1. 分页查询文档分类列表（原有代码，无修改）
@router.get(
    "/types",
    response_model=DocTypeListResponse,
    summary="查询文档分类列表",
    description="权限要求：超级管理员 **或** 拥有【manual:doc:category:view】权限（架构原生支持，依赖注入自动实现）"
)
@permission(
    code=PermissionCode.MANUAL_DOC_CATEGORY_VIEW.value,
    name="文档分类查询权限",
    description="查看文档分类列表"
)
@inject
async def get_doc_category_list(
    # _superuser: CurrentSuperuser,
    manual_doc_service: ManualDocService = Depends(Provide[Container.manual_doc_service]),
    _ = Depends(permission_checker(PermissionCode.MANUAL_DOC_CATEGORY_VIEW.value, strict_superuser=False)),
    offset: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500)
) -> DocTypeListResponse:
    """
    获取所有启用的文档分类：
    - 权限逻辑：架构原生支持“或关系”，满足以下任一条件即可访问：
      1. 超级管理员（通过CurrentSuperuser依赖注入校验）；
      2. 拥有manual:doc:category:view权限（通过@permission装饰器+permission_checker依赖校验）；
    - 返回数据：分类编码、分类名称、排序权重（按sort升序）
    """
    return await manual_doc_service.get_active_category_list(offset, limit)

# 2. 分页查询文档列表（第74轮修改：参数从offset+limit改为page+page_size，调用方法改为get_doc_list_by_page）
@router.get(
    "/list",
    response_model=DocPageResponse,
    summary="获取文档列表",
    description="权限要求：超级管理员 **或** 拥有【manual:doc:list:view】权限（架构原生支持，依赖注入自动实现）"
)
@permission(
    code=PermissionCode.MANUAL_DOC_LIST_VIEW.value,
    name="文档查询权限",
    description="查看文档列表（支持分类筛选）"
)
@inject
async def get_doc_list(
    # _superuser: CurrentSuperuser,
    manual_doc_service: ManualDocService = Depends(Provide[Container.manual_doc_service]),
    _ = Depends(permission_checker(PermissionCode.MANUAL_DOC_LIST_VIEW.value)),
    page: int = Query(1, ge=1, description="页码（从1开始）"),
    page_size: int = Query(10, ge=1, le=500, description="每页条数（1-500）"),
    type_code: Optional[str] = Query(None, description="分类编码（如logs/plans/guides/reports，可选）")
) -> DocPageResponse:
    """
    获取文档列表：
    - 权限逻辑：架构原生支持“或关系”，满足以下任一条件即可访问：
      1. 超级管理员（通过CurrentSuperuser依赖注入校验）；
      2. 拥有manual:doc:list:view权限（通过@permission装饰器+permission_checker依赖校验）；
    - 查询参数：type_code（分类编码）、page（页码）、page_size（每页条数）
    - 返回数据：总条数、当前页码、每页条数、文档列表（含创建人信息）
    """
    return await manual_doc_service.get_doc_list_by_page(type_code, page, page_size)

# 3. 创建文档接口（原有代码，无修改）
@router.post(
    "",
    response_model=DocCreateResponse,
    summary="创建文档",
    description="权限要求：超级管理员 **或** 拥有【manual:doc:create】权限（架构原生支持，依赖注入自动实现）"
)
@permission(
    code=PermissionCode.MANUAL_DOC_CREATE.value,
    name="文档创建权限",
    description="创建新的手册文档（本地存储自动UUID脱敏）"
)
@inject
async def create_manual_doc(
    _superuser: CurrentSuperuser,
    current_user: CurrentUser,
    request: DocCreateRequest = Body(...),
    manual_doc_service: ManualDocService = Depends(Provide[Container.manual_doc_service]),
    _ = Depends(permission_checker(PermissionCode.MANUAL_DOC_CREATE.value))
) -> DocCreateResponse:
    """
    创建新的手册文档：
    - 权限逻辑：架构原生支持“或关系”，满足以下任一条件即可访问：
      1. 超级管理员（通过CurrentSuperuser依赖注入校验）；
      2. 拥有manual:doc:create权限（通过@permission装饰器+permission_checker依赖校验）；
    - 核心逻辑：写入数据库（filename=原始名）+ 保存文件到指定目录（UUID脱敏）；
    - 返回数据：文档ID、原始文件名、脱敏文件名、存储路径（时间字段自动转换为北京时间）
    """
    return await manual_doc_service.create_manual_doc(request, created_by=current_user.id)

# 4. 文档详情接口（原有代码，无修改）
@router.get(
    "/{doc_id}",
    response_model=DocDetailResponse,
    summary="查询文档详情",
    description="权限要求：超级管理员 **或** 拥有【manual:doc:detail:view】权限（架构原生支持，依赖注入自动实现）"
)
@permission(
    code=PermissionCode.MANUAL_DOC_DETAIL_VIEW.value,
    name="文档详情查看权限",
    description="查看指定ID的文档详情（含内容）"
)
@inject
async def get_manual_doc_detail(
    # _superuser: CurrentSuperuser,
    doc_id: str = Path(..., description="文档UUID（如：123e4567-e89b-12d3-a456-426614174000）"),
    manual_doc_service: ManualDocService = Depends(Provide[Container.manual_doc_service]),
    _ = Depends(permission_checker(PermissionCode.MANUAL_DOC_DETAIL_VIEW.value))
) -> DocDetailResponse:
    """
    查询指定ID的文档详情：
    - 权限逻辑：架构原生支持“或关系”，满足以下任一条件即可访问：
      1. 超级管理员（通过CurrentSuperuser依赖注入校验）；
      2. 拥有manual:doc:detail:view权限（通过@permission装饰器+permission_checker依赖校验）；
    - 核心逻辑：查询数据库+读取脱敏路径下的文件内容（时间字段自动转换为北京时间）；
    - 返回数据：文档全量信息（含原始文件名、脱敏路径、内容、创建人、分类等）
    """
    return await manual_doc_service.get_manual_doc_detail(doc_id)

# 第21轮新增：更新文档接口（适配通用化update逻辑，无修改）
@router.put(
    "/{doc_id}",
    response_model=DocUpdateResponse,
    summary="更新文档",
    description="权限要求：超级管理员 **或** 拥有【manual:doc:update】权限（架构原生支持，依赖注入自动实现）"
)
@permission(
    code=PermissionCode.MANUAL_DOC_UPDATE.value,
    name="文档更新权限",
    description="更新指定ID的手册文档（含文件覆盖）"
)
@inject
async def update_manual_doc(
    _superuser: CurrentSuperuser,
    current_user: CurrentUser,
    doc_id: str = Path(..., description="文档UUID（如：123e4567-e89b-12d3-a456-426614174000）"),
    request: DocUpdateRequest = Body(...),
    manual_doc_service: ManualDocService = Depends(Provide[Container.manual_doc_service]),
    _ = Depends(permission_checker(PermissionCode.MANUAL_DOC_UPDATE.value))
) -> DocUpdateResponse:
    """
    更新指定ID的手册文档：
    - 权限逻辑：架构原生支持“或关系”，满足以下任一条件即可访问：
      1. 超级管理员（通过CurrentSuperuser依赖注入校验）；
      2. 拥有manual:doc:update权限（通过@permission装饰器+permission_checker依赖校验）；
    - 核心逻辑：覆盖本地文件内容 + 更新数据库记录（时间字段自动转换为北京时间）；
    - 返回数据：更新后的文档全量信息（含原始文件名、脱敏路径、内容、创建人、分类等）
    """
    result = await manual_doc_service.update_manual_doc(doc_id, request, updated_by=current_user.id)
    if not result:
        raise HTTPException(status_code=404, detail=f"文档ID {doc_id} 不存在或已删除")
    return result

# 第78轮保留：删除文档接口（适配通用化delete逻辑，无修改）
@router.delete(
    "/{doc_id}",
    response_model=DocDeleteResponse,
    summary="删除文档",
    description="权限要求：超级管理员 **或** 拥有【manual:doc:delete】权限（架构原生支持，依赖注入自动实现）"
)
@permission(
    code=PermissionCode.MANUAL_DOC_DELETE.value,
    name="文档删除权限",
    description="软删除指定ID的手册文档（仅更新is_deleted=1，不物理删除）"
)
@inject
async def delete_manual_doc(
    _superuser: CurrentSuperuser,
    current_user: CurrentUser,  # 保留注入，后续若模型新增updated_by可直接使用
    doc_id: str = Path(..., description="文档UUID（如：123e4567-e89b-12d3-a456-426614174000）"),
    manual_doc_delete: ManualDocDelete = Body(...),  # 请求体获取删除理由
    manual_doc_service: ManualDocService = Depends(Provide[Container.manual_doc_service]),
    _ = Depends(permission_checker(PermissionCode.MANUAL_DOC_DELETE.value))
) -> DocDeleteResponse:
    """
    软删除指定ID的手册文档：
    - 权限逻辑：架构原生支持“或关系”，满足以下任一条件即可访问：
      1. 超级管理员（通过CurrentSuperuser依赖注入校验）；
      2. 拥有manual:doc:delete权限（通过@permission装饰器+permission_checker依赖校验）；
    - 核心逻辑：更新数据库is_deleted=1 + 记录删除理由，不物理删除文件/数据；
    - 返回数据：成功状态码 + 提示信息 + 删除时间
    """
    # 保留参数传递，Service层使用通用化update方法
    result = await manual_doc_service.delete_manual_doc(
        doc_id=doc_id,
        manual_doc_delete=manual_doc_delete,
        updated_by=current_user.id
    )
    return result

# 溯源记录（按开发手册分组）
## 手册9《MVP后端开发手册（三）：文档创建与详情接口》
# 43轮溯源：增量新增创建/详情接口，原有代码100%保留
# 45轮溯源：修复current_user参数注入语法错误，采纳开发者demo语法，解决AssertionError报错
# 49轮溯源：补充溯源注释，无代码逻辑修改
# 74轮溯源：①修改get_doc_list接口参数（offset/limit→page/page_size）；②调用方法改为get_doc_list_by_page；③消除DeprecationWarning导致的500错误
## 手册4《MVP后端开发手册（四）：文档更新与删除接口》
# 第78轮溯源：适配Repo层仅保留update方法，接口层无代码修改；
# 第77轮溯源：适配通用化update逻辑，①接口层无代码修改；②保留原有参数传递方式；③Service层实现通用化增量更新；
# 第76轮溯源：保留delete_manual_doc接口的updated_by参数传递，Service层不再使用该参数；
# 第75轮溯源：①优化delete_manual_doc接口，补充CurrentUser注入；②传递current_user.id作为updated_by参数；③规范Path/Body参数格式；
# 21轮溯源：新增update_manual_doc/delete_manual_doc接口，绑定权限校验，参数校验与响应格式统一
## 通用迭代轮次
# 23轮溯源：仅更新顶部注释留痕，无任何代码逻辑修改
# 26轮溯源：仅重构溯源记录格式（按手册分组），无代码逻辑/内容修改
# 28轮溯源：仅补充头部注释规范，无代码逻辑修改
# 29轮溯源：仅修正头部注释格式（上次更新/原上次更新单独分行），无代码逻辑修改