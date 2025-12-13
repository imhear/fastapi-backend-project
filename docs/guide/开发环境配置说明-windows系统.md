# 开发环境配置说明-mac系统
Author:Wu Tao  
Status:Active  
Type:Informational  
Created:2025-09-17  
Post-History:2025-09-17 

## 前置条件
### windows系统
```
1.github克隆并下载代码库压缩包：full-stack-fastapi-template-master.zip  
2.解压项目到windows目录：E:\code\full-stack-fastapi-template-master  
3.重命名项目目录：E:\code\FastAPIDemo2  
4.右键E:\code\FastAPIDemo1\backend -> 将目录标记为 -> 源代码根目录  
5.下载并安装windows版数据库软件:postgresql-17.6-1-windows-x64.exe  
6.确认已上一步附带安装可视化数据库操作软件:pgAdmin 4（首次打开设置超级管理员密码，后面要用）
7.下载并安装IDE：pycharm-2025.2.0.1.exe  
8.下载并安装python：python-3.12.10-amd64.exe  
```

## 第1步：新建虚拟环境并激活
### pycharm命令行中
```pycharm命令行中
PS E:\code\FastAPIDemo1> cd .\backend\
PS E:\code\FastAPIDemo1\backend> pwd

Path                        
----                        
E:\code\FastAPIDemo1\backend
PS E:\code\FastAPIDemo1\backend> python -V
Python 3.12.10
PS E:\code\FastAPIDemo1\backend> python -m venv .venv
PS E:\code\FastAPIDemo1\backend> cd .\.venv\
PS E:\code\FastAPIDemo1\backend\.venv> .\Scripts\activate
(.venv) PS E:\code\FastAPIDemo1\backend\.venv> 
```

### 在IDE中，为项目配置新python解释器
文件 - 设置 - Python - 解释器 - 添加解释器 - 添加本地解释器 - 选择已有解释器 - 选择现有 - 类型选虚拟环境 - 解释器选择：E:\code\FastAPIDemo2\backend\.venv\Scripts\python.exe

## 第2步：Python虚拟环境中使用阿里源配置Poetry并安装依赖
### python虚拟环境中
```python虚拟环境中
# 1.使用阿里云镜像安装Poetry
(.venv) PS E:\code\FastAPIDemo1\backend> pip install poetry -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com
#  2.升级pip到最新版本
[notice] A new release of pip is available: 25.0.1 -> 25.2                                                                                                       
[notice] To update, run: python.exe -m pip install --upgrade pip                                                                                                 
(.venv) PS E:\code\FastAPIDemo1\backend>  python.exe -m pip install --upgrade pip
Successfully installed pip-25.2
# 3.配置Poetry默认使用阿里源
(.venv) PS E:\code\FastAPIDemo1\backend> poetry config repositories.aliyun https://mirrors.aliyun.com/pypi/simple/
(.venv) PS E:\code\FastAPIDemo1\backend> poetry config virtualenvs.in-project true  # 推荐：将虚拟环境创建在项目内
(.venv) PS E:\code\FastAPIDemo1\backend> poetry config installer.max-workers 10  # 加速安装
4.安装依赖
(.venv) PS E:\code\FastAPIDemo1\backend> poetry install
```

## 第3步：配置数据库连接参数并创建数据库实体
### IDE中，环境配置文件：E:\code\FastAPIDemo2\.env
```python配置文件
# Backend
BACKEND_CORS_ORIGINS="http://localhost,http://localhost:5173,https://localhost,https://localhost:5173,http://localhost.tiangolo.com"
SECRET_KEY=改成你自己的密钥
FIRST_SUPERUSER=改成你自己的超级管理员账号,邮箱格式
FIRST_SUPERUSER_PASSWORD=改成你自己的超级管理员密码

# Postgres
POSTGRES_SERVER=改成你自己的数据库实例所在服务器ip
POSTGRES_PORT=改成你自己的数据库连接端口号
POSTGRES_DB=改成你自己的数据库实例名称
POSTGRES_USER=改成你自己的数据库连接账号
POSTGRES_PASSWORD=改成你自己的数据库连接密码
```
### 创建数据库实体
```终端中，使用 Homebrew 默认方式创建数据库
# 直接使用 createdb 命令（无需 sudo）
createdb fastapi_demo_1
```

## 第4步：使用alembic初始化数据库表结构

### python虚拟环境中
#### 情况一：如果这是全新项目且数据库为空
```python虚拟环境中
(.venv) PS E:\code\FastAPIDemo1\backend> alembic stamp head  # 标记当前数据库为最新版本
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.

(.venv) PS E:\code\FastAPIDemo1\backend> alembic revision --autogenerate -m "init_db_20250922"
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.autogenerate.compare] Detected added table 'user'
INFO  [alembic.autogenerate.compare] Detected added index 'ix_user_email' on '('email',)'
INFO  [alembic.autogenerate.compare] Detected added table 'item'
Generating E:\code\FastAPIDemo1\backend\app\alembic\versions\ec9e27189fdc_init_db_20250917.py ...  done

(.venv) PS E:\code\FastAPIDemo1\backend> alembic upgrade head                                 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade  -> ec9e27189fdc, init_db_20250917
```

## 第5步：使用脚本文件创建超级管理员账号，实际上不是超级管理员
### python虚拟环境中
```python虚拟环境中
# 如果偷懒拷贝了上个项目的虚拟环境配置文件，那么请参考：backend/docs/bugs/在新目录下运行脚本，但 Python 解释器却加载了旧目录中的代码.md

((.venv) ) wutaodeMacBook-Pro:backend wutao$ python app/initial_data.py 
INFO:__main__:Creating initial data
WARNING:passlib.handlers.bcrypt:(trapped) error reading bcrypt version
Traceback (most recent call last):
  File "/Users/wutao/code/fastapi_demo/backend/.venv/lib/python3.12/site-packages/passlib/handlers/bcrypt.py", line 620, in _load_backend_mixin
    version = _bcrypt.__about__.__version__
              ^^^^^^^^^^^^^^^^^
AttributeError: module 'bcrypt' has no attribute '__about__'
INFO:__main__:Initial data created
```

## 第6步：启动fastapi后端项目
### python虚拟环境中
```python虚拟环境中
(.venv) PS E:\code\FastAPIDemo1\backend> uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload                                       
INFO:     Will watch for changes in these directories: ['E:\\code\\FastAPIDemo1\\backend']
INFO:     Uvicorn running on http://0.0.0.0:8008 (Press CTRL+C to quit)
INFO:     Started reloader process [8612] using WatchFiles
INFO:     Started server process [10156]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

## 开发环境配置完成，现在可以开发你自己的功能了

## 扩展：设置swagger文档依赖项为本地资源

### IDE中，新建目录：backend/app/api/static/swagger-ui
下载3个文件拷贝到该目录下：favicon.png、swagger-ui.css、swagger-ui-bundle.js

### IDE中，修改应用入口文件：backend/app/main.py
```python
# backend/app/main.py

import sentry_sdk
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.openapi.docs import get_swagger_ui_html, get_swagger_ui_oauth2_redirect_html
from fastapi.routing import APIRoute
from starlette.middleware.cors import CORSMiddleware
from pathlib import Path

from app.api.main import api_router
from app.core.config import settings


def custom_generate_unique_id(route: APIRoute) -> str:
    """增强路由ID生成函数，处理无tags情况"""
    if not route.tags:
        return f"untagged-{route.name}"
    return f"{route.tags[0]}-{route.name}" if route.tags else f"notag-{route.name}"

# Sentry初始化
if settings.SENTRY_DSN and settings.ENVIRONMENT != "local":
    sentry_sdk.init(dsn=str(settings.SENTRY_DSN), enable_tracing=True)

app = FastAPI(
    docs_url=None,
    redoc_url=None,
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    generate_unique_id_function=custom_generate_unique_id,
)

# 构建跨平台兼容的静态文件路径
static_dir = Path(__file__).parent / "api" / "static" / "swagger-ui"

# 确保静态文件目录存在
if not static_dir.exists():
    raise RuntimeError(f"Swagger UI静态文件目录不存在: {static_dir}")

# 挂载静态文件目录
app.mount(
    "/static/swagger-ui",
    StaticFiles(directory=str(static_dir)),
    name="swagger_static"
)


# 自定义Swagger UI路由
@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui_html():
    return get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=f"{app.title} - Swagger UI",
        swagger_js_url="/static/swagger-ui/swagger-ui-bundle.js",
        swagger_css_url="/static/swagger-ui/swagger-ui.css",
        swagger_favicon_url="/static/swagger-ui/favicon.png",
        oauth2_redirect_url=app.swagger_ui_oauth2_redirect_url,
    )

# OAuth2重定向路由
@app.get(app.swagger_ui_oauth2_redirect_url, include_in_schema=False)
async def swagger_ui_redirect():
    return get_swagger_ui_oauth2_redirect_html()

# Set all CORS enabled origins
if settings.all_cors_origins:
    app.add_middleware(
        CORSMiddleware,
        # allow_origins=settings.all_cors_origins,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["*"],
    )

app.include_router(api_router, prefix=settings.API_V1_STR)
```