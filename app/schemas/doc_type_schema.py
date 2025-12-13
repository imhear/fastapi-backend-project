"""
开发手册相关的Pydantic Schemas
backend/app/schemas/doc_type_schema.py
关联手册：《MVP 后端开发手册（二）- 主体文件 V3.7.md》
上次更新：2025/12/2
Python 版本依赖：3.12.10（强制关联）
"""
from pydantic import BaseModel, Field
from typing import List
from app.schemas.base import BaseSchema  # 直接依赖：基础响应模型（18轮同步）

class DocTypeItem(BaseSchema):
    item_code: str = Field(..., description="分类编码（如logs/plans/guides/reports）")
    item_name: str = Field(..., description="分类名称（如日志类/计划类/指南类/报告类）")
    sort: int = Field(..., description="排序权重（数字越小越靠前，范围1-100）")

class DocTypeListResponse(BaseSchema):
    code: int = Field(200, description="状态码（成功返回200）")
    message: str = Field("success", description="响应信息（成功返回success）")
    data: List[DocTypeItem] = Field(..., description="分类列表数据，按sort升序排列")