## 日期：2025-11-10  
## 标题：MVP前端开发手册（二）：登录页与首页  
## 归档到：开发手册集  
## 关联主手册：《FastAPI项目开发环境配置指南（Mac）》  
## 适用范围：MVP前端登录页、首页开发，含路由守卫、表单校验、登录态管理  
## 核心目标：完成登录页（账号密码输入、表单校验、登录接口调用）、首页（登录态展示、退出登录），实现路由权限控制（未登录跳转登录页），支撑后续列表页开发  

### 一、前置说明  
1. 本手册严格遵循《开发文档迭代沟通规范（通用版）》，所有代码块均按“代码块开始/结束”标记处理，禁止使用```；  
2. 核心依据：《MVP关键信息逐项确认速查表》前端登录需求，适配Vue3组合式API、Element Plus表单组件、Pinia状态管理；  
3. 前置条件：  
   - 已完成手册7确认，Axios封装、Pinia、路由框架已就绪；  
   - 后端服务已启动（手册3），登录接口（`/api/v1/login`）可正常调用（返回Token）；  
   - 前端开发服务已启动（`npm run dev`，端口8080）；  
4. 核心关联：登录页调用后端登录接口（手册3/6），路由守卫依赖Pinia的Token状态（手册7），首页布局为后续列表页提供基础。  

### 二、文档关联说明（按规范前置）  
| 关联文档名称 | 作用 | 使用逻辑 |  
|--------------|------|----------|  
| 《MVP关键信息逐项确认速查表》 | 提供前端登录功能核心需求，明确表单校验、登录流闭环要求 | 开发前参考需求定义，确保功能覆盖核心场景 |  
| 《AI学习对齐项目架构及代码风格开发手册》（手册1） | 规范前端组合式API使用、表单开发标准，确保代码风格统一 | 开发过程中遵循组合式API写法、组件命名规范 |  
| 《MVP前端开发手册（一）：项目初始化与Axios封装》（手册7） | 提供Axios请求封装、Pinia状态管理、路由基础配置 | 直接复用`api/index.js`请求方法、`userStore.js`状态存储、路由实例 |  
| 《MVP 后端部署与环境配置指南》（手册3） | 确保后端服务正常启动，登录接口可访问 | 开发前验证`http://localhost:8000/api/v1/login`接口可用性 |  
| 《MVP后端开发手册（二）：列表与分类接口》（手册6） | 明确后端接口权限要求（Token验证） | 路由守卫、Axios Token携带需适配该手册的权限逻辑 |  
| 《开发文档迭代沟通规范（通用版）》 | 规范手册格式、代码块标记、沟通记录规则 | 手册编写全程遵循格式要求，沟通记录独立轮次编号 |  

### 三、核心内容  
#### （一）路由配置（含权限守卫，控制登录访问）  
1. 路由规则定义（`frontend/src/router/index.js`）：  
代码块开始（javascript）
import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/userStore'
import { ElMessage } from 'element-plus'

// 导入页面组件
const LoginView = () => import('@/views/LoginView.vue')
const HomeView = () => import('@/views/HomeView.vue')

// 路由守卫：验证是否登录（未登录跳转登录页）
const requireAuth = (to, from, next) => {
  const userStore = useUserStore()
  if (userStore.token) {
    next() // 已登录，放行
  } else {
    ElMessage.warning('请先登录')
    next('/login') // 未登录，跳转登录页
  }
}

// 路由规则
const routes = [
  {
    path: '/',
    redirect: '/home' // 默认跳转首页
  },
  {
    path: '/login',
    name: 'Login',
    component: LoginView,
    meta: { requiresAuth: false } // 公开路由，无需登录
  },
  {
    path: '/home',
    name: 'Home',
    component: HomeView,
    meta: { requiresAuth: true } // 私有路由，需登录
  }
]

// 创建路由实例
const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

// 全局路由守卫：拦截所有路由请求
router.beforeEach((to, from, next) => {
  if (to.meta.requiresAuth) {
    requireAuth(to, from, next) // 私有路由，验证登录
  } else {
    next() // 公开路由，直接放行
  }
})

export default router
代码块结束

#### （二）登录页实现（表单校验+接口调用+Token存储）  
1. 登录页组件（`frontend/src/views/LoginView.vue`）：  
代码块开始（vue）
<template>
  <div class="login-container">
    <el-card class="login-card">
      <h2 class="login-title">MVP开发手册管理系统</h2>
      <el-form :model="loginForm" :rules="loginRules" ref="loginFormRef" label-width="80px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="loginForm.username" placeholder="请输入用户名" prefix="el-icon-user" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="loginForm.password" type="password" placeholder="请输入密码" prefix="el-icon-lock" />
        </el-form-item>
        <el-form-item label=" " class="login-btn">
          <el-button type="primary" @click="handleLogin" :loading="loading">登录</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/userStore'
import { ElMessage } from 'element-plus'

// 路由实例
const router = useRouter()
// 用户状态存储
const userStore = useUserStore()
// 表单引用（用于手动校验）
const loginFormRef = ref(null)
// 登录加载状态
const loading = ref(false)

// 登录表单数据
const loginForm = reactive({
  username: 'admin', // 默认填充管理员账号（方便测试）
  password: 'admin123' // 默认填充密码（与手册3初始化一致）
})

// 表单校验规则（符合Element Plus规范）
const loginRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度为3-20个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度为6-20个字符', trigger: 'blur' }
  ]
}

// 登录按钮点击事件
const handleLogin = async () => {
  // 手动触发表单校验
  const valid = await loginFormRef.value.validate()
  if (valid) {
    loading.value = true // 开始加载
    try {
      // 调用登录接口（手册7封装的user.js接口）
      await userStore.login(loginForm.username, loginForm.password)
      ElMessage.success('登录成功')
      // 登录成功后跳转首页
      router.push('/home')
    } catch (error) {
      ElMessage.error(error.message || '登录失败，请检查账号密码')
    } finally {
      loading.value = false // 结束加载
    }
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background-color: #f5f7fa;
}
.login-card {
  width: 400px;
  padding: 20px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}
.login-title {
  text-align: center;
  margin-bottom: 20px;
  color: #1989fa;
}
.login-btn {
  text-align: center;
}
.el-button--primary {
  width: 100%;
}
</style>
代码块结束

#### （三）首页实现（登录态展示+退出登录+基础布局）  
1. 首页组件（`frontend/src/views/HomeView.vue`）：  
代码块开始（vue）
<template>
  <el-container style="height: 100vh;">
    <!-- 顶部导航栏 -->
    <el-header class="header">
      <div class="header-left">MVP开发手册管理系统</div>
      <div class="header-right">
        <el-dropdown trigger="hover">
          <span class="user-info">
            <el-icon><User /></el-icon>
            {{ username }}
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item @click="handleLogout">
                <el-icon><Logout /></el-icon>
                退出登录
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </el-header>
    <!-- 主内容区 -->
    <el-main class="main">
      <div class="welcome">欢迎登录，当前角色：{{ isSuperuser ? '超级管理员' : '普通用户' }}</div>
      <div class="content-card">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">核心功能入口</div>
          </template>
          <el-row :gutter="20">
            <el-col :span="8">
              <el-card class="function-card" @click="goToDocList">
                <el-icon class="card-icon"><Document /></el-icon>
                <div class="card-name">开发手册列表</div>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card class="function-card" disabled>
                <el-icon class="card-icon"><Setting /></el-icon>
                <div class="card-name">系统设置</div>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card class="function-card" disabled>
                <el-icon class="card-icon"><UserFilled /></el-icon>
                <div class="card-name">用户管理</div>
              </el-card>
            </el-col>
          </el-row>
        </el-card>
      </div>
    </el-main>
  </el-container>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/userStore'
import { ElMessage } from 'element-plus'
import { User, Logout, Document, Setting, UserFilled } from '@element-plus/icons-vue'

// 路由实例
const router = useRouter()
// 用户状态存储
const userStore = useUserStore()
// 用户名（响应式，关联Pinia状态）
const username = ref('')
// 是否超级管理员
const isSuperuser = ref(false)

// 页面挂载时，获取用户信息
onMounted(() => {
  username.value = userStore.username
  isSuperuser.value = userStore.isSuperuser
  // 若未获取到用户信息，跳转登录页
  if (!username.value) {
    router.push('/login')
  }
})

// 退出登录
const handleLogout = async () => {
  try {
    await userStore.logout() // 调用退出接口（手册7封装）
    ElMessage.success('退出成功')
    router.push('/login') // 跳转登录页
  } catch (error) {
    ElMessage.error(error.message || '退出失败')
  }
}

// 跳转到开发手册列表页（后续手册10实现）
const goToDocList = () => {
  router.push('/manual-docs')
}
</script>

<style scoped>
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background-color: #1989fa;
  color: white;
  padding: 0 20px;
}
.header-left {
  font-size: 18px;
  font-weight: bold;
}
.user-info {
  display: flex;
  align-items: center;
  cursor: pointer;
}
.main {
  padding: 20px;
  background-color: #f5f7fa;
}
.welcome {
  font-size: 16px;
  margin-bottom: 20px;
  color: #333;
}
.content-card {
  margin-top: 20px;
}
.card-header {
  font-size: 16px;
  font-weight: bold;
}
.function-card {
  height: 150px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  cursor: pointer;
  transition: all 0.3s;
}
.function-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}
.card-icon {
  font-size: 30px;
  color: #1989fa;
  margin-bottom: 10px;
}
.card-name {
  font-size: 14px;
  color: #333;
}
</style>
代码块结束

#### （四）验证步骤（登录流闭环测试）  
1. 终端启动服务（适配zsh）：  
代码块开始（bash）
# 1. 进入前端项目目录
cd /Users/your-name/Projects/MVP项目根目录/frontend

# 2. 启动开发服务
npm run dev
# 预期输出：VITE v5.0.12 ready in 300 ms → 访问 http://localhost:8080
代码块结束

2. 功能验证流程：  
   | 验证目标       | 操作步骤                          | 预期结果                                  |  
   |----------------|-----------------------------------|-------------------------------------------|  
   | 路由守卫生效   | 直接访问 http://localhost:8080/home | 自动跳转至登录页，提示“请先登录” |  
   | 表单校验       | 登录页不输入账号/密码，点击“登录” | 显示校验提示（“请输入用户名”/“请输入密码”） |  
   | 登录成功       | 输入正确账号（admin）、密码（admin123），点击“登录” | 提示“登录成功”，跳转至首页，显示用户名“admin” |  
   | 登录失败       | 输入错误密码（如123456），点击“登录” | 提示“登录失败，请检查账号密码”，停留在登录页 |  
   | 退出登录       | 首页点击右上角用户名→“退出登录” | 提示“退出成功”，跳转至登录页，Token清除 |  
   | 首页功能入口   | 首页点击“开发手册列表” | 跳转至`/manual-docs`路径（后续手册10实现，当前显示路由匹配失败属正常） |  

#### （五）常见问题排查（登录页与首页相关）  
| 问题场景 | 解决方法 | 关联文档/章节 |  
|----------|----------|---------------|  
| 登录页表单校验不生效 | 1. 确认`el-form`绑定`ref="loginFormRef"`；2. 校验规则`prop`属性与表单`v-model`名称一致；3. 调用`validate()`时加`await` | 本手册章节（三）1 |  
| 登录后跳转首页404 | 1. 确认路由规则中`/home`路径正确；2. 首页组件导入路径无误（`@/views/HomeView.vue`）；3. 路由守卫`next()`调用正确 | 本手册章节（二）1 |  
| 首页不显示用户名 | 1. 确认登录接口返回`user`对象（含`username`字段）；2. Pinia的`login` action已赋值`this.username`；3. 首页`onMounted`钩子已获取`userStore.username` | 手册7章节（四）1、本手册章节（三）1 |  
| 退出登录后仍可访问首页 | 确认路由守卫`requireAuth`中正确判断`userStore.token`，且退出时已调用`removeToken()`清除本地存储 | 本手册章节（二）1、手册7章节（三）1 |  
| 登录按钮加载状态不显示 | 确认`loading`变量已绑定到按钮的`:loading`属性，且登录过程中`loading`设为`true` | 本手册章节（三）1 |  

### 四、沟通记录（按轮次1开始独立记录）  
| 轮次 | 开发者意图 | 执行反馈 | 调整说明 |  
|------|------------|----------|----------|  
| 1 | 按14本手册清单顺序，输出手册8《MVP前端开发手册（二）：登录页与首页》，实现登录流闭环 | 输出初始手册，包含路由守卫、登录页表单校验、首页登录态展示，代码适配Vue3组合式API | 无 |  
| 2 | 反馈手册未遵守沟通规范：1. 关联文档说明未前置；2. 要求审视规范条款 | 已按规范调整：1. 将“文档关联说明”移至前置说明后、核心内容前；2. 确认规范无漏洞，系执行疏忽 | 无 |  

### 五、后续依赖说明  
- 依赖本手册的后续手册：  
  1. 手册10《MVP前端开发手册（三）：开发手册列表页》：复用首页布局框架、路由守卫权限控制、登录态存储；  
  2. 手册12《MVP前端开发手册（四）：开发手册编辑页》：依赖路由权限校验，确保未登录无法访问编辑功能；  
  3. 所有前端功能页手册：均需通过本手册的路由守卫验证登录态，确保权限统一。  