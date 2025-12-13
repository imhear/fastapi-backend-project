"""
开发手册相关的Pydantic Schemas
backend/app/schemas/doc_page_schema.py
关联手册：《MVP 后端开发手册（二）- 主体文件 V3.7.md》
上次更新：2025/12/2
Python 版本依赖：3.12.10（强制关联）
"""
from pydantic import BaseModel, Field
from typing import List, Dict, Any
from app.schemas.base import BaseSchema
from app.schemas.doc_item_schema import DocItem

class DocPageResponse(BaseSchema):
    code: int = Field(200, description="状态码（成功返回200）")
    message: str = Field("success", description="响应信息（成功返回success）")
    data: Dict[str, Any] = Field(..., description="分页数据", example={
        "total": 50,
        "page": 1,
        "page_size": 10,
        "items": [DocItem(**{"id": "123e4567-e89b-12d3-a456-426614174000", "filename": "test.md", "type": "guides", "file_path": "/docs/guides/", "created_by": {"id": "123e4567-e89b-12d3-a456-426614174001", "username": "wt@wt.com"}, "created_at": "2025-12-01T10:00:00Z", "is_deleted": 0})]
    })