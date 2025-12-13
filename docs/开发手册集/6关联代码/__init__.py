# 独立源码文件4：全局Schema统一导出
## 对应项目文件路径：/Users/wutao/code/fastapi_demo/backend/app/schemas/__init__.py
## 代码类型：超20行核心源码（可直接复制落地）
## 关联手册：《MVP 后端开发手册（二）- 主体文件 V3.7.md》
## 代码块4项校验：☑ 无```标记 ☑ 标记完整 ☑ 语法类型正确 ☑ 内容无省略
## 代码完整性校验：☑ 导入语句完整 ☑ 核心逻辑无缺失 ☑ 可直接复制运行 ☑ 模型关联配置合规

# 项目根目录：/Users/wutao/code/fastapi_demo/backend/app/schemas/__init__.py
from app.schemas.base import BaseSchema, PageSchema
from app.schemas.user import (
    UserBase,
    UserCreate,
    UserUpdate,
    UserInDBBase,
    UserInDB,
    UserOut,
    UserList,
    UserLogin,
    Token,
    TokenPayload,
    PasswordResetRequest,
    PasswordReset,
)
from app.schemas.role import (
    RoleBase,
    RoleCreate,
    RoleUpdate,
    RoleInDBBase,
    RoleInDB,
    RoleOut,
    RoleList,
    RolePermissionUpdate,
)
from app.schemas.permission import (
    PermissionBase,
    PermissionCreate,
    PermissionUpdate,
    PermissionInDBBase,
    PermissionInDB,
    PermissionOut,
    PermissionList,
)
# 新增：文档管理相关Schema导出（同步更新文件名，集中目录内引用）
from app.schemas.doc_type_schema import DocTypeItem, DocTypeListResponse
from app.schemas.doc_item_schema import UserInfo, DocItem
from app.schemas.doc_page_schema import DocPageResponse

__all__ = [
    # 基础Schema
    "BaseSchema",
    "PageSchema",
    # 用户相关
    "UserBase",
    "UserCreate",
    "UserUpdate",
    "UserInDBBase",
    "UserInDB",
    "UserOut",
    "UserList",
    "UserLogin",
    "Token",
    "TokenPayload",
    "PasswordResetRequest",
    "PasswordReset",
    # 角色相关
    "RoleBase",
    "RoleCreate",
    "RoleUpdate",
    "RoleInDBBase",
    "RoleInDB",
    "RoleOut",
    "RoleList",
    "RolePermissionUpdate",
    # 权限相关
    "PermissionBase",
    "PermissionCreate",
    "PermissionUpdate",
    "PermissionInDBBase",
    "PermissionInDB",
    "PermissionOut",
    "PermissionList",
    # 文档管理相关（新增）
    "DocTypeItem",
    "DocTypeListResponse",
    "UserInfo",
    "DocItem",
    "DocPageResponse",
]
