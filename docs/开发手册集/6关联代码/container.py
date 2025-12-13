# 独立源码文件5：DI容器配置补充
## 对应项目文件路径：/Users/wutao/code/fastapi_demo/backend/app/di/container.py
## 代码类型：超20行核心源码（可直接复制落地）
## 关联手册：《MVP 后端开发手册（二）- 主体文件 V3.7.md》
## 代码块4项校验：☑ 无```标记 ☑ 标记完整 ☑ 语法类型正确 ☑ 内容无省略
## 代码完整性校验：☑ 导入语句完整 ☑ 核心逻辑无缺失 ☑ 可直接复制运行 ☑ 模型关联配置合规

# 项目根目录：/Users/wutao/code/fastapi_demo/backend/app/di/container.py
from dependency_injector import containers, providers
from app.db.repositories.user_repository import UserRepository
from app.db.repositories.role_repository import RoleRepository
from app.db.repositories.permission_repository import PermissionRepository
from app.services.user_service import UserService
from app.services.role_service import RoleService
from app.services.permission_service import PermissionService
# 新增：文档模块Repo/Service（同步更新自解释命名，与文件名一致）
from app.db.repositories.manual_doc_repository import ManualDocRepository
from app.services.manual_doc_service import ManualDocService
# 依赖：异步数据库会话
from app.api.v1.deps import get_async_db

class Container(containers.DeclarativeContainer):
    # 原有配置（接口路由层文件名变更不影响wiring配置，模块路径未变）
    wiring_config = containers.WiringConfiguration(modules=["app.api.v1.endpoints"])
    async_db = providers.Factory(get_async_db)

    # 原有模块注入
    user_repo = providers.Factory(UserRepository, db=async_db)
    user_service = providers.Factory(UserService, user_repo=user_repo)

    role_repo = providers.Factory(RoleRepository, db=async_db)
    role_service = providers.Factory(RoleService, role_repo=role_repo)

    permission_repo = providers.Factory(PermissionRepository, db=async_db)
    permission_service = providers.Factory(PermissionService, permission_repo=permission_repo)

    # 新增：文档模块注入（同步自解释命名）
    manual_doc_repo = providers.Factory(
        ManualDocRepository,
        db=async_db
    )
    manual_doc_service = providers.Factory(
        ManualDocService,
        doc_repo=manual_doc_repo
    )
