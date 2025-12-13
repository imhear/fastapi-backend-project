# 开发手册文档元数据表模型
# 存储文档核心信息，含2个多对多关联+1个一对多创建者关联
# backend/app/db/models/manual_doc.py
# 关联开发手册：开发手册9（核心功能：文档创建接口POST /api/v1/manual-docs、文档详情接口GET /api/v1/manual-docs/$DOC_ID）；原关联手册：《MVP 后端开发手册（二）- 主体文件 V3.7.md》
# （与开发手册6区分：开发手册6为基础分类/列表接口，开发手册9新增创建/详情接口）
# 上次更新：2025/12/06（第43轮：无代码修改，仅更新注释日期+补充开发手册9标识）
# Python 版本依赖：3.12.10（强制关联）
# 迭代记录：15-47轮（核心同步）+78-80轮（字段新增）+35轮（溯源补充）+36轮（全面检查+注释补充）+37轮（仅文件树展示筛选，无代码修改）+38轮（全量输出，无省略）+39轮（补充完整回复结构，无代码修改）+40轮（重新完整输出，修复截断，无内容修改）+42轮（仅更新注释日期）+43轮（无代码修改，仅更新注释日期+补充开发手册9标识）
from sqlalchemy import Column, String, Integer, DateTime, Index, ForeignKey, Table
from sqlalchemy.orm import relationship
from datetime import datetime
from zoneinfo import ZoneInfo
import uuid

from app.db.base import Base

# 多对多中间表1：文档-分类项（复用user_roles风格，含created_info追溯字段）
manual_doc_dict_items = Table(
    "manual_doc_dict_items",
    Base.metadata,
    Column(
        "manual_doc_id",
        String(36),
        ForeignKey("manual_docs.id", ondelete="CASCADE"),
        primary_key=True,
        comment="关联文档ID"
    ),
    Column(
        "dict_item_id",
        String(36),
        ForeignKey("base_dict_items.id", ondelete="CASCADE"),
        primary_key=True,
        comment="关联分类项ID"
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
    comment="文档与分类项的多对多关联表（支持一个文档多个分类，含追溯字段）"
)

# 多对多中间表2：文档-协作用户（新增，复用user_roles风格，含追溯字段）
manual_doc_users = Table(
    "manual_doc_users",
    Base.metadata,
    Column(
        "manual_doc_id",
        String(36),
        ForeignKey("manual_docs.id", ondelete="CASCADE"),
        primary_key=True,
        comment="关联文档ID"
    ),
    Column(
        "user_id",
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
        comment="关联协作用户ID"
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
        comment="协作关系创建时间"
    ),
    comment="文档与协作用户的多对多关联表（预留多人协作，含追溯字段）"
)

class ManualDoc(Base):
    __tablename__ = "manual_docs"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
        comment="主键ID（UUIDv4）"
    )
    filename = Column(String(255), nullable=False, comment="文档原文件名（含后缀）")
    file_path = Column(String(512), nullable=False, comment="文档本地存储路径")
    # 新增字段1：文件类型（如md/pdf/docx，为文件格式筛选、预览接口预留）
    file_type = Column(
        String(50),
        nullable=False,
        default="",
        index=True,
        comment="文件类型（如md/pdf/docx，纯后缀名，无点号）"
    )
    # 新增字段2：文件大小（字节数，为文件大小统计、容量限制接口预留）
    file_size = Column(
        Integer,
        nullable=False,
        default=0,
        comment="文件大小（单位：字节，默认0）"
    )
    # 新增字段3：文档激活状态（独立于软删除，为上下架、权限控制接口预留）
    is_active = Column(
        Integer,
        nullable=False,
        default=1,
        index=True,
        comment="激活状态（1-激活/上架，0-未激活/下架，默认1）"
    )
    # 新增字段4：文档描述（为文档详情、搜索接口预留）
    description = Column(
        String(512),
        nullable=True,
        default=None,
        comment="文档描述（简要说明文档用途、内容概述，预留搜索字段）"
    )
    # 保留一对多“创建者”字段（MVP阶段必填，明确文档归属）
    created_by = Column(
        String(36),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        comment="文档创建者ID（关联users表）"
    )
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(ZoneInfo("UTC")),
        nullable=False,
        comment="创建时间（UTC时区）"
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(ZoneInfo("UTC")),
        onupdate=lambda: datetime.now(ZoneInfo("UTC")),
        comment="更新时间（UTC时区，更新时自动刷新）"
    )
    is_deleted = Column(
        Integer,
        default=0,
        nullable=False,
        comment="软删除标记（0-未删除，1-已删除）"
    )
    delete_reason = Column(
        String(512),
        nullable=True,
        default=None,
        comment="删除理由（预留扩展接口，如“内容违规”“重复创建”）"
    )

    # 创建者关联（解决 created_by_user 引用错误）
    created_by_user = relationship(
        "User",
        backref="created_manual_docs",
        lazy="joined",
        foreign_keys=[created_by]
    )

    # 多对多关联1：文档-分类项（支持一个文档多个分类）
    doc_categories = relationship(
        "BaseDictItem",
        secondary=manual_doc_dict_items,
        back_populates="manual_docs",
        cascade="all"
    )

    # 多对多关联2：文档-协作用户（预留多人协作）
    collaborators = relationship(
        "User",
        secondary=manual_doc_users,
        back_populates="collaborated_docs",
        cascade="all"
    )

    # 索引优化
    __table_args__ = (
        Index("idx_created_by", "created_by"),
        Index("idx_is_deleted", "is_deleted"),
        Index("idx_file_type", "file_type"),
        Index("idx_is_active", "is_active"),
    )

    def __repr__(self):
        return f"<ManualDoc(id={self.id}, filename={self.filename}, file_type={self.file_type}, created_by={self.created_by}, delete_reason={self.delete_reason})>"

# 关联开发手册：MVP后端开发手册（三）：文档创建与详情接口（手册9）
# 第35轮溯源：仅补充注释，无代码逻辑/语法修改，自查无错误
# 第36轮溯源：全面检查无错误，补充updated_at/delete_reason字段注释（明确时区/自动刷新逻辑、示例删除理由场景），无逻辑改动，全量内容保留
# 第37轮溯源：仅调整文件树展示范围（隐藏无关文件），无代码/内容修改，全量保留
# 第38轮溯源：全量输出该文件，无省略，确保代码可直接落地，无其他修改
# 第39轮溯源：仅补充完整回复结构，无代码/内容修改，全量保留
# 第40轮溯源：重新完整输出，修复截断问题，无内容/结构修改
# 第42轮溯源：仅更新注释中的上次更新日期为2025/12/06，无任何代码逻辑/结构/关联关系修改，所有预留字段/参数均保留
# 第43轮溯源：无代码修改，仅补充开发手册9标识及接口说明，所有溯源记录保留，无删除/篡改