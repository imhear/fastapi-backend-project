## 日期：2025-11-10  
## 标题：MVP前端开发手册（一）：项目初始化与Axios封装  
## 归档到：开发手册集  
## 关联主手册：《FastAPI项目开发环境配置指南（Mac）》  
## 关联文档：  
1. 《MVP关键信息逐项确认速查表》；  
2. 《AI学习对齐项目架构及代码风格开发手册》（手册1，前端代码风格+组合式API规范）；  
3. 《代码及项目版本约定开发手册》（手册2，版本管理基础）；  
4. 《MVP 前端部署与环境配置指南》（手册4，前端Docker环境+环境变量基础）；  
5. 《MVP 后端部署与环境配置指南》（手册3，后端API依赖）；  
6. 《开发文档迭代沟通规范（通用版）》；  
## 适用范围：MVP前端项目（Vue3+Vite+Element Plus）的初始化搭建、Axios请求封装，适配Mac系统zsh终端  
## 核心目标：完成前端项目基础搭建，实现统一的Axios请求拦截（Token携带）、错误处理、环境变量适配，支撑后续登录页、列表页的接口调用，符合前端功能封层架构  

### 一、前置说明  
1. 本手册严格遵循《开发文档迭代沟通规范（通用版）》，所有代码块（终端命令、Vue配置、JS代码等）均按“代码块开始/结束”标记处理；  
2. 核心依据：《MVP关键信息逐项确认速查表》前端需求，适配Vue 3.3+、Vite 5.0+、Axios 1.6+、Element Plus 2.4+；  
3. 前置条件：  
   - 已完成手册1-4确认，熟悉前端功能封层架构（api、components、utils等目录职责）；  
   - 前端Docker环境已通过手册4配置完成（Docker Desktop启动正常）；  
   - 后端服务已通过手册3启动（API基础路径`http://localhost:8000/api/v1`可访问）；  
4. 核心关联：环境变量配置与手册4的`VITE_API_BASE_URL`一致，Axios封装适配后端Token验证逻辑（手册6接口权限要求）。  

### 二、文档关联说明  
- 依赖手册：  
  1. 《AI学习对齐项目架构及代码风格开发手册》（手册1，前端功能封层+代码规范）；  
  2. 《MVP 前端部署与环境配置指南》（手册4，Docker环境+端口/环境变量基础）；  
  3. 《MVP 后端部署与环境配置指南》（手册3，后端API依赖）；  
- 后续依赖本手册的手册：  
  1. 手册8《MVP前端开发手册（二）：登录页与首页》（复用Axios封装、Pinia状态管理、路由配置）；  
  2. 手册10《MVP前端开发手册（三）：开发手册列表页》（复用api目录的请求方式，调用手册6的接口）；  
  3. 所有后续前端开发手册（均依赖本手册的基础封装）。 

### 三、核心内容  
#### （一）前端项目初始化（Vue3+Vite+Element Plus）  
1. 终端操作流程（适配zsh，创建项目并安装依赖）：  
代码块开始（bash）
# 1. 切换到项目根目录（与后端项目同级，参考手册4目录结构）
cd /Users/your-name/Projects/MVP项目根目录

# 2. 创建Vue3+Vite项目（项目名：frontend，与手册4的Docker配置目录一致）
npm create vite@latest frontend -- --template vue

# 执行后按提示操作：
# - 项目名确认：直接回车（默认frontend）
# - 框架选择：Vue（已默认选中）
# - 变体选择：JavaScript（或TypeScript，按项目实际技术栈选择）

# 3. 进入项目目录并安装核心依赖
cd frontend
npm install
npm install axios@1.6.8 element-plus @element-plus/icons-vue pinia vue-router@4

# 依赖说明：
# - axios：请求封装核心
# - element-plus：UI组件库（支撑表单、按钮等）
# - @element-plus/icons-vue：Element Plus图标库
# - pinia：状态管理（存储登录Token）
# - vue-router：路由管理（登录页、首页跳转）

# 4. 验证项目初始化成功（启动开发服务，适配手册4的热重载配置）
npm run dev
# 预期输出：VITE v5.0.12 ready in 300 ms → 访问 http://localhost:8080（与手册4端口一致）
代码块结束

2. 项目目录结构（功能封层，与手册1前端架构一致）：  
代码块开始（text）
frontend/
├── node_modules/          # 依赖包（Docker挂载时已排除，参考手册4）
├── public/                # 静态资源
├── src/
│   ├── api/               # 接口请求目录（功能封层核心：按业务模块拆分）
│   │   ├── index.js       # Axios实例封装（本文档核心）
│   │   └── user.js        # 用户相关接口（登录接口后续实现）
│   ├── assets/            # 静态资源（图片、样式）
│   ├── components/        # 公共组件
│   ├── layouts/           # 布局组件（如首页布局）
│   ├── router/            # 路由配置
│   │   └── index.js       # 路由规则定义
│   ├── stores/            # Pinia状态管理
│   │   └── userStore.js   # 用户状态（Token存储）
│   ├── utils/             # 工具函数目录
│   │   └── auth.js        # 权限工具（Token存储/读取）
│   ├── views/             # 页面组件
│   │   ├── LoginView.vue  # 登录页（手册8核心）
│   │   └── HomeView.vue   # 首页（手册8核心）
│   ├── App.vue            # 根组件
│   ├── main.js            # 入口文件
│   └── style.css          # 全局样式
├── .env.development       # 开发环境变量（与手册4一致）
├── .env.production        # 生产环境变量
├── package.json           # 项目依赖配置
└── vite.config.js         # Vite配置（适配Docker、跨域等）
代码块结束

#### （二）环境变量配置（与手册4的Docker环境变量对齐）  
1. 创建开发环境变量文件（`frontend/.env.development`）：  
代码块开始（text）
# 开发环境变量（与手册4的docker-compose.frontend.yml环境变量一致）
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_APP_TITLE=MVP开发手册管理系统
代码块结束

2. 生产环境变量文件（`frontend/.env.production`，预留部署用）：  
代码块开始（text）
# 生产环境变量（后续部署时替换为实际服务地址）
VITE_API_BASE_URL=https://api.your-domain.com/api/v1
VITE_APP_TITLE=MVP开发手册管理系统
代码块结束

#### （三）Axios封装（核心：拦截器、错误处理、Token携带）  
1. 权限工具函数（`frontend/src/utils/auth.js`，存储/读取Token）：  
代码块开始（javascript）
// 存储Token到本地存储
export const setToken = (token) => {
  localStorage.setItem('mvp_access_token', token)
}

// 读取本地存储的Token
export const getToken = () => {
  return localStorage.getItem('mvp_access_token') || ''
}

// 清除Token（退出登录时使用）
export const removeToken = () => {
  localStorage.removeItem('mvp_access_token')
}

// 判断是否已登录（Token是否存在）
export const isLogin = () => {
  return !!getToken()
}
代码块结束

2. Axios实例封装（`frontend/src/api/index.js`，统一请求配置）：  
代码块开始（javascript）
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getToken, removeToken } from '@/utils/auth'
import router from '@/router'

// 创建Axios实例（适配后端API基础路径）
const service = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL, // 读取环境变量，与手册4一致
  timeout: 5000, // 请求超时时间（5秒）
  headers: {
    'Content-Type': 'application/json;charset=utf-8'
  }
})

// 请求拦截器：添加Token，适配后端权限验证（手册6接口要求）
service.interceptors.request.use(
  (config) => {
    // 若已登录，携带Token到请求头
    if (getToken()) {
      config.headers['Authorization'] = `Bearer ${getToken()}`
    }
    return config
  },
  (error) => {
    // 请求错误处理
    ElMessage.error(`请求异常：${error.message}`)
    return Promise.reject(error)
  }
)

// 响应拦截器：统一错误处理、Token失效处理
service.interceptors.response.use(
  (response) => {
    // 后端响应格式统一为 { code, message, data }（与手册6接口一致）
    const res = response.data
    if (res.code !== 200) {
      // 非200状态码均视为错误
      ElMessage.error(res.message || '请求失败')
      // Token失效（示例：后端返回401时）
      if (res.code === 401) {
        ElMessageBox.confirm(
          'Token已失效，请重新登录',
          '权限验证失败',
          {
            confirmButtonText: '重新登录',
            cancelButtonText: '取消',
            type: 'warning'
          }
        ).then(() => {
          removeToken() // 清除失效Token
          router.push('/login') // 跳转至登录页
          window.location.reload() // 刷新页面
        })
      }
      return Promise.reject(res)
    }
    return res // 成功响应直接返回data
  },
  (error) => {
    // 网络错误、后端500等处理
    let errorMsg = '网络异常，请稍后重试'
    if (error.response) {
      const status = error.response.status
      switch (status) {
        case 404:
          errorMsg = '接口不存在'
          break
        case 500:
          errorMsg = '服务器内部错误'
          break
        default:
          errorMsg = `请求错误（${status}）`
      }
    }
    ElMessage.error(errorMsg)
    return Promise.reject(error)
  }
)

// 导出get/post请求方法（简化接口调用）
export const request = {
  get: (url, params = {}) => service.get(url, { params }),
  post: (url, data = {}) => service.post(url, data),
  put: (url, data = {}) => service.put(url, data),
  delete: (url, params = {}) => service.delete(url, { params })
}

export default service
代码块结束

3. 接口模块拆分示例（`frontend/src/api/user.js`，登录接口预留）：  
代码块开始（javascript）
import { request } from './index'

// 登录接口（对接手册6的后端登录接口）
export const login = (username, password) => {
  return request.post('/login', { username, password })
}

// 退出登录接口（后续实现）
export const logout = () => {
  return request.post('/logout')
}
代码块结束

#### （四）Pinia状态管理配置（存储登录状态，支撑Axios Token）  
1. 用户状态存储（`frontend/src/stores/userStore.js`）：  
代码块开始（javascript）
import { defineStore } from 'pinia'
import { login as userLogin, logout as userLogout } from '@/api/user'
import { setToken, getToken, removeToken } from '@/utils/auth'

// 定义用户状态存储
export const useUserStore = defineStore('user', {
  state: () => ({
    token: getToken(), // 初始化时读取本地Token
    username: '',
    isSuperuser: false
  }),
  actions: {
    // 登录操作：调用登录接口，存储Token和用户信息
    async login(username, password) {
      const res = await userLogin(username, password)
      const { access_token, user } = res.data
      this.token = access_token
      this.username = user.username
      this.isSuperuser = user.is_superuser
      setToken(access_token) // 同步到本地存储
    },
    // 退出登录：清除状态和本地Token
    async logout() {
      await userLogout()
      this.token = ''
      this.username = ''
      this.isSuperuser = false
      removeToken()
    }
  }
})
代码块结束

2. 入口文件配置（`frontend/src/main.js`，初始化Pinia和Element Plus）：  
代码块开始（javascript）
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import App from './App.vue'
import router from './router'

// 创建Vue应用
const app = createApp(App)

// 注册Pinia（状态管理）
app.use(createPinia())

// 注册Element Plus和图标
app.use(ElementPlus)
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

// 注册路由（后续手册8配置路由规则）
app.use(router)

// 挂载根组件
app.mount('#app')
代码块结束

#### （五）验证步骤（确保初始化和封装生效）  
1. 终端验证（适配zsh）：  
代码块开始（bash）
# 1. 启动前端开发服务
cd /Users/your-name/Projects/MVP项目根目录/frontend
npm run dev

# 2. 验证依赖安装和配置生效
# - 访问 http://localhost:8080，预期显示Vue默认首页（无报错）
# - 打开浏览器开发者工具→Console，执行以下命令，预期无报错：
#   import.meta.env.VITE_API_BASE_URL → 输出 "http://localhost:8000/api/v1"
#   import('@/api/index.js').then(mod => console.log(mod.default)) → 输出Axios实例

# 3. 验证Axios请求基础功能（测试后端健康检查接口，需后端已启动）
# 打开Console执行：
import('@/api/index.js').then(({ request }) => {
  request.get('/health').then(res => console.log('健康检查成功：', res)).catch(err => console.log('错误：', err))
})
# 预期输出：健康检查成功（若后端已实现/health接口）或404（后续后端补充，当前无报错即正常）
代码块结束

2. 核心验证项：  
   | 验证目标       | 操作步骤                          | 预期结果                                  |  
   |----------------|-----------------------------------|-------------------------------------------|  
   | 环境变量生效   | 浏览器Console执行`import.meta.env.VITE_API_BASE_URL` | 输出`http://localhost:8000/api/v1`（与手册4一致） |  
   | Axios实例创建  | Console执行`import('@/api/index.js').then(mod => console.log(mod.default))` | 输出Axios实例对象，无语法错误 |  
   | Pinia初始化    | Console执行`import('@/stores/userStore.js').then(mod => console.log(mod.useUserStore()))` | 输出用户状态对象，token为空字符串 |  

#### （六）常见问题排查（前端初始化与Axios相关）  
| 问题场景 | 解决方法 | 关联手册/章节 |  
|----------|----------|---------------|  
| npm install报错“依赖冲突” | 1. 删除node_modules和package-lock.json；2. 执行`npm cache clean --force`；3. 重新执行`npm install` | 本手册章节（一）1 |  
| 启动服务报错“port 8080 is already in use” | 1. 参考手册4修改端口：vite.config.js中添加`server: { port: 8081 }`；2. 同步更新.env.development的API路径（若需） | 手册4章节（二） |  
| Axios导入报错“Module not found” | 确认axios已安装：`npm list axios`，未安装则执行`npm install axios@1.6.8` | 本手册章节（一）1 |  
| 环境变量`import.meta.env`无值 | 1. 确保.env.development文件在frontend根目录；2. 变量名以`VITE_`开头；3. 重启开发服务 | 本手册章节（二）1 |  
| Element Plus组件不显示样式 | 确认已导入样式：`import 'element-plus/dist/index.css'`，且在main.js中注册ElementPlus | 本手册章节（四）2 |  

### 四、沟通记录（按轮次1开始独立记录）  
| 轮次 | 开发者意图 | 执行反馈 | 调整说明 |  
|------|------------|----------|----------|  
| 1 | 按14本手册清单顺序，输出手册7《MVP前端开发手册（一）：项目初始化与Axios封装》，实现前端项目搭建和Axios封装 | 输出初始手册，包含项目初始化、环境变量、Axios拦截器、Pinia配置，代码块适配zsh，符合功能封层架构 | 无 |  

 