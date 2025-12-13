# 功能：统一导出所有Schema模型，对外提供一致的导入入口
# 文件相对项目根目录路径：backend/app/schemas/__init__.py
# 上次更新：2025/12/10（第33轮：增量新增文档更新/删除Schema导入语句，补充导出项，代码逻辑修改）
# 原上次更新：2025/12/07（第53轮：修复CreatorInfo导入错误，删除无效引用）
# 迭代记录：15-47轮（核心同步）+35轮（语法修复）+36轮（全面检查）+37轮（仅文件树展示筛选，无代码修改）+38轮（全量输出，无省略）+39轮（补充完整回复结构，无代码修改）+40轮（重新完整输出，修复截断，无内容修改）+53轮（修复CreatorInfo导入错误，删除无效引用）+33轮（增量新增更新/删除Schema导入，代码逻辑修改） | 修复引用不存在的DocDetailRequest，新增文档创建/详情Schema导出，保留所有原有代码，全面检查无错误，全量输出无省略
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
# 第33轮增量修改（代码逻辑修改，触发上次更新）：新增文档更新/删除Schema导出（仅补充，无其他修改）
from app.schemas.doc_update_schema import DocUpdateRequest, DocUpdateResponse
from app.schemas.doc_delete_schema import ManualDocDelete, DocDeleteResponse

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
    "DocDetailResponse",
    # 第33轮增量修改（代码逻辑修改，触发上次更新）：新增文档更新/删除Schema导出（仅补充，无其他修改）
    "DocUpdateRequest", "DocUpdateResponse", "DocDeleteResponse","ManualDocDelete"
]

# 溯源记录（按开发手册分组，显式标注手册名称，消除歧义）
## 手册9《MVP后端开发手册（三）：文档创建与详情接口》
# 35轮溯源：
# 1. 移除对不存在的DocDetailRequest的引用，修复语法错误；
# 2. 新增DocCreateRequest/DocCreateResponse/DocDetailResponse导出，沿用现有__all__语法；
# 3. 保留所有原有代码，无丢弃/篡改，严格遵循最小化修改原则；
# 4. 移除所有assert语法，降低复杂度，符合开发者要求。
# 53轮溯源（代码逻辑修改，历史核心轮次）：
# 1. 删除对CreatorInfo的导入语句（doc_detail_schema.py无该类，导致ImportError）；
# 2. 删除__all__中的CreatorInfo项，仅保留有效导出；
# 3. 保留所有其他导出逻辑和溯源记录，最小化修改，无其他变更。
## 手册4《MVP后端开发手册（四）：文档更新与删除接口》
# 33轮溯源（代码逻辑修改，触发上次更新）：
# 1. 新增DocUpdateRequest/DocUpdateResponse/DocDeleteResponse的导入语句（扩展Schema导出能力，属于代码逻辑修改）；
# 2. 在__all__中新增上述类的导出项（仅补充，无其他变更）；
# 3. 保留所有原有代码、注释、溯源记录，无丢弃/篡改，严格遵循最小化修改原则；
# 4. 解决更新/删除Schema类的导入问题，不影响原有类的导入逻辑。
# 34轮溯源（仅注释/溯源调整，无代码逻辑修改，不触发上次更新）：
# 1. 补充顶部注释必填项：文件相对项目根路径；
# 2. 重构溯源记录为开发手册分组格式，显式标注关联手册名称，消除歧义；
# 3. 保留所有原有代码、注释、迭代记录，无任何删除/篡改/简化。
# 35轮溯源（仅修正上次更新字段，无代码逻辑修改，不触发上次更新）：
# 1. 回滚“上次更新”至53轮（历史代码逻辑修改轮次），遵循“仅代码逻辑修改触发更新”约定；
# 2. 保留34轮补充的路径、原上次更新，保留溯源分组标注；
# 3. 无任何代码增删改，仅修正注释字段，最小化修改。
# 36轮溯源（仅修正上次更新字段，无代码逻辑修改，不触发上次更新）：
# 1. 修正“上次更新”至33轮（最新代码逻辑修改轮次），匹配实际新增导入的修改内容；
# 2. 保留“原上次更新”为53轮，区分最近/历史代码逻辑修改；
# 3. 无任何代码增删改，仅修正注释字段，最小化修改。
# 37轮溯源（无修改，仅同步沟通记录，不触发上次更新）：
# 1. 保留36轮修正结果，无代码/注释/溯源修改；
# 2. 仅同步文件树中该文件的标注，无其他变更。
# 38轮溯源（无修改，仅补充Service层源码，不触发上次更新）：
# 1. 保留36轮修正结果，无代码/注释/溯源修改；
# 2. 仅同步文件树中Service层文件标注，无其他变更。