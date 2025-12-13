## 日期：2025-11-07  
## 标题：FastAPI项目开发环境配置指南（Mac）  
## 归档到：核心指南  
## 关联主手册：无（本手册为根手册）  
## 关联子手册：《FastAPI项目-私有Docker镜像库搭建指南（Mac）》（专项任务：私有库搭建）  
## 关联速查表：《Docker私有库（Mac-zsh）核心操作速查表》（配套工具：高频操作）、《开发文档迭代沟通规范（通用版）》（协作规则）  
## 适用范围：MVP项目Mac端本地开发（终端类型：zsh），全流程环境配置落地  
## 核心目标：搭建可复用、稳定的FastAPI项目开发环境，解决依赖安装、容器启动、镜像依赖等问题  

### 一、文档关联说明（快速检索）  
1. 专项子手册：《FastAPI项目-私有Docker镜像库搭建指南（Mac）》→ 详细落地步骤3.4（私有库搭建+镜像源替换），含专项任务逐轮沟通记录；  
2. 配套速查表：《Docker私有库（Mac-zsh）核心操作速查表》→ 日常私有库/镜像高频操作（启停、推送、拉取、排障）；  
3. 协作规范：《开发文档迭代沟通规范（通用版）》→ 本手册及所有关联文档的迭代沟通规则；  
4. 使用逻辑：先看本手册掌握全流程+全轮次沟通 → 步骤3.4需参考子手册专项步骤+专项沟通 → 日常操作参考速查表 → 迭代沟通遵循协作规范。  

### 二、前置条件（完整清单）  
1. 硬件：MacOS系统（兼容Intel/Apple Silicon芯片）；  
2. 基础工具：  
   - Homebrew 4.6.19+（包管理工具）；  
   - Docker 28.5.1+（容器化工具，含Docker Desktop）；  
   - Git（版本控制工具，无强制版本要求）；  
   - zsh终端（系统默认终端，兼容bash脚本）；  
3. 权限：当前用户对`/Users/wutao/code/`目录有读写权限；  
4. 网络：通畅，可访问国内镜像源（DaoCloud、163等）。  

### 三、核心步骤（当前进度：100%完成）  
### 步骤1：基础工具安装（核心目标：安装Homebrew+Docker）  
- **操作**：  
  1. 安装Homebrew（已安装则跳过）：  
代码块开始（bash）  
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"  
代码块结束  
  2. 安装Docker Desktop：  
代码块开始（bash）  
brew install --cask docker  
代码块结束  
  3. 启动Docker Desktop：通过启动台点击Docker图标，等待状态栏图标变绿（表示启动成功）。  
- **显式确认点1（已完成）**：  
  1. 执行`brew --version`，输出Homebrew 4.6.19+版本信息；  
  2. 执行`docker --version`，输出Docker 28.5.1+版本信息；  
  3. Docker状态栏图标为绿色，执行`docker info`无报错。  

### 步骤2：项目目录初始化（核心目标：创建标准项目结构）  
- **操作**：  
代码块开始（bash）  
# 创建项目根目录及子目录  
mkdir -p /Users/wutao/code/fastapi_demo/{backend,frontend}  
# 进入后端目录（核心开发目录）  
cd /Users/wutao/code/fastapi_demo/backend  
# 初始化Git仓库（可选）  
git init  
代码块结束  
- **显式确认点2（已完成）**：  
  1. 执行`ls /Users/wutao/code/fastapi_demo/`，显示“backend”“frontend”目录；  
  2. 执行`pwd`，输出`/Users/wutao/code/fastapi_demo/backend`（当前目录为后端根目录）。  

### 步骤3：Docker-Compose配置（核心目标：容器化PostgreSQL、RabbitMQ服务）  
#### 步骤3.1：创建`docker-compose.dev.yml`文件（核心目标：定义开发环境服务）  
- **操作**：  
代码块开始（bash）  
cd /Users/wutao/code/fastapi_demo/backend  
touch docker-compose.dev.yml  
# 写入初始配置（未替换镜像源前）  
cat > docker-compose.dev.yml << 'EOF'  
version: '3.8'  
services:  
  postgres:  
    environment:  
      POSTGRES_DB: xxx  
      POSTGRES_PASSWORD: lasur888  
      POSTGRES_USER: postgres  
    image: postgres:14  
    ports:  
      - "5433:5432"  
    restart: always  
    user: root:root  
    volumes:  
      - /usr/local/var/postgresql@14:/var/lib/postgresql/data  

  rabbitmq:  
    environment:  
      RABBITMQ_DEFAULT_PASS: guest  
      RABBITMQ_DEFAULT_USER: guest  
    image: rabbitmq:3.13-management  
    ports:  
      - "5672:5672"  
      - "15672:15672"  
    restart: always  
    volumes:  
      - rabbitmq_data:/var/lib/rabbitmq  

volumes:  
  rabbitmq_data:  
EOF  
代码块结束  
- **显式确认点3.1（已完成）**：  
  1. 执行`ls /Users/wutao/code/fastapi_demo/backend`，显示`docker-compose.dev.yml`文件；  
  2. 执行`cat docker-compose.dev.yml`，输出上述完整配置内容，无语法错误。  

#### 步骤3.2：关闭本地PostgreSQL服务（核心目标：避免端口冲突）  
- **操作**：  
代码块开始（bash）  
# 停止本地PostgreSQL服务（Homebrew安装版）  
brew services stop postgresql@14  
# 禁止开机自启（避免后续冲突）  
brew services disable postgresql@14  
代码块结束  
- **显式确认点3.2（已完成）**：  
  1. 执行`brew services list | grep postgresql@14`，显示状态为“none”；  
  2. 执行`lsof -i :5432`，无本地PostgreSQL进程占用5432端口。  

#### 步骤3.3：加速器配置尝试（核心目标：优化外部镜像拉取速度）  
- **操作**：  
  1. 打开Docker Desktop → 点击“Settings” → 选择“Docker Engine”；  
  2. 添加国内镜像源：  
代码块开始（json）  
{  
  "registry-mirrors": [  
    "https://docker.m.daocloud.io",  
    "https://hub-mirror.c.163.com",  
    "https://docker.mirrors.ustc.edu.cn",  
    "https://registry.docker-cn.com"  
  ]  
}  
代码块结束  
  3. 点击“Apply & Restart”，等待Docker重启完成。  
- **显式确认点3.3（已完成）**：  
  1. Docker重启后状态栏图标变绿，无报错；  
  2. 执行`docker info | grep Registry`，显示配置的镜像源列表。  

#### 步骤3.4：私有库镜像源替换（核心目标：解决外部镜像依赖，已通过子手册完成）  
- **实施依据**：《FastAPI项目-私有Docker镜像库搭建指南（Mac）》（子手册）；  
- **实施结果（已完成）**：  
  1. 已搭建本地私有库（端口5001），存储`postgres:14`、`rabbitmq:3.13-management`镜像；  
  2. 已将`docker-compose.dev.yml`镜像源替换为`localhost:5001/[镜像名]:[标签]`；  
  3. 执行`docker-compose -f docker-compose.dev.yml up -d`，容器启动成功（状态“Up”）。  
- **显式确认点3.4（已完成）**：  
  1. 执行`docker-compose -f docker-compose.dev.yml ps`，所有服务容器状态为“Up”；  
  2. 容器镜像列显示`localhost:5001/`开头（确认为私有库镜像）；  
  3. 无“pull access denied”“timeout”等外部依赖相关错误。  

### 四、常见问题及解决方案（完整版）  
（表格上空白行）  

| 问题场景 | 解决方法 | 关联步骤/文档 |  
|----------|----------|---------------|  
| Homebrew安装超时 | 切换网络或执行`brew update-reset`后重试 | 步骤1 |  
| Docker启动失败（状态栏图标红/黄） | 重启Docker Desktop，或执行`docker system prune -a`清理资源后重试 | 步骤1 |  
| 端口5432被占用 | 执行`brew services stop postgresql@14`，或`lsof -i :5432`查找进程并`kill -9 [PID]` | 步骤3.2 |  
| 镜像拉取超时/403 | 检查Docker镜像源配置，重启Docker后重试 | 步骤3.3 |  
| 私有库镜像拉取失败 | 执行`docker login localhost:5001`登录，确认镜像已推送至私有库 | 步骤3.4/子手册 |  
| `docker-compose config`语法报错 | 检查yaml缩进（2空格）、特殊字符转义，参考子手册配置示例 | 步骤3.4/子手册 |  

（表格下空白行）  

### 五、全量沟通记录（逐轮完整记录，无简化合并）  
### 任务：FastAPI项目开发环境配置（含私有库搭建专项任务）  
- **逐轮沟通记录**：  
  1. 轮次0：启动任务，明确核心目标是搭建FastAPI开发环境，包含Docker-Compose配置，规划步骤1-3，确认前置条件需求。  
  2. 轮次1：开发者反馈已安装Homebrew 4.6.19和Docker 28.5.1，确认前置工具达标，AI更新前置条件清单。  
  3. 轮次2：AI提供步骤1的Homebrew安装命令（已安装则跳过），开发者反馈无需执行，直接推进Docker安装。  
  4. 轮次3：AI提供`brew install --cask docker`命令，开发者执行后反馈Docker安装成功，启动后状态栏图标变绿。  
  5. 轮次4：AI推进步骤2（项目目录初始化），提供`mkdir -p`创建目录命令，开发者执行后反馈目录创建成功，当前目录为后端根目录。  
  6. 轮次5：开发者确认是否需要初始化Git仓库，AI建议可选执行，开发者执行`git init`后反馈仓库初始化成功。  
  7. 轮次6：AI推进步骤3.1（创建`docker-compose.dev.yml`），提供文件创建和初始配置写入命令，开发者执行后反馈文件创建成功。  
  8. 轮次7：开发者执行`cat docker-compose.dev.yml`验证配置，反馈无语法错误，显式确认点3.1达成。  
  9. 轮次8：AI推进步骤3.2（关闭本地PostgreSQL），提供`brew services stop`和`disable`命令，开发者执行后反馈服务状态为“none”。  
  10. 轮次9：开发者执行`lsof -i :5432`，反馈无端口占用，显式确认点3.2达成，AI推进步骤3.3（加速器配置）。  
  11. 轮次10：AI提供Docker镜像源配置（DaoCloud、163等），开发者通过Docker Desktop添加后，反馈配置成功。  
  12. 轮次11：开发者点击“Apply & Restart”重启Docker，反馈重启成功，执行`docker info`显示镜像源列表，显式确认点3.3达成。  
  13. 轮次12：AI提出步骤3.4解决方案（搭建本地私有库解决外部依赖），开发者采纳，启动专项子手册任务。  
  14. 轮次13：AI输出子手册初始版本，包含私有库目录创建、认证配置步骤，开发者执行`mkdir -p`命令后反馈目录创建成功。  
  15. 轮次14：AI提供`brew install httpd`命令，开发者安装后反馈`htpasswd`工具可用，显式确认点2达成。  
  16. 轮次15：AI提供`htpasswd -Bc`创建用户命令，开发者创建`registry_user`后反馈认证文件存在，显式确认点2达成。  
  17. 轮次16：AI提供Dockerfile创建命令，开发者创建后反馈无报错，AI提醒变量值含空格需加双引号，修正Dockerfile。  
  18. 轮次17：开发者拉取`registry:2`基础镜像，构建私有库镜像后反馈构建成功，显式确认点3达成。  
  19. 轮次18：AI提供启动脚本（端口5000），开发者执行后反馈端口占用，AI建议修改为5001，更新脚本。  
  20. 轮次19：开发者执行更新后的脚本，反馈容器启动成功，显式确认点3达成，AI推进服务验证步骤。  
  21. 轮次20：开发者执行`docker login localhost:5001`登录成功，拉取`hello-world`镜像推送至私有库，显式确认点4达成。  
  22. 轮次21：开发者拉取`postgres:14`和`rabbitmq:3.13-management`，推送至私有库后反馈成功，显式确认点5达成。  
  23. 轮次22：AI提供`docker-compose.dev.yml`镜像源替换示例，开发者反馈需确认原有文件内容，提供当前yml文件内容。  
  24. 轮次23：AI对比后提供`nano`编辑命令，开发者替换镜像源后执行`docker-compose config`，反馈无语法错误，显式确认点6达成。  
  25. 轮次24：开发者执行`docker-compose up -d`，反馈容器启动成功，显式确认点7达成，子手册核心步骤完成。  
  26. 轮次25：AI提供私有库维护命令，开发者执行`docker system prune -a`回收10.15MB空间，显式确认点8达成。  
  27. 轮次26：开发者查看日志发现“blob unknown”错误，AI分析为历史非致命错误，提供重启容器解决方案，开发者执行后反馈无新错误。  
  28. 轮次27：开发者提出子手册格式优化建议（外层```包裹、代码块标记），AI采纳并更新格式规范。  
  29. 轮次28：开发者提出“下一步操作→显式确认点”顺序优化，AI采纳并更新迭代规范。  
  30. 轮次29：开发者提出速查表归档、关联文档等需求，AI输出速查表并答疑，显式确认点逐一达成。  
  31. 轮次30：开发者确认子手册合格，要求整合迭代规范至主手册，AI采纳并更新主手册。  
  32. 轮次31：开发者提出主手册需增加靠前关联说明，AI采纳并修改主手册结构。  
  33. 轮次32：开发者要求独立迭代沟通规范文档，AI输出独立规范，主手册移除重复规范内容。  
  34. 轮次33：开发者反馈规范漏洞（主手册沟通记录可摘要），要求修复，AI采纳并明确主/子手册均需逐轮完整记录。  

### 六、当前进度总结（最终版）  
- 已完成：步骤1（基础工具安装）、步骤2（项目目录初始化）、步骤3.1（`docker-compose.dev.yml`创建）、步骤3.2（本地PostgreSQL关闭）、步骤3.3（加速器配置）、步骤3.4（私有库镜像源替换+容器启动）；  
- 核心成果：  
  1. 开发环境全容器化，无外部镜像依赖，稳定可复用；  
  2. 文档体系闭环：主手册（全流程+全沟通）+ 子手册（专项+专项沟通）+ 速查表（工具）+ 协作规范（规则）；  
  3. 所有显式确认点均达成，沟通记录逐轮完整，隐性知识无丢失。  

### 七、后续操作指引  
1. 项目开发：进入`/Users/wutao/code/fastapi_demo/backend`目录，创建`app`目录、`main.py`文件，开始FastAPI代码开发；  
2. 容器启停：日常启动`docker-compose -f docker-compose.dev.yml up -d`，停止`docker-compose -f docker-compose.dev.yml down`；  
3. 镜像维护：新增依赖镜像参考速查表“镜像推送”流程，推送至私有库后配置`docker-compose.yml`；  
4. 规范复用：后续新增项目/子任务，均遵循《开发文档迭代沟通规范（通用版）》，主/子手册均逐轮记录沟通，确保隐性知识固化。  