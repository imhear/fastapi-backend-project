"""
模型统一导出文件，解决循环依赖问题，按依赖顺序导入并导出所有模型及中间表
backend/app/db/models/__init__.py
上次更新：2025/11/27
"""
# 首先导入Base
from app.db.base import Base

# 然后导入各个模型（严格按依赖顺序：先无依赖，后有依赖）
from app.db.models.permission import Permission
from app.db.models.role import Role, role_permissions
from app.db.models.user import User, user_roles
# 新增：基础配置模块模型（按依赖顺序）
from app.db.models.base_dict_type import BaseDictType, base_dict_type_items
from app.db.models.base_dict_item import BaseDictItem
# 新增：开发手册文档模型（含2个中间表）
from app.db.models.manual_doc import ManualDoc, manual_doc_dict_items, manual_doc_users

# 导出所有模型+中间表（按导入顺序排列，便于维护）
__all__ = [
    'Base',
    'User',
    'Role',
    'Permission',
    'user_roles',
    'role_permissions',
    # 新增：基础配置模块模型+中间表
    'BaseDictType',
    'BaseDictItem',
    'base_dict_type_items',
    # 新增：开发手册文档模型+中间表（含协作表）
    'ManualDoc',
    'manual_doc_dict_items',
    'manual_doc_users',  # 协作中间表导出
]