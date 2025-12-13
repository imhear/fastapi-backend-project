# 项目根目录：/Users/wutao/code/fastapi_demo/backend/app/schemas/doc_page_schema.py
from pydantic import BaseModel, Field
from typing import List, Dict
from app.schemas.base import BaseSchema  # 直接依赖：基础响应模型（18轮同步）
from app.schemas.doc_item_schema import DocItem  # 关联本模块响应模型（集中目录内引用）

class DocPageResponse(BaseSchema):
    code: int = Field(200, description="状态码（成功返回200）")
    message: str = Field("success", description="响应信息（成功返回success）")
    data: Dict[str, any] = Field(..., description="分页数据", example={
        "total": 50,
        "page": 1,
        "page_size": 10,
        "items": [DocItem(**{"id": "123e4567-e89b-12d3-a456-426614174000", "filename": "test.md", "type": "guides", "file_path": "/docs/guides/", "created_by": {"id": "123e4567-e89b-12d3-a456-426614174001", "username": "wt@wt.com"}, "created_at": "2025-12-01T10:00:00Z", "is_deleted": 0})]
    })