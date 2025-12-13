# Python 导入的最佳实践-mac系统
Author:Wu Tao  
Status:Active  
Type:Informational  
Created:2025-09-29  
Post-History:2025-09-29 

1. 明确归类导入：将标准库（如 datetime）、第三方库（如 fastapi）、本地模块（如 
   app.db.models）的导入分开， 提高可读性：
```python
# 1. 标准库导入
from datetime import datetime
from typing import Optional

# 2. 第三方库导入
from fastapi import HTTPException
from pydantic import ValidationError

# 3. 本地模块导入
from app.core.security import get_password_hash
from app.db.repositories.user_repository import UserRepository
```
2. 避免循环导入：若导入时出现 ImportError，检查是否存在 “模块 A 导入模块 B，模块 B 又
   导入模块 A” 的情况，可通过 “延迟导入” 或 “字符串引用”（如模型关系定义）解决。
3. 使用类型提示：对时间字段添加类型提示（如 last_login: Optional[datetime] = 
   None），增强代码的类型安全性。
修复后，登录功能会正常更新 last_login 字段，完全符合 DI 分层架构的职责划分（Service 层
处理业务逻辑，Repo 层处理数据库操作）。