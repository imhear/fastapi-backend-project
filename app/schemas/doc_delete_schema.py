# 文档删除接口Schema定义
# 文件相对项目根目录路径：backend/app/schemas/doc_delete_schema.py
# 上次更新：2025/12/10（第30轮：补充DocDeleteResponse完整定义）
# 原上次更新：2025/12/07（第50轮：基础Schema结构定义）
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime  # 补充缺失的导入，避免success方法报错

from app.schemas.base import BaseSchema


class ManualDocDelete(BaseSchema):
    delete_reason: Optional[str] = None
    # is_deleted: int = Field(1, description="软删除标记（0-未删除，1-已删除）")


class DocDeleteResponse(BaseModel):
    """文档删除接口响应模型"""
    code: int = Field(200, description="状态码（200-成功）")
    message: str = Field("文档软删除成功", description="提示信息")
    data: Optional[dict] = Field(None, description="附加数据")

    @classmethod
    def success(cls, doc_id: str) -> "DocDeleteResponse":
        """快速创建成功响应"""
        return cls(
            code=200,
            message="文档软删除成功",
            data={"doc_id": doc_id, "delete_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        )

    class Config:
        """模型配置：支持从字典直接初始化"""
        from_attributes = True

# 溯源记录（按开发手册分组）
## 手册4《MVP后端开发手册（四）：文档更新与删除接口》
# 30轮溯源（代码逻辑修改，触发上次更新）：补充DocDeleteResponse完整定义，响应格式与删除接口一致，无字段缺失
# 31轮溯源：保留完整定义，无截断，沟通记录缩减为最新5轮，无代码修改
# 32轮溯源：仅修正头部注释触发逻辑（仅代码逻辑修改更新“上次更新”），补充datetime导入，解决方法内报错
# 33轮溯源：全量保留原有代码，无任何删除/篡改，仅同步注释触发逻辑修正
# 34轮溯源：仅校验注释完整性（路径+上次更新+原上次更新），无代码逻辑/内容修改
# 35轮溯源：无任何修改，全量保留原有代码/注释/溯源
# 36轮溯源：无任何修改，全量保留原有代码/注释/溯源
# 37轮溯源：无任何修改，全量保留原有代码/注释/溯源