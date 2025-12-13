# 项目根目录：/Users/wutao/code/fastapi_demo/backend/app/schemas/doc_create_schema.py
# 功能：定义文档创建接口的请求/响应数据模型
# 依赖：app.schemas.base.BaseSchema（基础模型，18轮同步）
# 上次更新：2025/12/07（第50轮：新增zoneinfo时区转换逻辑，参考user.py实现，新增第50轮溯源）；原上次更新：2025/12/06（第48轮：补充description字段，优化file_type validator兼容手动传值，修复AttributeError）
from pydantic import BaseModel, Field, validator, model_validator
from typing import Optional
from datetime import datetime
from zoneinfo import ZoneInfo

from app.schemas.base import BaseSchema


# 第50轮新增：参考user.py的时间转换工具函数
def convert_to_beijing_time(dt: Optional[datetime]) -> Optional[datetime]:
    """将UTC时间的datetime对象转换为北京时间（Asia/Shanghai）"""
    if dt is None:
        return None
    beijing_tz = ZoneInfo("Asia/Shanghai")
    return dt.astimezone(beijing_tz)


class DocCreateRequest(BaseSchema):
    filename: str = Field(..., description="文档文件名（含后缀，仅支持.md/.txt）")
    type: str = Field(..., description="分类编码（仅支持logs/plans/bugs/guides）")
    content: str = Field(..., description="文档内容（纯文本或Markdown）")
    file_type: Optional[str] = Field(None, description="文件类型（自动提取：md/txt，无需手动传）")
    file_size: Optional[int] = Field(0, description="文件大小（字节，自动计算，无需手动传）")
    description: Optional[str] = Field("", description="文档描述（可选，默认空字符串）")

    @validator("filename")
    def validate_filename(cls, v):
        if not v.endswith((".md", ".txt")):
            raise ValueError("文件名必须包含后缀（.md/.txt）")
        return v

    @validator("type")
    def validate_type_code(cls, v):
        """强化分类编码校验：仅允许指定值，避免传值错误"""
        allowed_types = ["logs", "plans", "bugs", "guides"]
        if v not in allowed_types:
            raise ValueError(f"分类编码仅支持：{allowed_types}")
        return v

    @validator("file_type", always=True)
    def auto_extract_file_type(cls, v, values):
        """自动从filename提取file_type（兼容手动传值：去除.前缀，如.md→md）"""
        # 优先使用手动传值（去除.前缀）
        if v is not None:
            v = v.lstrip(".")
            if v in ["md", "txt"]:
                return v
        # 手动传值无效时，从filename提取
        if "filename" in values:
            filename = values["filename"]
            if filename.endswith(".md"):
                return "md"
            elif filename.endswith(".txt"):
                return "txt"
        return v

    @validator("file_size", always=True)
    def auto_calculate_file_size(cls, v, values):
        """自动从content计算文件大小（字节数）"""
        if "content" in values:
            content = values["content"]
            return len(content.encode("utf-8"))
        return v


# 第50轮核心：创建响应Schema，添加model_validator转换北京时间
class DocCreateResponse(BaseSchema):
    code: int = Field(201, description="响应码")
    message: str = Field("文档创建成功（已脱敏存储）", description="响应信息")
    data: dict = Field(..., description="响应数据")

    # 参考user.py的model_validator，转换时间字段为北京时间
    @model_validator(mode="after")
    def convert_timezones(self):
        """验证后将数据中的时间字段转换为北京时间"""
        if "created_at" in self.data:
            self.data["created_at"] = convert_to_beijing_time(self.data["created_at"])
        return self

# 关联开发手册：MVP后端开发手册（三）：文档创建与详情接口（手册9）
# 第50轮溯源：新增zoneinfo时区转换逻辑（convert_to_beijing_time+model_validator），保留所有原有溯源
# 第48轮溯源：补充description字段，优化file_type validator兼容手动传值，修复AttributeError，保留所有原有溯源
# 第47轮溯源：补充file_type/file_size字段，添加自动提取/校验逻辑，修复API测试AttributeError/ValueError，保留所有原有溯源
# 第46轮溯源：修复create_manual_doc函数参数顺序错误，调整参数顺序匹配users.py规范，保留所有原有溯源
# 第45轮溯源：修复current_user参数注入语法错误，采纳开发者demo语法，解决AssertionError，保留所有原有溯源
# 第44轮溯源：新增溯源记录，匹配permissions.py新增权限值，无代码修改，保留所有原有溯源
# 第43轮溯源：增量新增创建接口Schema，保留所有原有溯源