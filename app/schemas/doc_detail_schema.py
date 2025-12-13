# 开发手册模块详情接口Schema
# backend/app/schemas/doc_detail_schema.py
# 关联开发手册：开发手册9（文档详情接口）
# 上次更新：2025/12/07（第53轮：验证无CreatorInfo类，新增第53轮溯源，无代码逻辑修改）；原上次更新：2025/12/07（第52轮：参考doc_item_schema.py修复UserInfo引用，从doc_item_schema导入，删除自定义类，新增第52轮溯源）
from pydantic import BaseModel, Field, model_validator
from typing import Optional, Dict, List
from datetime import datetime
from zoneinfo import ZoneInfo

from app.schemas.base import BaseSchema
# 第52轮修复：参考doc_item_schema.py，从doc_item_schema导入UserInfo（而非自定义/从user.py导入）
from app.schemas.doc_item_schema import UserInfo

# 第50轮保留：参考user.py的时间转换工具函数
def convert_to_beijing_time(dt: Optional[datetime]) -> Optional[datetime]:
    """将UTC时间的datetime对象转换为北京时间（Asia/Shanghai）"""
    if dt is None:
        return None
    beijing_tz = ZoneInfo("Asia/Shanghai")
    return dt.astimezone(beijing_tz)

# 分类信息Schema
class CategoryInfo(BaseSchema):
    item_code: str = Field(..., description="分类编码")
    item_name: str = Field(..., description="分类名称")

# 详情响应数据Schema
class DocDetailData(BaseSchema):
    id: str = Field(..., description="文档UUID")
    filename: str = Field(..., description="原始文件名（脱敏前）")
    file_type: str = Field(..., description="文件类型（md/txt）")
    file_size: int = Field(..., description="文件大小（字节）")
    file_path: str = Field(..., description="脱敏后的本地存储路径")
    content: str = Field(..., description="文档内容")
    category: Optional[CategoryInfo] = Field(None, description="分类信息")
    description: str = Field("", description="文档描述")
    created_by: UserInfo = Field(..., description="创建人信息")  # 复用doc_item_schema的UserInfo
    created_at: datetime = Field(..., description="创建时间（北京时间）")
    updated_at: datetime = Field(..., description="更新时间（北京时间）")
    is_active: bool = Field(..., description="是否启用")
    is_deleted: bool = Field(..., description="是否删除")

# 第50轮保留：详情响应Schema，添加model_validator转换北京时间
class DocDetailResponse(BaseSchema):
    code: int = Field(200, description="响应码")
    message: str = Field("success", description="响应信息")
    data: DocDetailData = Field(..., description="响应数据")

    # 参考user.py的model_validator，转换时间字段为北京时间
    @model_validator(mode="after")
    def convert_timezones(self):
        """验证后将数据中的时间字段转换为北京时间"""
        self.data.created_at = convert_to_beijing_time(self.data.created_at)
        self.data.updated_at = convert_to_beijing_time(self.data.updated_at)
        return self

# 关联开发手册：MVP后端开发手册（三）：文档创建与详情接口（手册9）
# 第53轮溯源：验证无CreatorInfo类，新增第53轮溯源注释，无代码逻辑修改
# 第52轮溯源：参考doc_item_schema.py修复UserInfo引用（从doc_item_schema导入），删除自定义类，保留所有原有溯源
# 第51轮溯源：修复UserInfo引用错误（自定义类），保留所有原有溯源
# 第50轮溯源：新增zoneinfo时区转换逻辑（convert_to_beijing_time+model_validator），保留所有原有溯源
# 第49轮溯源：新增溯源注释，无代码逻辑修改，保留所有原有溯源
# 第48轮溯源：新增溯源注释，无代码逻辑修改，保留所有原有溯源
# 第47轮溯源：新增溯源注释，无代码逻辑修改，保留所有原有溯源
# 第46轮溯源：新增溯源注释，无代码逻辑修改，保留所有原有溯源
# 第45轮溯源：新增溯源注释，无代码逻辑修改，保留所有原有溯源
# 第44轮溯源：新增溯源注释，无代码逻辑修改，保留所有原有溯源
# 第43轮溯源：增量新增详情接口Schema，保留所有原有溯源