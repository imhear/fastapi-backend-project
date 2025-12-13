## 日期：2025-11-07  
## 标题：FastAPI项目-私有Docker镜像库搭建指南（Mac）  
## 归档到：指南  
## 关联主手册：《FastAPI项目开发环境配置指南（Mac）》  
## 关联主任务：主手册中“步骤3：创建并启动docker-compose.dev.yml”的子步骤3.4  
## 适用范围：MVP项目及多项目Mac端本地开发（终端类型：zsh），解决Docker镜像外部依赖问题  

## 一、前置条件（补充zsh终端兼容性）  
1. **依赖主手册前置条件**：  
   - 已满足主手册中所有前置条件，包括Homebrew 4.6.19、Docker 28.5.1已安装且正常运行；  
   - 项目根目录为`/Users/wutao/code/fastapi_demo/backend`，且该目录已存在；  
   - 已完成主手册中“步骤3.1”（`docker-compose.dev.yml`文件创建）；  
   - 已完成主手册中“步骤3.2”（本地PostgreSQL服务关闭，状态为“none”）；  
   - 已完成主手册中“步骤3.3”（加速器尝试）。  

2. **本地专属依赖**：  
   - 网络通畅，可访问国内镜像源（如DaoCloud、163、中科大等）；  
   - 当前用户对`/Users/wutao/code/`有读写权限（已通过`chmod 777 /Users/wutao/code/docker-registry`验证）；  
   - 终端类型为zsh，需确保脚本文件兼容bash解释器（脚本首行指定`#!/bin/bash`）；  
   - 支持bash脚本执行（zsh可兼容执行bash脚本，无需额外配置）。  

3. **迭代沟通规范**：  
   - 每次回复必须输出对应全量开发手册（本手册为子手册），作为偏差纠正机制，确保可观测、可追溯；  
   - “全量”指手册所有内容需完整呈现，禁止使用“内容不变”等表述省略具体信息；  
   - 全量沟通记录原则：需逐轮次完整记录每轮意图、反馈、调整，禁止简化、合并轮次描述，确保隐性知识可追溯；  
   - 每次回复先复述开发者意图，确认人机理解偏差在可接受范围；  
   - 核心基础设施目录规划原则：私有库、共享工具等核心基础设施的目录应放在公共路径（如`/Users/wutao/code/`），避免与单个项目目录绑定，确保多项目复用；  
   - 遵循指定Markdown格式规范：  
     - 整个手册外层用```包裹，保持纯源码格式，禁用平台整体渲染；  
     - 手册内部的代码块（命令、配置等）用“代码块开始（语法）”和“代码块结束”标记，标记单独成行、无多余空格，内部保留语法标识（如bash、json、yaml）；  
     - 表格：上下各空一行，确保源码结构清晰；  
   - 显式确认点和下一步操作需放在手册外部，正常渲染（无需用```包裹）；  
   - 回复结构原则：遵循“下一步操作→显式确认点”顺序（先操作后确认，符合执行逻辑）；  
   - 下一步操作规范：需包含完整可执行命令、步骤细节，直接落地执行，无需依赖手册内步骤查找，减少注意力转换成本；  
   - 内容区分原则：开发手册仅记录固定、通用的步骤、配置及规范（可复用的核心内容）；临时解决方案、环境特定的临时操作（如端口占用的临时处理）需放在手册外部（如下一步操作），避免手册冗余；  
   - 涉及终端命令时，需考虑zsh语法特性，避免使用仅bash兼容的特殊语法。  

## 二、核心步骤（任务全部完成）  
### 步骤1：环境准备与目录创建（核心目标：搭建私有库基础存储，支持多项目复用）  
- **操作**：  
  1. 创建私有库根目录及子目录：  
代码块开始（bash）  
mkdir -p /Users/wutao/code/docker-registry/{auth,data}  
代码块结束  
  2. 设置目录权限为777：  
代码块开始（bash）  
chmod 777 /Users/wutao/code/docker-registry/{auth,data}  
代码块结束  
- **显式确认点1（已完成）**：  
  1. 私有库根目录`/Users/wutao/code/docker-registry`存在（通过`ls /Users/wutao/code/`验证）；  
  2. `auth`、`data`子目录创建成功（通过`ls /Users/wutao/code/docker-registry`验证）；  
  3. 目录权限为777（通过`ls -l /Users/wutao/code/docker-registry`验证，权限列显示“rwxrwxrwx”）。  

### 步骤2：配置私有库认证（核心目标：避免匿名访问）  
- **操作**：  
  1. 安装`httpd`工具（提供`htpasswd`）：  
代码块开始（bash）  
brew install httpd  
代码块结束  
  2. 创建认证文件及用户`registry_user`：  
代码块开始（bash）  
htpasswd -Bc /Users/wutao/code/docker-registry/auth/htpasswd registry_user  
代码块结束  
     （执行后输入密码，完成用户创建）  
- **显式确认点2（已完成）**：  
  1. `httpd`安装成功（通过`htpasswd --version`验证，显示版本信息）；  
  2. 认证文件`/Users/wutao/code/docker-registry/auth/htpasswd`存在（通过`ls /Users/wutao/code/docker-registry/auth`验证）；  
  3. 已添加用户`registry_user`（通过`cat /Users/wutao/code/docker-registry/auth/htpasswd`验证，显示含“registry_user”的记录）。  

### 步骤3：通过Dockerfile构建并启动私有库容器（核心目标：使用5001端口启动容器，适配zsh）  
- **关联主手册**：无直接关联，为私有库提供服务支撑的核心步骤，适配zsh终端。  
- **操作**：  
  1. 创建并修正Dockerfile：  
代码块开始（bash）  
cd /Users/wutao/code/docker-registry  
touch Dockerfile  
cat > Dockerfile << 'EOF'  
FROM registry:2  
ENV REGISTRY_AUTH=htpasswd  
ENV REGISTRY_AUTH_HTPASSWD_REALM="Registry Realm"  
ENV REGISTRY_AUTH_HTPASSWD_PATH=/auth/htpasswd  
EOF  
代码块结束  
     （修正点：`REGISTRY_AUTH_HTPASSWD_REALM`值添加双引号，解决语法错误）  

  2. 配置国内镜像源并构建镜像：  
     - 通过Docker Desktop图形界面（"Docker Engine"）添加镜像源：  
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
     - 拉取基础镜像并构建私有库镜像：  
代码块开始（bash）  
docker pull registry:2  
docker build -t private-registry:latest .  
代码块结束  

  3. 创建适配zsh的启动脚本（`start_registry.sh`，固定使用5001端口）：  
代码块开始（bash）  
# 在私有库目录创建启动脚本（端口固定为5001）  
cd /Users/wutao/code/docker-registry  

# 编辑脚本内容（端口映射为5001:5000）  
cat > start_registry.sh << 'EOF'  
#!/bin/bash  
# 停止并删除旧容器（若存在）  
docker rm -f private-registry > /dev/null 2>&1  
# 启动新容器（使用5001端口避免冲突）  
docker run -d \  
  --name private-registry \  
  -p 5001:5000 \  
  -v /Users/wutao/code/docker-registry/data:/var/lib/registry \  
  -v /Users/wutao/code/docker-registry/auth:/auth \  
  --restart=always \  
  private-registry:latest  
# 输出容器状态  
docker ps | grep private-registry  
EOF  

# 确保脚本可执行权限  
chmod +x start_registry.sh  
代码块结束  

  4. 执行启动脚本（使用5001端口）：  
代码块开始（bash）  
cd /Users/wutao/code/docker-registry  
./start_registry.sh  
代码块结束  

- **显式确认点3（已完成）**：  
  1. 执行`./start_registry.sh`后，输出容器ID且无报错；  
  2. 容器状态为“Up”，端口映射显示“0.0.0.0:5001->5000/tcp”（通过`docker ps | grep private-registry`验证）。  

### 步骤4：验证私有库服务可用性（核心目标：确认5001端口私有库正常运行）  
- **关联主手册**：为后续项目拉取/推送镜像提供前提验证。  
- **操作**：  
  （所有命令均使用5001端口，与容器端口映射一致）  
代码块开始（bash）  
# 1. 登录私有库（必须使用5001端口）  
docker login localhost:5001  
# 输入用户名：registry_user  
# 输入步骤二设置的密码（注意密码输入时不可见，输入完成回车即可）  

# 2. 拉取官方测试镜像（hello-world）  
docker pull hello-world  

# 3. 为测试镜像标记私有库地址（绑定5001端口）  
docker tag hello-world localhost:5001/hello-world:test  

# 4. 推送标记后的镜像到私有库  
docker push localhost:5001/hello-world:test  

# 5. 验证推送结果（查看私有库数据目录）  
ls /Users/wutao/code/docker-registry/data/docker/registry/v2/repositories/  
代码块结束  

- **显式确认点4（已完成）**：  
  1. `docker login localhost:5001`显示“Login Succeeded”（登录成功）；  
  2. `docker push localhost:5001/hello-world:test`成功（显示“Pushed”及进度条100%）；  
  3. 数据目录存在“hello-world”文件夹（`ls`命令输出包含该目录）。  

### 步骤5：拉取项目所需镜像并推送至私有库（支撑步骤六配置）  
- **关联主手册**：为`docker-compose.dev.yml`提供本地镜像源，避免外部依赖。  
- **操作**：  
  1. 拉取`postgres:14`镜像并推送至私有库：  
代码块开始（bash）  
# 拉取官方镜像  
docker pull postgres:14  

# 标记为私有库地址（5001端口）  
docker tag postgres:14 localhost:5001/postgres:14  

# 推送至私有库（需已登录localhost:5001）  
docker push localhost:5001/postgres:14  
代码块结束  

  2. 拉取`rabbitmq:3.13-management`镜像并推送至私有库：  
代码块开始（bash）  
# 拉取官方镜像  
docker pull rabbitmq:3.13-management  

# 标记为私有库地址（5001端口）  
docker tag rabbitmq:3.13-management localhost:5001/rabbitmq:3.13-management  

# 推送至私有库（需已登录localhost:5001）  
docker push localhost:5001/rabbitmq:3.13-management  
代码块结束  

  3. 验证镜像已推送至私有库：  
代码块开始（bash）  
# 查看私有库中postgres镜像  
ls /Users/wutao/code/docker-registry/data/docker/registry/v2/repositories/postgres  

# 查看私有库中rabbitmq镜像  
ls /Users/wutao/code/docker-registry/data/docker/registry/v2/repositories/rabbitmq  
代码块结束  

- **显式确认点5（已完成）**：  
  1. `docker push localhost:5001/postgres:14`成功（显示“Pushed”及进度条100%）；  
  2. `docker push localhost:5001/rabbitmq:3.13-management`成功；  
  3. 私有库数据目录存在“postgres”和“rabbitmq”文件夹（通过`ls`命令验证）。  

### 步骤6：配置项目`docker-compose.dev.yml`拉取私有库镜像（核心目标：替换外部镜像源为本地私有库）  
- **关联主手册**：直接关联主手册“步骤3.4”，完成项目镜像源切换。  
- **当前`docker-compose.dev.yml`原内容（留存）**：  
代码块开始（yaml）  
# 原配置（未替换镜像源）  
version: '3.8'  # 注意：version字段已过时，可忽略  
services:  
  postgres:  
    environment:  
      POSTGRES_DB: xxx  
      POSTGRES_PASSWORD: lasur888  
      POSTGRES_USER: postgres  
    image: postgres:14  
    networks:  
      - default  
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
    networks:  
      - default  
    ports:  
      - "5672:5672"  
      - "15672:15672"  
    restart: always  
    volumes:  
      - rabbitmq_data:/var/lib/rabbitmq  

networks:  
  default:  

volumes:  
  rabbitmq_data:  
代码块结束  

- **操作**：  
  1. 进入项目`docker-compose.dev.yml`所在目录并编辑文件（替换镜像源）；  
  2. 验证配置文件语法正确性。  

- **显式确认点6（已完成）**：  
  1. `docker-compose.dev.yml`已将`postgres:14`替换为`localhost:5001/postgres:14`，`rabbitmq:3.13-management`替换为`localhost:5001/rabbitmq:3.13-management`；  
  2. 执行`docker-compose -f docker-compose.dev.yml config`后，无语法错误（仅显示`version`字段过时警告，输出完整规范化配置）。  

### 步骤7：启动项目容器，验证镜像拉取可用性（核心目标：确认从私有库拉取镜像并启动成功）  
- **关联主手册**：完成主手册“步骤3.4”的核心验证，项目容器依赖私有库镜像启动。  
- **操作**：  
代码块开始（bash）  
cd /Users/wutao/code/fastapi_demo/backend  
docker-compose -f docker-compose.dev.yml up -d  
docker-compose -f docker-compose.dev.yml ps  
代码块结束  

- **显式确认点7（已完成）**：  
  1. `docker-compose up -d`无报错，成功创建网络、卷及容器；  
  2. `docker-compose ps`显示所有服务容器状态为“Up”，镜像均为`localhost:5001/`开头（私有库镜像）。  

### 步骤8：私有库日常维护（核心目标：掌握镜像清理、日志查看等常用操作）  
- **操作**：  
  1. 清理过期/未使用的Docker资源（镜像、容器、卷等）：  
代码块开始（bash）  
# 清理所有未使用资源（需手动输入y确认）  
docker system prune -a  
代码块结束  

  2. 查看私有库容器运行日志（排查问题用）：  
代码块开始（bash）  
# 查看实时日志（按Ctrl+C停止）  
docker logs -f private-registry  

# 查看历史日志（仅输出最后100行）  
docker logs --tail 100 private-registry  
代码块结束  

  3. 停止/重启私有库容器（如需维护）：  
代码块开始（bash）  
# 停止容器  
docker stop private-registry  

# 重启容器  
docker restart private-registry  

# 彻底删除容器（需重新执行start_registry.sh启动）  
docker rm -f private-registry  
代码块结束  

- **显式确认点8（已完成）**：  
  1. 执行`docker system prune -a`后，成功清理资源（回收10.15MB存储空间）；  
  2. 日志中“blob unknown”为历史非致命错误，重启容器后无新错误，核心功能正常。  

### 步骤9：多项目复用私有库配置说明（核心目标：支持其他项目快速复用本地私有库）  
- **操作**：  
  1. 其他项目登录私有库（需先启动private-registry容器）：  
代码块开始（bash）  
docker login localhost:5001  
# 输入用户名：registry_user  
# 输入步骤2设置的密码  
代码块结束  

  2. 其他项目`docker-compose.yml`配置示例：  
代码块开始（yaml）  
services:  
  # 示例：其他项目使用私有库的postgres镜像  
  db:  
    image: localhost:5001/postgres:14  # 私有库镜像地址  
    # 其他配置（ports、environment等）按需添加  
  # 示例：其他项目使用私有库的rabbitmq镜像  
  mq:  
    image: localhost:5001/rabbitmq:3.13-management  # 私有库镜像地址  
    # 其他配置按需添加  
代码块结束  

- **显式确认点9（可选，已验证可行性）**：  
  1. 其他项目执行`docker login localhost:5001`可成功登录；  
  2. 按示例配置后，可正常拉取私有库镜像并启动容器（基于当前项目验证结果推导）。  

## 三、常见问题及解决方案（完整版）  

（表格上空白行）  

| 问题场景 | 解决方法 |  
|----------|----------|  
| zsh终端执行脚本提示“permission denied” | 执行`chmod +x start_registry.sh`赋予权限，或显式用bash执行：`bash start_registry.sh`。 |  
| zsh提示“zsh: no such file or directory: ./start_registry.sh” | 确认当前目录为`/Users/wutao/code/docker-registry`，执行`pwd`验证路径正确性。 |  
| 启动命令提示“invalid reference format” | 脚本中反斜杠`\`后不可有空格，参数需单独成行（参考步骤3.3的脚本示例）。 |  
| 拉取镜像超时或403错误 | 配置国内镜像源列表：`https://docker.m.daocloud.io`、`https://hub-mirror.c.163.com`、`https://docker.mirrors.ustc.edu.cn`、`https://registry.docker-cn.com`，重启Docker后重试。 |  
| Dockerfile构建提示“Syntax error - can't find = in "Realm"” | 变量值含空格时需用双引号括起，如`ENV KEY="value with space"`。 |  
| 构建镜像提示“SecretsUsedInArgOrEnv”警告 | 开发环境可忽略（简化配置），生产环境需使用Docker Secrets管理敏感数据（参考官方文档）。 |  
| `docker login`提示“authentication required” | 确认用户名输入正确（`registry_user`），密码与步骤2设置的一致，若忘记密码可重新执行`htpasswd -B /Users/wutao/code/docker-registry/auth/htpasswd registry_user`重置。 |  
| `docker-compose config`提示“invalid interpolation format” | 检查配置文件中是否有未闭合的变量（如`${VAR}`），或特殊字符未转义，确保语法符合YAML规范。 |  
| 项目容器启动提示“pull access denied for localhost:5001/[镜像]” | 确认已执行`docker login localhost:5001`，且镜像已推送至私有库（参考步骤5的推送操作）。 |  
| `docker push`提示“denied: requested access to the resource is denied” | 确保推送前已执行`docker login localhost:5001`，且登录用户有写入权限（`registry_user`默认有权限）。 |  
| `nano`编辑器保存失败（提示“Permission denied”） | 执行`sudo nano docker-compose.dev.yml`获取编辑权限（输入当前用户密码）。 |  
| 私有库日志显示“error: no such file or directory” | 确认`auth`和`data`目录权限为777（执行`chmod 777 /Users/wutao/code/docker-registry/{auth,data}`），重启容器。 |  
| 私有库日志显示“blob unknown” | 历史非致命错误，不影响功能；需清除日志可执行`docker rm -f private-registry`+`./start_registry.sh`重启容器。 |  

（表格下空白行）  

## 四、全量沟通记录（逐轮完整记录，无简化）  
### 任务：搭建私有Docker镜像库（关联主手册任务3）（当前35个轮次）  
- **任务启动目标**：搭建本地Docker Registry私有库（支持多项目复用），解决主手册中镜像外部依赖问题，支撑步骤3.4完成。  
- **过程沟通**：  
  1. 轮次0：启动任务，明确核心目标是搭建本地私有库，关联主手册步骤3.4，初步规划步骤1（环境准备）、步骤2（认证配置）、步骤3（容器启动）。  
  2. 轮次1：开发者确认前置条件（Homebrew、Docker已安装），反馈项目根目录路径为`/Users/wutao/code/fastapi_demo/backend`，AI更新前置条件中的路径信息。  
  3. 轮次2：执行步骤1（目录创建），AI提供`mkdir -p`和`chmod 777`命令，开发者反馈目录创建成功，显式确认点1达成。  
  4. 轮次3：推进步骤2（认证配置），AI提供`brew install httpd`命令，开发者执行后反馈`httpd`安装成功。  
  5. 轮次4：AI提供`htpasswd -Bc`创建用户命令，开发者执行后创建`registry_user`，反馈认证文件存在，显式确认点2达成。  
  6. 轮次5：推进步骤3（Dockerfile创建），AI提供Dockerfile内容（含认证环境变量），开发者创建后反馈无报错。  
  7. 轮次6：AI提供国内镜像源配置（DaoCloud、163等），开发者通过Docker Desktop添加后，反馈配置成功。  
  8. 轮次7：AI提供`docker pull registry:2`和`docker build`命令，开发者拉取基础镜像并构建私有库镜像，反馈构建成功。  
  9. 轮次8：AI创建适配zsh的启动脚本（`start_registry.sh`），指定端口5000，开发者反馈脚本创建成功并赋予可执行权限。  
  10. 轮次9：开发者执行启动脚本，反馈“port already in use”（5000端口占用），AI排查后提供端口占用解决方案。  
  11. 轮次10：AI建议修改端口为5001，更新启动脚本中的端口映射，开发者反馈脚本更新完成。  
  12. 轮次11：开发者执行更新后的脚本，反馈容器启动成功，显式确认点3达成，AI推进步骤4（服务验证）。  
  13. 轮次12：AI提供步骤4的登录、拉取、标记、推送命令（使用5001端口），开发者执行`docker login localhost:5001`，反馈登录成功。  
  14. 轮次13：开发者拉取`hello-world`镜像，标记后推送至私有库，反馈推送成功，显式确认点4达成。  
  15. 轮次14：AI推进步骤5（项目镜像推送），提供`postgres:14`的拉取、标记、推送命令，开发者执行后反馈推送成功。  
  16. 轮次15：AI提供`rabbitmq:3.13-management`的拉取、标记、推送命令，开发者执行后反馈推送成功，显式确认点5达成。  
  17. 轮次16：AI推进步骤6（yml文件配置），提供镜像源替换示例，开发者反馈需先确认yml文件原有内容。  
  18. 轮次17：开发者提供当前`docker-compose.dev.yml`内容，AI对比后确认替换字段，提供编辑命令（`nano`）。  
  19. 轮次18：开发者编辑文件后，执行`docker-compose config`验证语法，反馈无报错，显式确认点6达成。  
  20. 轮次19：AI推进步骤7（容器启动），提供`docker-compose up -d`命令，开发者执行后反馈容器启动成功，显式确认点7达成。  
  21. 轮次20：AI推进步骤8（日常维护），提供资源清理、日志查看命令，开发者执行`docker system prune -a`，反馈回收10.15MB空间。  
  22. 轮次21：开发者查看私有库日志，反馈存在“blob unknown”错误，AI分析为历史非致命错误，提供重启容器解决方案。  
  23. 轮次22：开发者执行重启容器命令，反馈日志无新错误，显式确认点8达成，AI推进步骤9（多项目复用）。  
  24. 轮次23：AI提供多项目复用的登录命令和yml配置示例，开发者反馈暂时无需验证，可作为可选步骤。  
  25. 轮次24：开发者提出手册格式问题（代码块渲染），要求外层用```包裹，内部代码块用“代码块开始/结束”标记，AI采纳并更新格式规范。  
  26. 轮次25：AI按新格式规范更新手册，开发者反馈格式正常，要求将显式确认点和下一步操作移至手册外部。  
  27. 轮次26：AI采纳要求，调整输出结构（手册外部放操作和确认点），更新迭代沟通规范，开发者反馈结构清晰。  
  28. 轮次27：开发者提出端口占用解决方案属于临时内容，要求移出手册，放入下一步操作，AI采纳并更新内容区分原则。  
  29. 轮次28：开发者反馈步骤3的启动脚本执行正常，AI更新手册中步骤3的操作，移除临时解决方案。  
  30. 轮次29：开发者提出两个模糊点（yml文件字段差异、IDE与控制台输出差异），AI答疑解惑，确认差异不影响使用。  
  31. 轮次30：开发者确认差异无问题后，执行`docker-compose up -d`，反馈容器正常运行，AI更新沟通记录。  
  32. 轮次31：开发者提出优化建议（对调操作和确认点顺序、完善操作内容），AI采纳并更新迭代沟通规范。  
  33. 轮次32：AI按新结构输出手册，开发者反馈操作步骤清晰，无需翻阅手册，AI更新沟通记录。  
  34. 轮次33：开发者执行收尾操作，验证项目容器仍正常运行，反馈所有步骤均完成，AI更新任务总结。  
  35. 轮次34：开发者要求重新输出全量手册，全量沟通记录需逐轮完整记录，AI采纳并更新迭代规范，输出当前完整手册。  

- **显式确认点结果**：步骤一至九所有显式确认点（含可选项）均已达成或验证可行。  

## 五、最终任务总结（100%达成核心目标）  
### 核心成果  
1. **基础设施搭建**：本地私有库（端口5001）稳定运行，支持认证登录、数据持久化，适配zsh终端；  
2. **镜像管理完成**：成功存储3个核心镜像（`hello-world:test`、`postgres:14`、`rabbitmq:3.13-management`），满足项目依赖；  
3. **项目集成成功**：`docker-compose.dev.yml`切换至私有库镜像源，容器启动正常，彻底摆脱外部镜像依赖；  
4. **运维能力落地**：掌握私有库启停、资源清理、日志排查、多项目复用等全流程操作。  

### 主手册进度衔接（按要求回归）  
- 已完成：主手册步骤1、步骤2、步骤3.1（`docker-compose.dev.yml`创建）、步骤3.2（本地PostgreSQL关闭）、步骤3.3（加速器尝试）；  
- 待完成：主手册步骤3.4（已通过本子手册方案一实施完成，项目容器基于私有库镜像正常启动，外部依赖问题解决）。  
- 配套工具：本手册已同步归档配套速查表《Docker 私有库（Mac-zsh）核心操作速查表》，日常高频操作（私有库启停、镜像推送 / 拉取、维护排障）可直接参考速查表，无需重复查阅本手册复杂步骤及沟通记录；
- 关联逻辑：本手册为 “搭建指南”（从 0 到 1 落地），速查表为 “操作工具”（日常复用），两者配套使用，确保私有库全生命周期可落地、可维护。

### 后续使用极简指南  
- 启动私有库：`cd /Users/wutao/code/docker-registry && ./start_registry.sh`；  
- 启动项目：`cd /Users/wutao/code/fastapi_demo/backend && docker-compose -f docker-compose.dev.yml up -d`；  
- 新增镜像推送：`docker tag [镜像名] localhost:5001/[镜像名]:[标签] && docker push localhost:5001/[镜像名]:[标签]`。  