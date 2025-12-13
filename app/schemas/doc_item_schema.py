"""
开发手册相关的Pydantic Schemas
backend/app/schemas/doc_item_schema.py
关联手册：《MVP 后端开发手册（二）- 主体文件 V3.7.md》
上次更新：2025/12/2
Python 版本依赖：3.12.10（强制关联）
"""
from pydantic import BaseModel, Field
from datetime import datetime
from app.schemas.base import BaseSchema  # 直接依赖：基础响应模型（18轮同步）

class UserInfo(BaseSchema):
    id: str = Field(..., description="创建人ID（UUID格式）")
    username: str = Field(..., description="创建人用户名（如wt@wt.com）")

class DocItem(BaseSchema):
    id: str = Field(..., description="文档ID（UUID格式，与manual_docs表id字段一致）")
    filename: str = Field(..., description="文档文件名（含后缀，如manual_guide.md）")
    type: str = Field(..., description="分类编码（关联base_dict_items表item_code字段）")
    file_path: str = Field(..., description="文档存储路径（如/Users/wutao/code/fastapi_demo/docs/guides/）")
    created_by: UserInfo = Field(..., description="创建人信息（关联users表）")
    created_at: datetime = Field(..., description="创建时间（UTC格式，如2025-12-01T10:00:00Z）")
    is_deleted: int = Field(..., description="软删除标记（0=未删除，1=已删除，默认返回0）")
