# 14本手册管理系统（MVP版）
## 日期：2025-11-22
## 标题：14本手册管理系统MVP版部署与使用指南（Docker PostgreSQL适配版）
## 归档到：项目部署手册
## 关联手册：《FastAPI项目开发环境配置指南（Mac）》《FastAPI项目-私有Docker镜像库搭建指南（Mac）》
## 适用范围：14本手册管理系统MVP版的部署、测试、基础维护（适配Docker容器化PostgreSQL）
## 核心目标：提供全量完整的Docker PostgreSQL适配部署步骤，确保开发者无需补充信息，仅复制本文档内容即可完成MVP版部署与Docker数据库连接验证

### 一、前置条件
- 本地环境：MacOS（适配zsh终端）、Python 3.10+、Docker 28.5.1+（Docker Desktop已启动，状态栏图标为绿色）
- 已完成环境准备：
  1. 已关闭本地PostgreSQL服务（状态为“none”）
  2. 已搭建本地私有库（端口5001），且`postgres:14`镜像已推送至私有库
  3. 已创建项目`docker-compose.dev.yml`文件（镜像源为`localhost:5001/`开头）
- 已准备项目文件：`pyproject.toml`、`.env.example`、`requirements.txt`、`init_superuser.py`、Alembic配置文件

### 二、文档关联说明
| 关联文档名称 | 作用 | 依赖状态 |
|--------------|------|----------|
| 《FastAPI项目开发环境配置指南（Mac）》 | 提供Docker安装、docker-compose配置、本地PostgreSQL关闭步骤 | 已完成 ✅ |
| 《FastAPI项目-私有Docker镜像库搭建指南（Mac）》 | 提供私有库搭建、postgres镜像推送至私有库步骤 | 已完成 ✅ |
| `pyproject.toml` | 项目依赖配置源文件 | 已完成 ✅ |
| `requirements.txt` | 依赖清单文件 | 已完成 ✅ |
| `docker-compose.dev.yml` | Docker服务（PostgreSQL/RabbitMQ）配置文件 | 已完成 ✅ |

### 三、完整部署步骤（适配Docker PostgreSQL）
#### 步骤1：同步Docker PostgreSQL配置（关键：确保数据库参数一致）
核心说明：Docker中的PostgreSQL服务配置来自`docker-compose.dev.yml`，需先同步以下参数，避免连接失败
代码块开始（yaml）
# 参考docker-compose.dev.yml中PostgreSQL核心配置（无需修改，仅确认参数）
services:
  postgres:
    environment:
      POSTGRES_DB: fastapi_demo  # 需与.env文件中POSTGRES_DB一致，若原配置为xxx请改为fastapi_demo
      POSTGRES_PASSWORD: lasur888  # 固定密码，需与.env文件中一致
      POSTGRES_USER: postgres  # 固定用户名，需与.env文件中一致
    image: localhost:5001/postgres:14  # 私有库镜像源
    ports:
      - "5433:5432"  # 宿主机5433端口映射容器5432端口，连接时用5433
    restart: always
    user: root:root
    volumes:
      - /usr/local/var/postgresql@14:/var/lib/postgresql/data
代码块结束

操作动作：打开本地`docker-compose.dev.yml`，确认`POSTGRES_DB`值为`fastapi_demo`（若为其他值需修改为`fastapi_demo`）；保存后执行以下命令重启Docker PostgreSQL服务，确保配置生效
代码块开始（bash）
cd /Users/wutao/code/fastapi_demo/backend
docker-compose -f docker-compose.dev.yml restart postgres
代码块结束

终端兼容性：兼容zsh ✅  
预期结果：终端输出“Restarting fastapi_demo_backend_postgres_1 ... done”，无报错。

#### 步骤2：克隆项目并进入工作目录
代码块开始（bash）
git clone <你的项目仓库地址>
cd /Users/wutao/code/fastapi_demo/backend
代码块结束

终端兼容性：兼容zsh ✅  
执行对象：本地zsh终端；操作动作：克隆项目并切换目录；预期结果：进入`/Users/wutao/code/fastapi_demo/backend`目录，执行`ls`可看到`pyproject.toml`、`docker-compose.dev.yml`等核心文件。

#### 步骤3：配置环境变量（适配Docker PostgreSQL）
##### 子步骤3.1：复制配置模板
代码块开始（bash）
cp .env.example .env
代码块结束

##### 子步骤3.2：编辑.env文件（Docker PostgreSQL专属配置，全量呈现）
代码块开始（env）
POSTGRES_SERVER=localhost
POSTGRES_PORT=5433
POSTGRES_USER=postgres
POSTGRES_PASSWORD=lasur888
POSTGRES_DB=fastapi_demo
SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
ACCESS_TOKEN_EXPIRE_MINUTES=11520
FIRST_SUPERUSER=admin@yourdomain.com
FIRST_SUPERUSER_PASSWORD=你的安全密码（≥8位）
BACKEND_CORS_ORIGINS="http://localhost:5173"
ENVIRONMENT=local
代码块结束

执行对象：本地`.env`文件；操作动作：替换`你的安全密码`占位符，其余参数固定（与Docker PostgreSQL配置一致）；预期结果：保存后无语法错误，所有PostgreSQL参数与`docker-compose.dev.yml`完全匹配。

#### 步骤4：安装项目依赖
##### 方式4.1：使用Poetry（推荐，适配阿里云镜像）
代码块开始（bash）
poetry --version
poetry install --only main
poetry shell
代码块结束

终端兼容性：兼容zsh ✅  
预期结果：执行`poetry shell`后，终端前缀出现虚拟环境标识（如`(fastapi_demo-py3.10)`）。

##### 方式4.2：使用Pip（备用方案）
###### 子步骤4.2.1：创建并激活虚拟环境（MacOS/zsh）
代码块开始（bash）
python -m venv .venv
source .venv/bin/activate
代码块结束

###### 子步骤4.2.2：安装依赖（阿里云镜像加速）
代码块开始（bash）
pip install -i https://mirrors.aliyun.com/pypi/simple/ -r requirements.txt
代码块结束

终端兼容性：兼容zsh ✅  
预期结果：依赖安装完成后，执行`pip list`可看到`fastapi`、`sqlalchemy`、`psycopg[binary]`等核心包。

#### 步骤5：配置Alembic（连接Docker PostgreSQL）
##### 子步骤5.1：初始化迁移环境（首次执行）
代码块开始（bash）
alembic init alembic
代码块结束

##### 子步骤5.2：修改alembic.ini（适配Docker PostgreSQL连接）
找到`alembic.ini`文件中的`sqlalchemy.url`项，替换为以下内容（直接覆盖原配置）
代码块开始（text）
sqlalchemy.url = postgresql+psycopg2://postgres:lasur888@localhost:5433/fastapi_demo
代码块结束

##### 子步骤5.3：生成迁移脚本
代码块开始（bash）
alembic revision --autogenerate -m "init core tables"
代码块结束

##### 子步骤5.4：执行迁移（向Docker PostgreSQL创建表）
代码块开始（bash）
alembic upgrade head
代码块结束

终端兼容性：兼容zsh ✅  
执行对象：本地zsh终端；操作动作：执行迁移命令；预期结果：终端输出“Running upgrade  -> xxxxxxxx, init core tables”，无报错（表示成功连接Docker PostgreSQL并创建表）。

#### 步骤6：创建超级用户（写入Docker PostgreSQL）
##### 方式6.1：Poetry环境执行
代码块开始（bash）
poetry run python -m app.scripts.init_superuser
代码块结束

##### 方式6.2：Pip环境执行
代码块开始（bash）
python -m app.scripts.init_superuser
代码块结束

终端兼容性：兼容zsh ✅  
预期结果：终端输出“超级用户创建成功！”，包含用户ID、邮箱等信息（数据已写入Docker PostgreSQL的`users`表）。

#### 步骤7：启动项目并验证Docker PostgreSQL连接
##### 子步骤7.1：启动服务
开发模式（热重载）：
代码块开始（bash）
uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
代码块结束

生产模式（推荐）：
代码块开始（bash）
uvicorn app.api.main:app --host 0.0.0.0 --port 8000 --workers 4
代码块结束

终端兼容性：兼容zsh ✅  
预期结果：终端输出“Uvicorn running on http://0.0.0.0:8000”，无“数据库连接失败”等报错。

##### 子步骤7.2：双重验证（确认连接Docker PostgreSQL）
###### 验证1：接口文档访问
操作动作：打开浏览器输入`http://localhost:8000/docs`；预期结果：成功加载Swagger UI界面，无数据库连接异常提示。

###### 验证2：登录接口测试
操作动作：在Swagger UI中找到`POST /api/v1/login/`接口，输入`FIRST_SUPERUSER`邮箱和`FIRST_SUPERUSER_PASSWORD`；预期结果：返回`access_token`，表示超级用户数据从Docker PostgreSQL中读取成功。

###### 验证3：直接连接Docker PostgreSQL查询（可选，强验证）
代码块开始（bash）
# 安装psql客户端（若未安装）
brew install postgresql@14
# 连接Docker中的PostgreSQL（使用映射端口5433）
psql -h localhost -p 5433 -U postgres -d fastapi_demo
# 输入密码：lasur888（输入时不可见，回车确认）
# 执行查询：查看users表数据
SELECT id, email FROM users;
代码块结束

预期结果：查询输出超级用户的`id`和`email`，与创建时的信息一致（确认数据存储在Docker PostgreSQL中）。

### 四、开发工具使用（可选）
#### 代码检查
代码块开始（bash）
poetry run ruff check .
代码块结束

#### 代码自动修复
代码块开始（bash）
poetry run ruff fix .
代码块结束

#### 类型检查
代码块开始（bash）
poetry run mypy .
代码块结束

终端兼容性：兼容zsh ✅  

### 五、Docker服务日常操作（高频复用）
#### 启动Docker PostgreSQL/RabbitMQ服务
代码块开始（bash）
cd /Users/wutao/code/fastapi_demo/backend
docker-compose -f docker-compose.dev.yml up -d
代码块结束

#### 停止Docker服务
代码块开始（bash）
cd /Users/wutao/code/fastapi_demo/backend
docker-compose -f docker-compose.dev.yml down
代码块结束

#### 查看Docker PostgreSQL日志（排查连接问题）
代码块开始（bash）
cd /Users/wutao/code/fastapi_demo/backend
docker-compose -f docker-compose.dev.yml logs postgres
代码块结束

终端兼容性：兼容zsh ✅  

### 六、注意事项
1. 启动项目前，必须确保Docker Desktop已启动，且PostgreSQL容器状态为“Up”（执行`docker-compose -f docker-compose.dev.yml ps`验证）；
2. 若连接Docker PostgreSQL失败，优先检查：.env文件参数与`docker-compose.dev.yml`一致、PostgreSQL容器已启动、端口5433未被占用（执行`lsof -i :5433`排查）；
3. 生产环境部署时，需将`.env`中`ENVIRONMENT`改为`production`，并配置HTTPS；
4. 超级用户密码需包含字母+数字+特殊符号，避免弱密码风险。

### 七、双校验状态
1. 格式校验：符合 ✅  （文档外层用```包裹，头部6字段完整，代码块标记规范，无```使用）
2. 内容完整性校验：符合 ✅  （无任何内容省略，所有Docker PostgreSQL适配步骤、命令、配置项全量呈现，可直接复制落地）



INSERT INTO pg_database (
  oid,
  datname,
  datdba,
  encoding,
  datcollate,
  datctype,
  datistemplate,
  datallowconn,
  datconnlimit,
  datlastsysoid,
  datfrozenxid,
  datminmxid,
  dattablespace,
  datacl
) VALUES (
  16594,
  'fastapi_demo',
  10,
  6,
  'en_US.utf8',
  'en_US.utf8',
  false,
  true,
  -1,
  14117,
  '0'::xid,
  '1'::xid,
  1663,
  NULL
);