"""
用户模块数据库模型文件
backend/app/db/models/user.py
上次更新：2025/12/1
"""
from sqlalchemy import Column, String, Boolean, DateTime, Text, Table, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from zoneinfo import ZoneInfo  # Python 3.9+内置，无需安装
import uuid

from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100))
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    # 关键修改：使用TIMESTAMPTZ（PostgreSQL专用）
    # SQLAlchemy会自动映射为带时区的时间类型
    last_login = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(ZoneInfo("UTC")))
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(ZoneInfo("UTC")),
        onupdate=lambda: datetime.now(ZoneInfo("UTC"))
    )

    # 使用字符串引用来避免循环导入
    roles = relationship("Role", secondary="user_roles", back_populates="users")

    # ------------------------------
    # 新增：用户-协作文档（多对多）反向关联
    # 与ManualDoc.collaborators的back_populates="collaborated_docs"对齐
    # 用途：预留多人协作，关联用户协作的所有文档
    # ------------------------------
    collaborated_docs = relationship(
        "ManualDoc",
        secondary="manual_doc_users",  # 字符串引用中间表，避免循环导入
        back_populates="collaborators",
        cascade="all"  # 仅保留all，移除delete-orphan（多对多禁用）
    )

    def __repr__(self):
        return f"<User(id={self.id}, username={self.username})>"


# 用户角色关联表（多对多）
user_roles = Table(
    'user_roles', Base.metadata,
    Column('user_id', String(36), ForeignKey('users.id'), primary_key=True),
    Column('role_id', String(36), ForeignKey('roles.id'), primary_key=True),
    Column('assigned_at', DateTime, default=datetime.utcnow)
)
