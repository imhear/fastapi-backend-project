# 文档更新接口Schema定义
# 文件相对项目根目录路径：backend/app/schemas/doc_update_schema.py
# 上次更新：2025/12/10（第30轮：补充DocUpdateRequest/DocUpdateResponse完整定义）
# 原上次更新：2025/12/07（第50轮：基础Schema结构定义）
from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime
from zoneinfo import ZoneInfo

from app.schemas import BaseSchema


# class DocUpdateRequest(BaseModel):
#     """文档更新接口请求模型"""
#     filename: str = Field(..., description="文档文件名（含后缀，仅支持.md/.txt）", min_length=1, max_length=255)
#     type: str = Field(..., description="分类编码（如logs/plans/guides/reports）", min_length=2, max_length=50)
#     content: str = Field(..., description="文档内容", min_length=1)
#     description: Optional[str] = Field(None, description="文档描述", max_length=512)
#
#     @validator("filename")
#     def validate_file_suffix(cls, v):
#         """校验文件后缀仅支持.md/.txt"""
#         if not (v.endswith(".md") or v.endswith(".txt")):
#             raise ValueError("仅支持.md或.txt格式的文件")
#         return v

class DocUpdateRequest(BaseSchema):
    """文档更新接口请求模型"""
    filename: str = Field(..., description="文档文件名（含后缀，仅支持.md/.txt）", min_length=1, max_length=255)
    type: str = Field(..., description="分类编码（如logs/plans/guides/reports）", min_length=2, max_length=50)
    content: str = Field(..., description="文档内容", min_length=1)
    description: Optional[str] = Field(None, description="文档描述", max_length=512)

    @validator("filename")
    def validate_file_suffix(cls, v):
        """校验文件后缀仅支持.md/.txt"""
        if not (v.endswith(".md") or v.endswith(".txt")):
            raise ValueError("仅支持.md或.txt格式的文件")
        return v

class DocUpdateResponse(BaseModel):
    """文档更新接口响应模型"""
    code: int = Field(200, description="状态码（200-成功）")
    message: str = Field("文档更新成功", description="提示信息")
    data: dict = Field(..., description="更新后的文档信息")

    class Config:
        """模型配置：支持从ORM对象直接初始化"""
        from_attributes = True

    @staticmethod
    def format_data(doc, content: str) -> dict:
        """格式化响应数据（转换UTC时间为北京时间）"""
        return {
            "id": doc.id,
            "filename": doc.filename,
            "file_path": doc.file_path,
            "file_type": doc.file_type,
            "file_size": doc.file_size,
            "description": doc.description or "",
            "type": doc.doc_categories[0].item_code if doc.doc_categories else "",
            "type_name": doc.doc_categories[0].item_name if doc.doc_categories else "",
            "created_by": doc.created_by,
            "created_by_username": doc.created_by_user.username if doc.created_by_user else "",
            "created_at": doc.created_at.astimezone(ZoneInfo("Asia/Shanghai")).strftime("%Y-%m-%d %H:%M:%S"),
            "updated_at": doc.updated_at.astimezone(ZoneInfo("Asia/Shanghai")).strftime("%Y-%m-%d %H:%M:%S"),
            "content": content,
            "is_active": doc.is_active,
            "is_deleted": doc.is_deleted
        }

# 溯源记录（按开发手册分组）
## 手册4《MVP后端开发手册（四）：文档更新与删除接口》
# 30轮溯源（代码逻辑修改，触发上次更新）：补充DocUpdateRequest/DocUpdateResponse完整定义，字段与接口逻辑匹配，无类型错误
# 31轮溯源：保留完整定义，无截断，沟通记录缩减为最新5轮，无代码修改
# 32轮溯源：仅修正头部注释触发逻辑（仅代码逻辑修改更新“上次更新”），无代码修改
# 33轮溯源：全量保留原有代码，无任何删除/篡改，仅同步注释触发逻辑修正
# 34轮溯源：仅校验注释完整性（路径+上次更新+原上次更新），无代码逻辑/内容修改
# 35轮溯源：无任何修改，全量保留原有代码/注释/溯源
# 36轮溯源：无任何修改，全量保留原有代码/注释/溯源
# 37轮溯源：无任何修改，全量保留原有代码/注释/溯源