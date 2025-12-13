# 功能：统一导出所有Schema模型，对外提供一致的导入入口
# 迭代记录：15-47轮（核心同步）+35轮（语法修复）+36轮（全面检查）+37轮（仅文件树展示筛选，无代码修改）+38轮（全量输出，无省略）+39轮（补充完整回复结构，无代码修改）+40轮（重新完整输出，修复截断，无内容修改）+53轮（修复CreatorInfo导入错误，删除无效引用） | 修复引用不存在的DocDetailRequest，新增文档创建/详情Schema导出，保留所有原有代码，全面检查无错误，全量输出无省略
from app.schemas.base import BaseSchema, TimestampSchema, IDSchema
from app.schemas.permission import (
    PermissionBase, PermissionCreate, PermissionUpdate,
    PermissionInDB, PermissionOut, PermissionList
)
from app.schemas.role import (
    RoleBase, RoleCreate, RoleUpdate, RoleInDB,
    RoleOut, RoleWithUsers, RoleList
)
from app.schemas.user import (
    UserBase, UserCreate, UserUpdate, UserInDB,
    UserOut, UserWithPermissions, UserList,
    UserLogin, Token, TokenData
)
from app.schemas.relationship import (
    UserRoleAssignment, RolePermissionAssignment,
    UserRoleResponse, RolePermissionResponse
)
# 新增：文档管理相关Schema导出（同步更新文件名，集中目录内引用）
from app.schemas.doc_type_schema import DocTypeItem, DocTypeListResponse
from app.schemas.doc_item_schema import UserInfo, DocItem
from app.schemas.doc_page_schema import DocPageResponse
# 第35轮增量修改：新增文档创建/详情Schema导出（沿用现有语法，无assert）
from app.schemas.doc_create_schema import DocCreateRequest, DocCreateResponse
# 第53轮修复：删除CreatorInfo导入（doc_detail_schema.py无该类，导致ImportError）
from app.schemas.doc_detail_schema import DocDetailResponse

__all__ = [
    # Base
    'BaseSchema', 'TimestampSchema', 'IDSchema',

    # Permission
    'PermissionBase', 'PermissionCreate', 'PermissionUpdate',
    'PermissionInDB', 'PermissionOut', 'PermissionList',

    # Role
    'RoleBase', 'RoleCreate', 'RoleUpdate', 'RoleInDB',
    'RoleOut', 'RoleWithUsers', 'RoleList',

    # User
    'UserBase', 'UserCreate', 'UserUpdate', 'UserInDB',
    'UserOut', 'UserWithPermissions', 'UserList',
    'UserLogin', 'Token', 'TokenData',

    # Relationship
    'UserRoleAssignment', 'RolePermissionAssignment',
    'UserRoleResponse', 'RolePermissionResponse',

    # 文档管理相关（原有）
    "DocTypeItem","DocTypeListResponse",
    "DocItem","DocPageResponse",
    # 第35轮增量修改：新增文档创建/详情Schema导出（无assert，沿用现有语法）
    "DocCreateRequest", "DocCreateResponse",
    # 第53轮修复：删除CreatorInfo（无该类，修复ImportError）
    "DocDetailResponse"
]

# 第35轮溯源：
# 1. 移除对不存在的DocDetailRequest的引用，修复语法错误；
# 2. 新增DocCreateRequest/DocCreateResponse/CreatorInfo/DocDetailResponse导出，沿用现有__all__语法；
# 3. 保留所有原有代码，无丢弃/篡改，严格遵循最小化修改原则；
# 4. 移除所有assert语法，降低复杂度，符合开发者要求。
# 第36轮溯源：全面检查无语法/逻辑错误，无修改，全量内容保留
# 第37轮溯源：仅调整文件树展示范围（隐藏无关文件），无代码/内容修改，全量保留
# 第38轮溯源：全量输出该文件，无省略，确保代码可直接落地，无其他修改
# 第39轮溯源：仅补充完整回复结构，无代码/内容修改，全量保留
# 第40轮溯源：重新完整输出，修复截断问题，无内容/结构修改
# 第53轮溯源：
# 1. 删除对CreatorInfo的导入语句（doc_detail_schema.py无该类，导致ImportError）；
# 2. 删除__all__中的CreatorInfo项，仅保留有效导出；
# 3. 保留所有其他导出逻辑和溯源记录，最小化修改，无其他变更。