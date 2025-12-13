"""
基础字典项表模型（基础配置模块配套表）
存储具体配置选项（如“日志”“计划”），与BaseDictType、ManualDoc均为多对多关系
backend/app/db/models/base_dict_item.py
"""
from sqlalchemy import Column, String, Integer, DateTime, Index
from sqlalchemy.orm import relationship
from datetime import datetime
from zoneinfo import ZoneInfo
import uuid

from app.db.base import Base

class BaseDictItem(Base):
    __tablename__ = "base_dict_items"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
        comment="主键ID（UUIDv4）"
    )
    item_code = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
        comment="字典项编码（唯一标识，如“logs”“plans”）"
    )
    item_name = Column(
        String(100),
        nullable=False,
        comment="字典项名称（如“日志”“计划”）"
    )
    parent_id = Column(
        String(36),
        nullable=True,
        default=None,
        index=True,
        comment="父项ID（预留树形结构）"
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
        comment="排序权重（同类型下排序）"
    )
    remark = Column(
        String(512),
        nullable=True,
        comment="备注（如“开发手册日志类文档标识”）"
    )
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(ZoneInfo("UTC")),
        nullable=False,
        comment="创建时间（UTC时区）"
    )

    # 多对多关联1：字典项-字典类型（与BaseDictType.dict_items双向对齐）
    dict_types = relationship(
        "BaseDictType",
        secondary="base_dict_type_items",  # 字符串引用中间表
        back_populates="dict_items"
    )

    # 多对多关联2：字典项-文档（与ManualDoc.doc_categories双向对齐）
    manual_docs = relationship(
        "ManualDoc",
        secondary="manual_doc_dict_items",  # 字符串引用中间表
        back_populates="doc_categories"
    )

    def __repr__(self):
        return f"<BaseDictItem(id={self.id}, item_code={self.item_code}, item_name={self.item_name})>"
