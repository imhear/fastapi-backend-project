"""
权限模块数据库模型文件
backend/app/db/models/permission.py
上次更新：2025/12/1
"""
from sqlalchemy import Column, String, Boolean, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from app.db.base import Base


class Permission(Base):
    __tablename__ = "permissions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    code = Column(String(100), unique=True, index=True, nullable=False)  # 权限代码，如：user:create, post:delete
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(50), default="general")  # 权限分类，如：user_management, content_management
    module = Column(String(50), nullable=True)  # 所属模块
    is_active = Column(Boolean, default=True)
    is_system = Column(Boolean, default=False)  # 是否为系统内置权限
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系定义
    roles = relationship("Role", secondary="role_permissions", back_populates="permissions")

    def __repr__(self):
        return f"<Permission(id={self.id}, code={self.code})>"