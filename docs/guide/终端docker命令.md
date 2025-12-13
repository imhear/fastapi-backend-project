

## 前置条件：通过docker界面配置国内镜像源，并重启Docker
{
  "builder": {
    "gc": {
      "defaultKeepStorage": "20GB",
      "enabled": true
    }
  },
  "experimental": false,
  "registry-mirrors": [
    "https://docker.m.daocloud.io",
    "https://hub-mirror.c.163.com",
    "https://docker.mirrors.ustc.edu.cn",
    "https://registry.docker-cn.com"
  ]
}

## 终端查看镜像源
wutao@wutaodeMacBook-Pro ~ % docker info | grep -i "registry mirrors" -A 3
 Registry Mirrors:
  https://docker.m.daocloud.io/
  https://hub-mirror.c.163.com/
  https://docker.mirrors.ustc.edu.cn/

## 终端拉取镜像  
wutao@wutaodeMacBook-Pro ~ % docker images | grep registry:2
wutao@wutaodeMacBook-Pro ~ % docker pull registry:2
2: Pulling from library/registry
6d464ea18732: Pull complete 
8e82f80af0de: Pull complete 
bbbdd6c6894b: Pull complete 
44cf07d57ee4: Pull complete 
3493bf46cdec: Pull complete 
Digest: sha256:a3d8aaa63ed8681a604f1dea0aa03f100d5895b6a58ace528858a7b332415373
Status: Downloaded newer image for registry:2
docker.io/library/registry:2

## 确认基础镜像拉取成功  
wutao@wutaodeMacBook-Pro ~ % docker images | grep registry  
registry     2         a3d8aaa63ed8   2 years ago   37.2MB

# 构建私有库镜像
wutao@wutaodeMacBook-Pro docker-registry % cd /Users/wutao/code/docker-registry
wutao@wutaodeMacBook-Pro docker-registry % docker build -t private-registry:latest .
[+] Building 1.6s (5/5) FINISHED                           docker:desktop-linux
 => [internal] load build definition from Dockerfile                       0.0s
 => => transferring dockerfile: 201B                                       0.0s
 => [internal] load metadata for docker.io/library/registry:2              1.3s
 => [internal] load .dockerignore                                          0.0s
 => => transferring context: 2B                                            0.0s
 => [1/1] FROM docker.io/library/registry:2@sha256:a3d8aaa63ed8681a604f1d  0.1s
 => => resolve docker.io/library/registry:2@sha256:a3d8aaa63ed8681a604f1d  0.0s
 => exporting to image                                                     0.1s
 => => exporting layers                                                    0.0s
 => => exporting manifest sha256:c428116ec044f7f80b0a5d66bf22ec630349745f  0.0s
 => => exporting config sha256:16fc51cba047489d7001d41df0cfd1394b1f9d26f8  0.0s
 => => exporting attestation manifest sha256:725a3281cfbffc1aa74f1148cdbd  0.0s
 => => exporting manifest list sha256:b62a303eb59cd45763d9e7077b6048195c3  0.0s
 => => naming to docker.io/library/private-registry:latest                 0.0s
 => => unpacking to docker.io/library/private-registry:latest              0.0s

 3 warnings found (use docker --debug to expand):
 - SecretsUsedInArgOrEnv: Do not use ARG or ENV instructions for sensitive data (ENV "REGISTRY_AUTH") (line 3)
 - SecretsUsedInArgOrEnv: Do not use ARG or ENV instructions for sensitive data (ENV "REGISTRY_AUTH_HTPASSWD_REALM") (line 4)
 - SecretsUsedInArgOrEnv: Do not use ARG or ENV instructions for sensitive data (ENV "REGISTRY_AUTH_HTPASSWD_PATH") (line 5)
wutao@wutaodeMacBook-Pro docker-registry %  

## 启动容器

错误示例（端口被占用）：
Last login: Thu Nov  6 14:06:19 on ttys000
wutao@wutaodeMacBook-Pro ~ % cd /Users/wutao/code/docker-registry
wutao@wutaodeMacBook-Pro docker-registry % rm -f start_registry.sh
wutao@wutaodeMacBook-Pro docker-registry % cat > start_registry.sh << 'EOF'
heredoc> #!/bin/bash  
docker rm -f private-registry > /dev/null 2>&1
docker run -d \
  --name private-registry \
  -p 5000:5000 \
  -v /Users/wutao/code/docker-registry/data:/var/lib/registry \
  -v /Users/wutao/code/docker-registry/auth:/auth \
  --restart=always \
  private-registry:latest
docker ps | grep private-registry
EOF
wutao@wutaodeMacBook-Pro docker-registry % cat start_registry.sh
#!/bin/bash  
docker rm -f private-registry > /dev/null 2>&1  
docker run -d \
  --name private-registry \
  -p 5000:5000 \
  -v /Users/wutao/code/docker-registry/data:/var/lib/registry \
  -v /Users/wutao/code/docker-registry/auth:/auth \
  --restart=always \
  private-registry:latest  
docker ps | grep private-registry  
EOF
wutao@wutaodeMacBook-Pro docker-registry % chmod +x start_registry.sh
wutao@wutaodeMacBook-Pro docker-registry % ./start_registry.sh
1919d37ac629dd1ce332ee0d82166122ba5c10114375e1bbff076f3f4f1c6168
docker: Error response from daemon: ports are not available: exposing port TCP 0.0.0.0:5000 -> 127.0.0.1:0: listen tcp 0.0.0.0:5000: bind: address already in use

Run 'docker run --help' for more information
wutao@wutaodeMacBook-Pro docker-registry % 

正确示例：
Last login: Thu Nov  6 14:06:19 on ttys000
wutao@wutaodeMacBook-Pro ~ % cd /Users/wutao/code/docker-registry
wutao@wutaodeMacBook-Pro docker-registry % rm -f start_registry.sh
wutao@wutaodeMacBook-Pro docker-registry % cat > start_registry.sh << 'EOF'
heredoc> #!/bin/bash  
docker rm -f private-registry > /dev/null 2>&1
docker run -d \
  --name private-registry \
  -p 5001:5000 \
  -v /Users/wutao/code/docker-registry/data:/var/lib/registry \
  -v /Users/wutao/code/docker-registry/auth:/auth \
  --restart=always \
  private-registry:latest
docker ps | grep private-registry
EOF
wutao@wutaodeMacBook-Pro docker-registry % chmod +x start_registry.sh
wutao@wutaodeMacBook-Pro docker-registry % ./start_registry.sh
23ff1388677dc95c7d8a2484f9cf2a3c0b36ca1b1ace0508a5ea1e6e77fa4800
23ff1388677d   private-registry:latest   "/entrypoint.sh /etc…"   Less than a second ago   Up Less than a second   0.0.0.0:5001->5000/tcp, [::]:5001->5000/tcp   private-registry
wutao@wutaodeMacBook-Pro docker-registry % docker ps | grep private-registry
23ff1388677d   private-registry:latest   "/entrypoint.sh /etc…"   24 seconds ago   Up 24 seconds   0.0.0.0:5001->5000/tcp, [::]:5001->5000/tcp   private-registry
wutao@wutaodeMacBook-Pro docker-registry % 

## 检查端口是否被占用
wutao@wutaodeMacBook-Pro docker-registry % lsof -i :5000
COMMAND   PID  USER   FD   TYPE            DEVICE SIZE/OFF NODE NAME
ControlCe 474 wutao   10u  IPv4 0x31bc3cea3f69475      0t0  TCP *:commplex-main (LISTEN)
ControlCe 474 wutao   11u  IPv6 0x31bc3c507fbbd15      0t0  TCP *:commplex-main (LISTEN)
wutao@wutaodeMacBook-Pro docker-registry % 

## # 拉取官方镜像  
docker pull postgres:14
# 标记为私有库地址（5001端口）  
docker tag postgres:14 localhost:5001/postgres:14
# 推送至私有库（需已登录localhost:5001）
docker push localhost:5001/postgres:14 

wutao@wutaodeMacBook-Pro backend % docker pull postgres:14
14: Pulling from library/postgres
6859cf44df63: Pull complete 
94a9f27c6a19: Pull complete 
69c4c2724c54: Pull complete 
8f102a3e9eba: Pull complete 
141766d28057: Pull complete 
fbdb144207da: Pull complete 
176f5541cd46: Pull complete 
52e6c2a9482c: Pull complete 
d7ecded7702a: Pull complete 
3f3e856bb0a3: Pull complete 
5bacde1ae2d4: Pull complete 
72bef34af7da: Pull complete 
9e6a70602f2a: Pull complete 
ad3dd24977f8: Pull complete 
Digest: sha256:962ffbe9f6418387643411b127c1db27465e5a23b9a8849bfaf45fa6323963ce
Status: Downloaded newer image for postgres:14
docker.io/library/postgres:14

wutao@wutaodeMacBook-Pro backend % docker tag postgres:14 localhost:5001/postgres:14

wutao@wutaodeMacBook-Pro backend % docker push localhost:5001/postgres:14
The push refers to repository [localhost:5001/postgres]
fbdb144207da: Pushed 
176f5541cd46: Pushed 
141766d28057: Pushed 
94a9f27c6a19: Pushed 
8f102a3e9eba: Pushed 
3f3e856bb0a3: Pushed 
69c4c2724c54: Pushed 
9e6a70602f2a: Pushed 
d7ecded7702a: Pushed 
6859cf44df63: Pushed 
5bacde1ae2d4: Pushed 
52e6c2a9482c: Pushed 
72bef34af7da: Pushed 
ad3dd24977f8: Pushed 
14: digest: sha256:7d49493539d834bd2a2289cdb7e9231834d66df2e5037ff6e70082bf26a4341b size: 3627

i Info → Not all multiplatform-content is present and only the available single-platform image was pushed
          sha256:962ffbe9f6418387643411b127c1db27465e5a23b9a8849bfaf45fa6323963ce -> sha256:7d49493539d834bd2a2289cdb7e9231834d66df2e5037ff6e70082bf26a4341b
wutao@wutaodeMacBook-Pro backend % 

## 拉取`rabbitmq:3.13-management`镜像并推送至私有库：   
# 拉取官方镜像  
docker pull rabbitmq:3.13-management
# 标记为私有库地址（5001端口）  
docker tag rabbitmq:3.13-management localhost:5001/rabbitmq:3.13-management
# 推送至私有库（需已登录localhost:5001）  
docker push localhost:5001/rabbitmq:3.13-management 

wutao@wutaodeMacBook-Pro backend % docker pull rabbitmq:3.13-management
3.13-management: Pulling from library/rabbitmq
5dfddc3658b8: Pull complete 
5a061f63f03b: Pull complete 
50095a1a3490: Pull complete 
450217c3094e: Pull complete 
4b3ffd8ccb52: Pull complete 
8ddbdcbe86b0: Pull complete 
ce334ee7a96e: Pull complete 
e32118121bc1: Pull complete 
1fecf0e475be: Pull complete 
a7620a19f6fc: Pull complete 
Digest: sha256:3b65f271d3e6028ef7609dadbc36e41c2fc29f67ab62103099ae44792c8dbda8
Status: Downloaded newer image for rabbitmq:3.13-management
docker.io/library/rabbitmq:3.13-management

wutao@wutaodeMacBook-Pro backend % docker tag rabbitmq:3.13-management localhost:5001/rabbitmq:3.13-management
wutao@wutaodeMacBook-Pro backend % docker push localhost:5001/rabbitmq:3.13-management
The push refers to repository [localhost:5001/rabbitmq]
5a061f63f03b: Pushed 
5dfddc3658b8: Pushed 
1fecf0e475be: Pushed 
8ddbdcbe86b0: Pushed 
450217c3094e: Pushed 
4b3ffd8ccb52: Pushed 
ce334ee7a96e: Pushed 
a7620a19f6fc: Pushed 
e32118121bc1: Pushed 
50095a1a3490: Pushed 
3.13-management: digest: sha256:1a738194a77ad69598f42c2682eb752560a48740f19b8ba9669cbbc43a8108aa size: 2888

i Info → Not all multiplatform-content is present and only the available single-platform image was pushed
          sha256:3b65f271d3e6028ef7609dadbc36e41c2fc29f67ab62103099ae44792c8dbda8 -> sha256:1a738194a77ad69598f42c2682eb752560a48740f19b8ba9669cbbc43a8108aa
wutao@wutaodeMacBook-Pro backend % 


##   3. 验证镜像已推送至私有库：
# 查看私有库中postgres镜像  
ls /Users/wutao/code/docker-registry/data/docker/registry/v2/repositories/postgres
# 查看私有库中rabbitmq镜像  
ls /Users/wutao/code/docker-registry/data/docker/registry/v2/repositories/rabbitmq  

wutao@wutaodeMacBook-Pro backend % ls /Users/wutao/code/docker-registry/data/docker/registry/v2/repositories/postgres
_layers		_manifests	_uploads
wutao@wutaodeMacBook-Pro backend % ls /Users/wutao/code/docker-registry/data/docker/registry/v2/repositories/rabbitmq
_layers		_manifests	_uploads
wutao@wutaodeMacBook-Pro backend % 

## 验证配置文件语法正确性（若输出完整配置内容且无报错，说明语法正确）
wutao@wutaodeMacBook-Pro backend % docker-compose -f docker-compose.dev.yml config
WARN[0000] /Users/wutao/code/fastapi_demo/backend/docker-compose.dev.yml: the attribute `version` is obsolete, it will be ignored, please remove it to avoid potential confusion 
name: backend
services:
  postgres:
    environment:
      POSTGRES_DB: xxx
      POSTGRES_PASSWORD: xxx
      POSTGRES_USER: xxx
    image: localhost:5001/postgres:14
    networks:
      default: null
    ports:
      - mode: ingress
        target: 5432
        published: "5433"
        protocol: tcp
    restart: always
    user: root:root
    volumes:
      - type: bind
        source: /usr/local/var/postgresql@14
        target: /var/lib/postgresql/data
        bind:
          create_host_path: true
  rabbitmq:
    environment:
      RABBITMQ_DEFAULT_PASS: guest
      RABBITMQ_DEFAULT_USER: guest
    image: localhost:5001/rabbitmq:3.13-management
    networks:
      default: null
    ports:
      - mode: ingress
        target: 5672
        published: "5672"
        protocol: tcp
      - mode: ingress
        target: 15672
        published: "15672"
        protocol: tcp
    restart: always
    volumes:
      - type: volume
        source: rabbitmq_data
        target: /var/lib/rabbitmq
        volume: {}
networks:
  default:
    name: backend_default
volumes:
  rabbitmq_data:
    name: backend_rabbitmq_data
wutao@wutaodeMacBook-Pro backend %

## 启动项目容器，在项目根目录执行
cd /Users/wutao/code/fastapi_demo/backend
docker-compose -f docker-compose.dev.yml up -d
## 验证镜像拉取可用性（确认是否从私有库拉取镜像并启动成功）：
docker-compose -f docker-compose.dev.yml ps

wutao@wutaodeMacBook-Pro backend % cd /Users/wutao/code/fastapi_demo/backend
wutao@wutaodeMacBook-Pro backend % docker-compose -f docker-compose.dev.yml up -d
WARN[0000] /Users/wutao/code/fastapi_demo/backend/docker-compose.dev.yml: the attribute `version` is obsolete, it will be ignored, please remove it to avoid potential confusion 
[+] Running 4/4
 ✔ Network backend_default       Created                                   0.0s 
 ✔ Volume backend_rabbitmq_data  Created                                   0.0s 
 ✔ Container backend-rabbitmq-1  Started                                   0.4s 
 ✔ Container backend-postgres-1  Started                                   0.4s 
wutao@wutaodeMacBook-Pro backend % docker-compose -f docker-compose.dev.yml ps
WARN[0000] /Users/wutao/code/fastapi_demo/backend/docker-compose.dev.yml: the attribute `version` is obsolete, it will be ignored, please remove it to avoid potential confusion 
NAME                 IMAGE                                     COMMAND                   SERVICE    CREATED          STATUS          PORTS
backend-postgres-1   localhost:5001/postgres:14                "docker-entrypoint.s…"   postgres   12 seconds ago   Up 11 seconds   0.0.0.0:5433->5432/tcp, [::]:5433->5432/tcp
backend-rabbitmq-1   localhost:5001/rabbitmq:3.13-management   "docker-entrypoint.s…"   rabbitmq   12 seconds ago   Up 11 seconds   0.0.0.0:5672->5672/tcp, [::]:5672->5672/tcp, 0.0.0.0:15672->15672/tcp, [::]:15672->15672/tcp
wutao@wutaodeMacBook-Pro backend % 

## 确认基础镜像
wutao@wutaodeMacBook-Pro backend % docker images
REPOSITORY                   TAG               IMAGE ID       CREATED         SIZE
postgres                     14                962ffbe9f641   2 days ago      622MB
localhost:5001/postgres      14                962ffbe9f641   2 days ago      622MB
localhost:5001/hello-world   test              56433a6be3fd   3 months ago    20.3kB
hello-world                  latest            56433a6be3fd   3 months ago    20.3kB
rabbitmq                     3.13-management   3b65f271d3e6   13 months ago   389MB
localhost:5001/rabbitmq      3.13-management   3b65f271d3e6   13 months ago   389MB
private-registry             latest            b62a303eb59c   2 years ago     37.2MB
registry                     2                 a3d8aaa63ed8   2 years ago     37.2MB
wutao@wutaodeMacBook-Pro backend % 

## 私有库日常维护（核心目标：掌握镜像清理、日志查看等常用操作）
## 清理过期/未使用的Docker资源（镜像、容器、卷等）（需手动输入y确认：  
docker system prune -a
## 查看私有库容器运行日志（排查问题用）：  
代码块开始（bash）  
## 查看实时日志（按Ctrl+C停止）  
docker logs -f private-registry
## 查看历史日志（仅输出最后100行）  
docker logs --tail 100 private-registry
## 停止/重启私有库容器（如需维护）：  
## 停止容器  
docker stop private-registry
## 重启容器  
docker restart private-registry
## 彻底删除容器（需重新执行start_registry.sh启动）  
docker rm -f private-registry 

## （按需执行）清理 Docker 未使用资源（释放存储空间）
wutao@wutaodeMacBook-Pro backend % docker system prune -a
WARNING! This will remove:
  - all stopped containers
  - all networks not used by at least one container
  - all images without at least one container associated to them
  - all build cache

Are you sure you want to continue? [y/N] y
Deleted Images:
untagged: postgres:14
untagged: rabbitmq:3.13-management
untagged: registry:2
untagged: localhost:5001/hello-world:test
untagged: hello-world:latest
deleted: sha256:56433a6be3fda188089fb548eae3d91df3ed0d6589f7c2656121b911198df065
deleted: sha256:2771e37a12b7bcb2902456ecf3f29bf9ee11ec348e66e8eb322d9780ad7fc2df

Deleted build cache objects:
ud81koqgbgkpza4qa821ybyos
3avnvkavjszir9o1om0h3mczs
l8agnvbv8pibbm9bnsyo4vzeq
gp7qnkw64chbuejslomed3hrh
o5jaoo6wnvnps9rqceywbu66k
v09b7dqcqaqayblg8z1hbcvjz
6jlcu6mgv10st5xnsu45n3tnh

Total reclaimed space: 10.15MB
wutao@wutaodeMacBook-Pro backend %  

## （必做验证）查看私有库日志，确认无错误
wutao@wutaodeMacBook-Pro backend % docker logs --tail 100 private-registry
time="2025-11-06T08:28:31.251440212Z" level=error msg="response completed with error" auth.user.name="registry_user" err.code="blob unknown" err.detail=sha256:e32118121bc1f5db85b4422803a0baab8510d9d2c09592b2b2c406864d0a064c err.message="blob unknown to registry" go.version=go1.20.8 http.request.host="localhost:5001" http.request.id=811000a6-6480-4543-bada-f13e500f7ba8 http.request.method=HEAD http.request.remoteaddr="172.17.0.1:58006" http.request.uri="/v2/rabbitmq/blobs/sha256:e32118121bc1f5db85b4422803a0baab8510d9d2c09592b2b2c406864d0a064c" http.request.useragent="docker/28.5.1 go/go1.24.8 git-commit/f8215cc kernel/6.10.14-linuxkit os/linux arch/amd64 containerd-client/2.1.4+unknown storage-driver/overlayfs UpstreamClient(Docker-Client/28.5.1 \(darwin\))" http.response.contenttype="application/json; charset=utf-8" http.response.duration=17.038068ms http.response.status=404 http.response.written=157 vars.digest="sha256:e32118121bc1f5db85b4422803a0baab8510d9d2c09592b2b2c406864d0a064c" vars.name=rabbitmq 
time="2025-11-06T08:28:31.253898829Z" level=info msg="authorized request" go.version=go1.20.8 http.request.host="localhost:5001" http.request.id=545f493b-3223-4c0a-a9af-baf6d561babe http.request.method=HEAD http.request.remoteaddr="172.17.0.1:57978" http.request.uri="/v2/rabbitmq/blobs/sha256:50095a1a3490af208df3b4ad45ddd4a375cd874cc354bb9
。。。
time="2025-11-06T08:31:59.566337049Z" level=info msg="PurgeUploads starting: olderThan=2025-10-30 08:31:59.562771656 +0000 UTC m=-601919.954024379, actuallyDelete=true" 
time="2025-11-06T08:31:59.574876939Z" level=info msg="Purge uploads finished.  Num deleted=0, num errors=0" 
time="2025-11-06T08:31:59.574916337Z" level=info msg="Starting upload purge in 24h0m0s" go.version=go1.20.8 instance.id=c2f5fd2b-9532-478b-bfbd-638c9a7ad03c service=registry version=2.8.3 

## 停止/重启私有库容器（如需维护）：  
wutao@wutaodeMacBook-Pro backend % docker stop private-registry
private-registry
wutao@wutaodeMacBook-Pro backend % 


## 重启私有库容器，清除历史错误日志：
cd /Users/wutao/code/docker-registry
./start_registry.sh
## 验证日志无新错误
docker logs --tail 50 private-registry代码块结束
## （可选）验证项目容器仍正常运行：
cd /Users/wutao/code/fastapi_demo/backend
docker-compose -f docker-compose.dev.yml ps

## 重启私有库容器，清除历史错误日志
wutao@wutaodeMacBook-Pro backend % cd /Users/wutao/code/docker-registry
wutao@wutaodeMacBook-Pro docker-registry % ./start_registry.sh                 

31c27d6f57095bbdd93befd2579b20ee78cf042f3e35f946cad622061773b958
31c27d6f5709   private-registry:latest                   "/entrypoint.sh /etc…"   1 second ago   Up Less than a second   0.0.0.0:5001->5000/tcp, [::]:5001->5000/tcp                                                    private-registry
## 验证日志无新错误
wutao@wutaodeMacBook-Pro docker-registry % docker logs --tail 50 private-registry
time="2025-11-07T02:31:39.136683301Z" level=warning msg="No HTTP secret provided - generated random secret. This may cause problems with uploads if multiple registries are behind a load-balancer. To provide a shared secret, fill in http.secret in the configuration file or set the REGISTRY_HTTP_SECRET environment variable." go.version=go1.20.8 instance.id=15173bc7-e306-489f-a16c-4f9032b06103 service=registry version=2.8.3 
time="2025-11-07T02:31:39.13685688Z" level=info msg="redis not configured" go.version=go1.20.8 instance.id=15173bc7-e306-489f-a16c-4f9032b06103 service=registry version=2.8.3 
time="2025-11-07T02:31:39.137095008Z" level=info msg="Starting upload purge in 59m0s" go.version=go1.20.8 instance.id=15173bc7-e306-489f-a16c-4f9032b06103 service=registry version=2.8.3 
time="2025-11-07T02:31:39.148115718Z" level=info msg="using inmemory blob descriptor cache" go.version=go1.20.8 instance.id=15173bc7-e306-489f-a16c-4f9032b06103 service=registry version=2.8.3 
time="2025-11-07T02:31:39.150012133Z" level=info msg="listening on [::]:5000" go.version=go1.20.8 instance.id=15173bc7-e306-489f-a16c-4f9032b06103 service=registry version=2.8.3 
## （可选）验证项目容器仍正常运行：
wutao@wutaodeMacBook-Pro docker-registry % cd /Users/wutao/code/fastapi_demo/backend
wutao@wutaodeMacBook-Pro backend % docker-compose -f docker-compose.dev.yml ps
WARN[0000] /Users/wutao/code/fastapi_demo/backend/docker-compose.dev.yml: the attribute `version` is obsolete, it will be ignored, please remove it to avoid potential confusion 
NAME                 IMAGE                                     COMMAND                   SERVICE    CREATED       STATUS       PORTS
backend-postgres-1   localhost:5001/postgres:14                "docker-entrypoint.s…"   postgres   2 hours ago   Up 2 hours   0.0.0.0:5433->5432/tcp, [::]:5433->5432/tcp
backend-rabbitmq-1   localhost:5001/rabbitmq:3.13-management   "docker-entrypoint.s…"   rabbitmq   2 hours ago   Up 2 hours   0.0.0.0:5672->5672/tcp, [::]:5672->5672/tcp, 0.0.0.0:15672->15672/tcp, [::]:15672->15672/tcp
wutao@wutaodeMacBook-Pro backend % 
