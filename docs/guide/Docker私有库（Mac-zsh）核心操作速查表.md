## 日期：2025-11-07  
## 标题：Docker私有库（Mac-zsh）核心操作速查表  
## 归档到：工具速查表  
## 关联主手册：《FastAPI项目开发环境配置指南（Mac）》  
## 关联子手册：《FastAPI项目-私有Docker镜像库搭建指南（Mac）》  
## 关联主任务：主手册中“步骤3：创建并启动docker-compose.dev.yml”的子步骤3.4  
## 适用范围：MVP项目及多项目Mac端本地开发（终端类型：zsh），快速查阅私有库核心操作，配套子手册使用  
## 核心定位：子手册的简化参考工具，不替代子手册详细步骤，聚焦“高频操作+极简命令”  

### 一、前置依赖（需已完成子手册步骤1-3）  
1. 私有库根目录：`/Users/wutao/code/docker-registry`  
2. 私有库端口：固定5001（映射容器5000端口）  
3. 认证信息：用户名`registry_user`（子手册步骤2创建）  
4. 依赖工具：Docker 28.5.1+、zsh终端（兼容bash脚本）  

### 二、核心操作速查（按使用场景分类）  
#### 场景1：私有库启停（最高频）  

（表格上空白行）  

| 操作目的 | 执行命令 | 注意事项 |  
|----------|----------|----------|  
| 启动私有库 | `cd /Users/wutao/code/docker-registry && ./start_registry.sh` | 自动停止旧容器，启动新容器并输出状态 |  
| 停止私有库 | `docker stop private-registry` | 仅停止容器，数据不丢失 |  
| 重启私有库 | `docker restart private-registry` | 用于日志清理、配置生效后 |  
| 彻底删除容器 | `docker rm -f private-registry` | 需重新执行启动脚本恢复服务 |  
| 查看容器状态 | `docker ps | grep private-registry` | 确认端口映射（5001->5000）和状态（Up） |  

（表格下空白行）  

#### 场景2：镜像推送（新增镜像至私有库）  
1. 登录私有库（推送前必须执行）：  
代码块开始（bash）  
docker login localhost:5001  
# 输入用户名：registry_user + 子手册步骤2设置的密码
代码块结束  

2. 拉取官方/外部镜像（示例：拉取nginx:latest）：  
代码块开始（bash）  
docker pull nginx:latest  
代码块结束  

3. 标记镜像为私有库地址：  
代码块开始（bash）  
docker tag nginx:latest localhost:5001/nginx:latest  
# 格式：docker tag [原镜像名]:[标签] localhost:5001/[镜像名]:[标签]
代码块结束  

4. 推送至私有库：  
代码块开始（bash）  
docker push localhost:5001/nginx:latest  
代码块结束  

#### 场景3：镜像拉取（项目使用私有库镜像）  
1. 项目登录私有库（首次拉取前执行）：  
代码块开始（bash）  
docker login localhost:5001  
# 同场景2的登录命令
代码块结束  

2. 配置`docker-compose.yml`（核心配置）：  
代码块开始（yaml）  
services:
  服务名:
    image: localhost:5001/[镜像名]:[标签]  # 示例：localhost:5001/postgres:14
    # 其他配置（ports/environment等）不变
代码块结束  

3. 项目启动（自动拉取私有库镜像）：  
代码块开始（bash）  
docker-compose -f docker-compose.dev.yml up -d
代码块结束  

#### 场景4：日常维护（排障+清理）  

（表格上空白行）  

| 操作目的 | 执行命令 | 作用 |  
|----------|----------|------|  
| 查看实时日志 | `docker logs -f private-registry` | 排查启动失败、推送失败等问题 |  
| 查看历史日志 | `docker logs --tail 100 private-registry` | 查看最近100行日志，避免刷屏 |  
| 清理未使用资源 | `docker system prune -a` | 释放存储空间（需输入y确认） |  
| 验证镜像存储 | `ls /Users/wutao/code/docker-registry/data/docker/registry/v2/repositories/` | 确认镜像是否已存储至私有库 |  
| 重置用户密码 | `htpasswd -B /Users/wutao/code/docker-registry/auth/htpasswd registry_user` | 忘记密码时使用，无需重新创建用户 |  

（表格下空白行）  

### 三、常见问题快速解决（子手册精简版）  

（表格上空白行）  

| 问题现象 | 直接解决方案 | 对应子手册问题场景 |  
|----------|--------------|--------------------|  
| 启动脚本提示“permission denied” | `chmod +x start_registry.sh` 或 `bash start_registry.sh` | zsh终端执行脚本权限问题 |  
| 推送提示“denied: access denied” | 重新执行 `docker login localhost:5001` 登录 | 登录状态失效或未登录 |  
| 日志显示“blob unknown” | `docker rm -f private-registry && ./start_registry.sh` | 历史非致命错误，重启清除 |  
| 拉取提示“pull access denied” | 确认镜像已推送至私有库，且登录成功 | 镜像未推送或登录失效 |  
| `nano` 编辑保存失败 | `sudo nano docker-compose.dev.yml`（输入当前用户密码） | 文件权限不足 |  

（表格下空白行）  

### 四、关联文档说明（显式关联）  
1. 依赖文档：《FastAPI项目开发环境配置指南（Mac）》（主手册）→ 提供项目整体环境上下文；  
2. 配套文档：《FastAPI项目-私有Docker镜像库搭建指南（Mac）》（子手册）→ 提供详细搭建步骤、迭代规范、全量沟通记录，本速查表为其简化参考工具；  
3. 使用逻辑：先通过子手册完成私有库搭建，再用本速查表快速执行日常操作，无需翻阅子手册复杂步骤。  

### 五、归档说明（明确分类+复用逻辑）  
1. 归档类别：工具速查表（独立于主/子手册，归为“开发工具-容器类”）；  
2. 复用场景：后续任何项目使用本地Docker私有库时，均可直接复用本速查表；  
3. 更新机制：若子手册迭代（如端口变更、认证配置修改），需同步更新本速查表对应内容，确保一致性。  