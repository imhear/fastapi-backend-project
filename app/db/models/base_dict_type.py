"""
基础字典类型表模型（基础配置模块核心表）
存储配置类型（如“文档分类”“用户状态”“系统参数”），与BaseDictItem为多对多关系
backend/app/db/models/base_dict_type.py
"""
from sqlalchemy import Column, String, Integer, DateTime, Table, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime
from zoneinfo import ZoneInfo
import uuid

from app.db.base import Base

# 多对多中间表：字典类型-字典项（复用user_roles风格，含created_info追溯字段）
base_dict_type_items = Table(
    "base_dict_type_items",
    Base.metadata,
    Column(
        "dict_type_id",
        String(36),
        ForeignKey("base_dict_types.id", ondelete="CASCADE"),
        primary_key=True,
        comment="关联字典类型ID"
    ),
    Column(
        "dict_item_id",
        String(36),
        ForeignKey("base_dict_items.id", ondelete="CASCADE"),
        primary_key=True,
        comment="关联字典项ID"
    ),
    Column(
        "created_info",
        String(100),
        nullable=True,
        comment="创建追溯信息（MVP后实现，格式：创建者ID+角色+API接口+设备IP）"
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        default=lambda: datetime.now(ZoneInfo("UTC")),
        comment="关联创建时间"
    ),
    comment="字典类型与字典项的多对多关联表（支持双向关联，含追溯字段）"
)

class BaseDictType(Base):
    __tablename__ = "base_dict_types"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
        comment="主键ID（UUIDv4，全局唯一）"
    )
    code = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
        comment="字典类型编码（唯一标识，如“manual_doc_type”）"
    )
    name = Column(
        String(100),
        nullable=False,
        comment="字典类型名称（如“文档分类”）"
    )
    status = Column(
        Integer,
        default=1,
        nullable=False,
        comment="状态（1-启用，0-禁用）"
    )
    sort = Column(
        Integer,
        default=0,
        nullable=False,
        comment="排序权重（数值越小越靠前）"
    )
    remark = Column(
        String(512),
        nullable=True,
        comment="备注（如“存储开发手册相关分类配置”）"
    )
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(ZoneInfo("UTC")),
        nullable=False,
        comment="创建时间（UTC时区）"
    )

    # 多对多关联：字典类型-字典项（参考User.roles实现，无comment参数）
    # 核心修改：移除delete-orphan（多对多关系非法配置，导致初始化失败）
    dict_items = relationship(
        "BaseDictItem",
        secondary=base_dict_type_items,
        back_populates="dict_types",
        cascade="all"  # 仅保留all，删除delete-orphan
    )

    def __repr__(self):
        return f"<BaseDictType(id={self.id}, code={self.code}, name={self.name})>"
