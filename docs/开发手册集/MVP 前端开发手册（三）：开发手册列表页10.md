## 日期：2025-11-10  
## 标题：MVP前端开发手册（三）：开发手册列表页  
## 临时存放：开发者本地/版本控制工具（如Git）（仅作为开发指导，不上传服务器）  
## 关联主手册：《FastAPI项目开发环境配置指南（Mac）》  
## 适用范围：MVP前端开发手册列表页开发，含分类筛选、文档列表渲染、详情跳转、异步接口调用  
## 核心目标：实现分类下拉筛选、文档列表展示（标题、分类、创建人、时间）、点击跳转详情页，适配后端手册9的文档接口，支撑前端文档浏览核心流程。  

### 一、前置说明  
1. 本手册严格遵循《AI学习对齐项目架构及代码风格开发手册》（手册1）和《开发文档迭代沟通规范（通用版）》，代码块完整无省略、沟通记录逐轮独立；  
2. 核心依据：《MVP关键信息逐项确认速查表》前端文档管理需求，适配Vue3组合式API、Element Plus组件、Axios异步请求（手册7封装）；  
3. 前置条件：  
   - 已完成手册7（前端基础封装）：Axios拦截器、Pinia状态管理、路由配置就绪；  
   - 已完成手册8（登录页与首页）：登录态管理、路由守卫生效，可获取有效Token；  
   - 已完成手册9（后端文档接口）：`/api/v1/manual-docs`（列表查询）、`/api/v1/manual-docs/types`（分类列表）接口就绪；  
4. 核心关联：列表页调用后端分类接口获取筛选选项，调用文档列表接口获取数据，点击文档跳转至详情页（后续手册扩展）。  

### 二、文档关联说明（统一前置）  
| 关联类型       | 关联文档名称 | 作用 | 使用逻辑 |  
|----------------|--------------|------|----------|  
| 依赖手册       | 《MVP前端开发手册（一）：项目初始化与Axios封装》（手册7） | 提供Axios异步请求、Pinia状态管理、路由基础 | 复用`api/manualDocs.js`接口调用、`stores/manualStore.js`状态存储 |  
| 依赖手册       | 《MVP前端开发手册（二）：登录页与首页》（手册8） | 提供登录态Token、路由守卫 | 列表页需登录才能访问，Token自动携带在请求头 |  
| 依赖手册       | 《MVP后端开发手册（三）：文档创建与详情接口》（手册9） | 提供分类列表接口、文档列表接口 | 前端调用`/api/v1/manual-docs/types`获取筛选分类，调用`/api/v1/manual-docs`获取文档列表 |  
| 后续依赖手册   | 手册12《MVP前端开发手册（四）：开发手册编辑页》 | 提供文档创建/编辑入口 | 列表页新增“创建文档”按钮，跳转至编辑页 |  

### 三、核心内容  
#### （一）路由配置（新增列表页路由，`frontend/src/router/index.js`）  
代码块开始（javascript）
import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/userStore'
import { ElMessage } from 'element-plus'

// 已导入组件：LoginView、HomeView（手册8实现）
const LoginView = () => import('@/views/LoginView.vue')
const HomeView = () => import('@/views/HomeView.vue')
// 新增：导入列表页组件
const ManualDocListView = () => import('@/views/ManualDocListView.vue')

// 路由守卫（复用手册8逻辑）
const requireAuth = (to, from, next) => {
  const userStore = useUserStore()
  if (userStore.token) {
    next()
  } else {
    ElMessage.warning('请先登录')
    next('/login')
  }
}

// 路由规则：新增列表页路由
const routes = [
  {
    path: '/',
    redirect: '/home'
  },
  {
    path: '/login',
    name: 'Login',
    component: LoginView,
    meta: { requiresAuth: false }
  },
  {
    path: '/home',
    name: 'Home',
    component: HomeView,
    meta: { requiresAuth: true }
  },
  // 新增：开发手册列表页路由
  {
    path: '/manual-docs',
    name: 'ManualDocList',
    component: ManualDocListView,
    meta: { requiresAuth: true, title: '开发手册列表' } // 需登录，设置页面标题
  }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

// 全局路由守卫（复用手册8逻辑）
router.beforeEach((to, from, next) => {
  if (to.meta.title) {
    document.title = to.meta.title // 设置页面标题
  }
  if (to.meta.requiresAuth) {
    requireAuth(to, from, next)
  } else {
    next()
  }
})

export default router
代码块结束  

#### （二）API封装（新增文档列表/分类接口，`frontend/src/api/manualDocs.js`）  
代码块开始（javascript）
import request from './index' // 复用手册7封装的Axios实例

/**
 * 获取文档分类列表（用于筛选）
 * @returns {Promise} 分类列表数据（[{item_code: 'logs', item_name: '开发日志'}, ...]）
 */
export const getManualDocTypes = () => {
  return request({
    url: '/api/v1/manual-docs/types',
    method: 'GET'
  })
}

/**
 * 获取文档列表（支持分类筛选）
 * @param {Object} params - 筛选参数
 * @param {string} [params.type] - 分类编码（可选，如logs/plans/bugs/guides）
 * @param {number} [params.page=1] - 页码
 * @param {number} [params.size=10] - 每页条数
 * @returns {Promise} 文档列表分页数据
 */
export const getManualDocList = (params = {}) => {
  return request({
    url: '/api/v1/manual-docs',
    method: 'GET',
    params: {
      page: 1,
      size: 10,
      ...params
    }
  })
}

/**
 * 获取文档详情（后续详情页使用，提前封装）
 * @param {string} docId - 文档ID
 * @returns {Promise} 文档详情数据
 */
export const getManualDocDetail = (docId) => {
  return request({
    url: `/api/v1/manual-docs/${docId}`,
    method: 'GET'
  })
}
代码块结束  

#### （三）Pinia状态管理（新增文档列表状态，`frontend/src/stores/manualStore.js`）  
代码块开始（javascript）
import { defineStore } from 'pinia'
import { getManualDocTypes, getManualDocList } from '@/api/manualDocs'

export const useManualStore = defineStore('manual', {
  state: () => ({
    // 分类列表（筛选选项）
    typeList: [],
    // 文档列表数据
    docList: [],
    // 分页信息
    pagination: {
      page: 1,
      size: 10,
      total: 0
    },
    // 筛选条件
    filterParams: {
      type: '' // 分类编码（默认空，即全部）
    },
    // 加载状态
    loading: false
  }),
  actions: {
    /**
     * 异步获取分类列表
     */
    async fetchTypeList() {
      try {
        this.loading = true
        const res = await getManualDocTypes()
        if (res.success) {
          this.typeList = res.data || []
        }
      } catch (error) {
        console.error('获取分类列表失败：', error)
      } finally {
        this.loading = false
      }
    },
    /**
     * 异步获取文档列表（支持筛选、分页）
     * @param {boolean} isReset - 是否重置页码（切换筛选条件时使用）
     */
    async fetchDocList(isReset = false) {
      if (isReset) {
        this.pagination.page = 1 // 切换筛选条件，重置为第1页
      }
      try {
        this.loading = true
        const res = await getManualDocList({
          ...this.filterParams,
          page: this.pagination.page,
          size: this.pagination.size
        })
        if (res.success) {
          this.docList = res.data.items || [] // 列表数据
          this.pagination.total = res.data.total || 0 // 总条数
        }
      } catch (error) {
        console.error('获取文档列表失败：', error)
      } finally {
        this.loading = false
      }
    },
    /**
     * 更新筛选条件并重新获取列表
     * @param {Object} params - 新的筛选参数
     */
    updateFilterParams(params) {
      this.filterParams = { ...this.filterParams, ...params }
      this.fetchDocList(true) // 重置页码并刷新列表
    },
    /**
     * 切换页码
     * @param {number} page - 目标页码
     */
    changePage(page) {
      this.pagination.page = page
      this.fetchDocList()
    },
    /**
     * 切换每页条数
     * @param {number} size - 每页条数
     */
    changeSize(size) {
      this.pagination.size = size
      this.fetchDocList(true) // 切换条数，重置页码
    }
  }
})
代码块结束  

#### （四）列表页组件实现（`frontend/src/views/ManualDocListView.vue`）  
代码块开始（vue）
<template>
  <div class="manual-doc-list-container">
    <!-- 页面标题与操作区 -->
    <div class="page-header">
      <h2 class="page-title">开发手册列表</h2>
      <el-button type="primary" @click="goToCreateDoc">
        <el-icon><Plus /></el-icon>
        新增文档
      </el-button>
    </div>

    <!-- 筛选区 -->
    <el-card class="filter-card">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-form-item label="文档分类" label-width="80px">
            <el-select
              v-model="filterType"
              placeholder="请选择分类（全部）"
              @change="handleTypeChange"
            >
              <el-option label="全部" value=""></el-option>
              <el-option
                v-for="type in typeList"
                :key="type.item_code"
                :label="type.item_name"
                :value="type.item_code"
              ></el-option>
            </el-select>
          </el-form-item>
        </el-col>
      </el-row>
    </el-card>

    <!-- 列表区 -->
    <el-card class="list-card">
      <el-table
        v-loading="loading"
        :data="docList"
        border
        stripe
        :header-cell-style="{ background: '#f5f7fa' }"
        @row-click="goToDocDetail"
        style="width: 100%"
      >
        <el-table-column
          label="文档标题"
          prop="filename"
          align="left"
          width="300"
        >
          <template #default="scope">
            <span class="doc-title">{{ scope.row.filename }}</span>
          </template>
        </el-table-column>
        <el-table-column
          label="文档分类"
          prop="type_name"
          align="center"
          width="120"
        ></el-table-column>
        <el-table-column
          label="创建人"
          prop="created_by"
          align="center"
          width="120"
        ></el-table-column>
        <el-table-column
          label="创建时间"
          prop="created_at"
          align="center"
          width="200"
        >
          <template #default="scope">
            {{ formatDate(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" align="center" width="120">
          <template #default="scope">
            <el-button
              type="text"
              @click.stop="goToDocDetail(scope.row)"
            >
              查看
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页控件 -->
      <div class="pagination-container">
        <el-pagination
          @size-change="handleSizeChange"
          @current-change="handlePageChange"
          :current-page="pagination.page"
          :page-sizes="[10, 20, 50]"
          :page-size="pagination.size"
          layout="total, sizes, prev, pager, next, jumper"
          :total="pagination.total"
        ></el-pagination>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useManualStore } from '@/stores/manualStore'
import { Plus } from '@element-plus/icons-vue'
import { formatDate } from '@/utils/dateUtil' // 日期格式化工具（下文补充）

// 路由实例
const router = useRouter()
// Pinia状态
const manualStore = useManualStore()

// 筛选条件：分类编码（双向绑定）
const filterType = computed({
  get() {
    return manualStore.filterParams.type
  },
  set(val) {
    manualStore.filterParams.type = val
  }
})

// 派生状态（从Pinia获取）
const typeList = computed(() => manualStore.typeList)
const docList = computed(() => manualStore.docList)
const pagination = computed(() => manualStore.pagination)
const loading = computed(() => manualStore.loading)

// 页面挂载时初始化数据
onMounted(() => {
  // 1. 获取分类列表（筛选选项）
  manualStore.fetchTypeList()
  // 2. 获取默认文档列表（全部分类）
  manualStore.fetchDocList()
})

/**
 * 分类筛选变更
 */
const handleTypeChange = () => {
  manualStore.updateFilterParams({ type: filterType.value })
}

/**
 * 切换每页条数
 * @param {number} size - 每页条数
 */
const handleSizeChange = (size) => {
  manualStore.changeSize(size)
}

/**
 * 切换页码
 * @param {number} page - 目标页码
 */
const handlePageChange = (page) => {
  manualStore.changePage(page)
}

/**
 * 跳转至文档详情页（后续实现，暂跳转至空路由）
 * @param {Object} doc - 文档数据
 */
const goToDocDetail = (doc) => {
  router.push({
    name: 'ManualDocDetail', // 后续新增详情页路由
    params: { docId: doc.id }
  })
}

/**
 * 跳转至新增文档页（后续手册12实现）
 */
const goToCreateDoc = () => {
  router.push('/manual-docs/create')
}
</script>

<style scoped>
.manual-doc-list-container {
  padding: 20px;
  background-color: #f5f7fa;
  min-height: 100vh;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-title {
  font-size: 18px;
  color: #1989fa;
  margin: 0;
}

.filter-card {
  margin-bottom: 20px;
  padding: 15px;
}

.list-card {
  padding: 0;
}

.el-table {
  margin-bottom: 15px;
}

.doc-title {
  cursor: pointer;
  transition: color 0.3s;
}

.doc-title:hover {
  color: #1989fa;
}

.pagination-container {
  text-align: right;
  padding: 15px;
  border-top: 1px solid #ebeef5;
}
</style>
代码块结束  

#### （五）工具函数补充（日期格式化，`frontend/src/utils/dateUtil.js`）  
代码块开始（javascript）
/**
 * 格式化日期（ISO格式转本地字符串）
 * @param {string} dateStr - ISO格式日期字符串（如2025-11-10T08:00:00Z）
 * @param {string} format - 格式化模板（默认：YYYY-MM-DD HH:mm:ss）
 * @returns {string} 格式化后的日期字符串
 */
export const formatDate = (dateStr, format = 'YYYY-MM-DD HH:mm:ss') => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  if (isNaN(date.getTime())) return ''

  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hour = String(date.getHours()).padStart(2, '0')
  const minute = String(date.getMinutes()).padStart(2, '0')
  const second = String(date.getSeconds()).padStart(2, '0')

  return format
    .replace('YYYY', year)
    .replace('MM', month)
    .replace('DD', day)
    .replace('HH', hour)
    .replace('mm', minute)
    .replace('ss', second)
}
代码块结束  

#### （六）验证步骤（列表页功能测试）  
代码块开始（bash）
# 1. 启动前端开发服务（适配zsh）
cd /Users/your-name/Projects/MVP项目根目录/frontend
npm run dev
# 预期输出：VITE v5.0.12 ready in 300 ms → 访问 http://localhost:8080

# 2. 功能验证流程（需先登录）
# 步骤1：访问登录页 → 输入admin/admin123 → 登录成功 → 跳转首页
# 步骤2：首页点击“开发手册列表” → 跳转至 http://localhost:8080/manual-docs
代码块结束  

| 验证目标       | 操作步骤                          | 预期结果                                  |  
|----------------|-----------------------------------|-------------------------------------------|  
| 分类筛选加载   | 列表页加载完成后，查看分类下拉框 | 显示“全部”+后端返回的分类（开发日志/待办计划/BUG记录/指南） |  
| 列表数据加载   | 默认筛选（全部分类） | 表格显示文档列表，包含标题、分类、创建人、时间 |  
| 分类筛选功能   | 下拉框选择“开发日志” → 点击筛选 | 表格仅显示分类为“开发日志”的文档 |  
| 分页功能       | 点击页码2 / 切换每页条数为20 | 列表数据更新为对应页码/条数的内容 |  
| 查看详情跳转   | 点击表格中“文档标题”或“查看”按钮 | 跳转至详情页路径（`/manual-docs/xxx`），后续手册实现详情页内容 |  
| 新增文档跳转   | 点击“新增文档”按钮 | 跳转至新增文档路径（`/manual-docs/create`），后续手册12实现 |  

#### （七）常见问题排查（列表页相关）  
| 问题场景 | 解决方法 | 关联章节 |  
|----------|----------|----------|  
| 分类下拉框无数据 | 1. 检查后端`/api/v1/manual-docs/types`接口是否正常返回数据；2. 查看浏览器Network面板，确认请求是否携带Token；3. 检查Pinia的`fetchTypeList`方法是否调用成功 | 本手册章节（三）3、章节（三）2 |  
| 列表无数据（后端有文档） | 1. 检查筛选参数`type`是否为空（默认全部）；2. 确认后端接口`/api/v1/manual-docs`返回`items`字段有数据；3. 查看Pinia的`docList`是否被正确赋值 | 本手册章节（三）3、章节（三）2 |  
| 分页控件不显示总条数 | 1. 确认后端接口返回`total`字段（总条数）；2. 检查Pinia的`pagination.total`是否正确接收值 | 本手册章节（三）3、章节（三）2 |  
| 点击查看无跳转 | 1. 确认路由已注册`ManualDocDetail`（后续补充）；2. 检查`goToDocDetail`方法中`router.push`的参数是否正确 | 本手册章节（三）1、章节（三）4 |  

### 四、沟通记录（按轮次1开始独立记录）  
| 轮次 | 开发者意图 | 执行反馈 | 调整说明 |  
|------|------------|----------|----------|  
| 1 | 按14本手册清单顺序，输出手册10《MVP前端开发手册（三）：开发手册列表页》，要求基于手册7/8/9，实现分类筛选、列表展示、跳转功能 | 输出完整手册，包含路由配置、API封装、Pinia状态、组件实现，代码无省略，严格遵循前端分层架构与沟通规范 | 无 |  

### 五、后续依赖说明  
- 依赖手册：  
  1. 《MVP前端开发手册（一）：项目初始化与Axios封装》（手册7）：Axios+Pinia基础；  
  2. 《MVP前端开发手册（二）：登录页与首页》（手册8）：登录态+路由守卫；  
  3. 《MVP后端开发手册（三）：文档创建与详情接口》（手册9）：后端接口依赖；  
- 后续依赖本手册的手册：  
  1. 手册12《MVP前端开发手册（四）：开发手册编辑页》：复用列表页路由跳转逻辑；  
  2. 手册13《MVP前端开发手册（五）：开发手册详情页》：复用列表页的`getManualDocDetail`接口封装。  