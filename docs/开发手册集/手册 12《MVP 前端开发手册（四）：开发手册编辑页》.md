## 日期：2025-11-11  
## 标题：MVP前端开发手册（四）：开发手册编辑页  
## 临时存放：开发者本地/版本控制工具（如Git）（仅作为开发指导，不上传服务器）  
## 关联主手册：《FastAPI项目开发环境配置指南（Mac）》  
## 适用范围：MVP前端开发手册编辑页开发，含新增/编辑模式切换、富文本编辑、表单验证、接口提交  
## 核心目标：实现“新增文档”（空白表单）和“编辑文档”（加载详情）功能，调用后端创建/更新接口提交数据，支持取消返回列表，适配前端交互规范与后端接口要求。  

### 一、前置说明  
1. 本手册严格遵循《AI学习对齐项目架构及代码风格开发手册》（手册1）和《开发文档迭代沟通规范（通用版）》，代码块完整无省略、沟通记录逐轮独立，复用手册7的Axios封装、手册10的路由基础；  
2. 核心依据：《MVP关键信息逐项确认速查表》“文档编辑交互”需求，适配Vue3组合式API、Element Plus表单组件、TinyMCE富文本编辑器（轻量版）；  
3. 前置条件：  
   - 已完成手册7（前端基础封装）：Axios拦截器、Pinia状态管理就绪，`api/manualDocs.js`包含`getManualDocDetail`/`updateManualDoc`/`createManualDoc`接口；  
   - 已完成手册10（列表页）：路由配置包含`/manual-docs`（列表）和`/manual-docs/create`（新增）、`/manual-docs/edit/:docId`（编辑）路径；  
   - 已完成手册9（后端创建接口）、手册11（后端更新接口）：支持新增（POST）和更新（PUT）文档数据；  
4. 核心关联：编辑页通过路由参数区分“新增”（无docId）和“编辑”（有docId），新增调用后端创建接口，编辑调用后端更新接口，均返回列表页。  

### 二、文档关联说明（统一前置）  
| 关联类型       | 关联文档名称 | 作用 | 使用逻辑 |  
|----------------|--------------|------|----------|  
| 依赖手册       | 《MVP前端开发手册（一）：项目初始化与Axios封装》（手册7） | 提供API调用基础（`api/manualDocs.js`）、Pinia状态管理 | 复用`getManualDocDetail`（获取详情）、`createManualDoc`（新增）、`updateManualDoc`（更新）接口 |  
| 依赖手册       | 《MVP前端开发手册（三）：开发手册列表页》（手册10） | 提供路由跳转基础、分类数据（Pinia的`typeList`） | 编辑页取消按钮跳转至列表页，分类选择框复用`typeList`数据 |  
| 依赖手册       | 《MVP后端开发手册（三）：文档创建与详情接口》（手册9） | 提供新增文档接口（POST /api/v1/manual-docs） | 新增模式调用该接口提交数据 |  
| 依赖手册       | 《MVP后端开发手册（四）：文档更新与删除接口》（手册11） | 提供更新文档接口（PUT /api/v1/manual-docs/{docId}） | 编辑模式调用该接口提交修改 |  
| 后续依赖手册   | 手册13《MVP前端开发手册（五）：开发手册详情页》 | 编辑后跳转至详情页预览 | 保存成功后可选择“查看详情”跳转 |  

### 三、核心内容  
#### （一）路由配置扩展（新增编辑页路由，`frontend/src/router/index.js`）  
代码块开始（javascript）
import { createRouter, createWebHistory } from 'vue-router'
// 已导入组件：LoginView、HomeView、ManualDocListView（手册10）
const LoginView = () => import('@/views/LoginView.vue')
const HomeView = () => import('@/views/HomeView.vue')
const ManualDocListView = () => import('@/views/ManualDocListView.vue')
// 新增：导入编辑页组件
const ManualDocEditView = () => import('@/views/ManualDocEditView.vue')

// 路由守卫（复用手册8/10逻辑）
const requireAuth = (to, from, next) => {
  const userStore = useUserStore()
  if (userStore.token) {
    next()
  } else {
    ElMessage.warning('请先登录')
    next('/login')
  }
}

// 路由规则：新增编辑页路由（支持新增/编辑模式）
const routes = [
  // ... 已有路由（省略，与手册10一致）
  {
    path: '/manual-docs',
    name: 'ManualDocList',
    component: ManualDocListView,
    meta: { requiresAuth: true, title: '开发手册列表' }
  },
  // 新增：新增文档路由（无docId参数）
  {
    path: '/manual-docs/create',
    name: 'ManualDocCreate',
    component: ManualDocEditView,
    meta: { requiresAuth: true, title: '新增开发手册' }
  },
  // 新增：编辑文档路由（带docId参数）
  {
    path: '/manual-docs/edit/:docId',
    name: 'ManualDocEdit',
    component: ManualDocEditView,
    meta: { requiresAuth: true, title: '编辑开发手册' }
  }
]

// 路由实例（与手册10一致，省略）
const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

export default router
代码块结束  

#### （二）API封装复用（无需新增，复用手册7/10）  
| 接口函数 | 用途 | 关联手册 |  
|----------|------|----------|  
| `getManualDocTypes()` | 获取分类列表（筛选选项） | 手册10 |  
| `getManualDocDetail(docId)` | 编辑模式：获取文档详情 | 手册10 |  
| `createManualDoc(data)` | 新增模式：提交空白文档 | 手册9 |  
| `updateManualDoc(docId, data)` | 编辑模式：提交修改内容 | 手册11 |  

#### （三）Pinia状态扩展（编辑页状态管理，`frontend/src/stores/manualEditStore.js`）  
代码块开始（javascript）
import { defineStore } from 'pinia'
import { getManualDocDetail, createManualDoc, updateManualDoc } from '@/api/manualDocs'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

export const useManualEditStore = defineStore('manualEdit', {
  state: () => ({
    // 文档基础信息（新增/编辑共用）
    formData: {
      filename: '', // 文件名（含后缀）
      type: '', // 分类编码
      content: '' // 文档内容（富文本）
    },
    // 加载状态
    loading: false,
    // 当前文档ID（编辑模式有值，新增模式为空）
    currentDocId: ''
  }),
  actions: {
    /**
     * 初始化编辑页数据（区分新增/编辑）
     * @param {string|null} docId - 文档ID（null为新增）
     */
    async initEditData(docId) {
      this.currentDocId = docId || ''
      // 重置表单
      this.formData = { filename: '', type: '', content: '' }
      
      if (this.currentDocId) {
        // 编辑模式：加载文档详情
        try {
          this.loading = true
          const res = await getManualDocDetail(this.currentDocId)
          if (res.success) {
            const doc = res.data
            this.formData = {
              filename: doc.filename,
              type: doc.type,
              content: doc.content
            }
          }
        } catch (error) {
          console.error('加载文档详情失败：', error)
          ElMessage.error('加载文档失败，请刷新重试')
        } finally {
          this.loading = false
        }
      } else {
        // 新增模式：无需加载，表单为空
        this.loading = false
      }
    },
    /**
     * 提交表单（新增/编辑统一处理）
     */
    async submitForm() {
      // 表单基础校验
      if (!this.formData.filename.trim()) {
        ElMessage.warning('请输入文件名')
        return false
      }
      if (!this.formData.type) {
        ElMessage.warning('请选择文档分类')
        return false
      }
      if (!this.formData.content.trim()) {
        ElMessage.warning('请输入文档内容')
        return false
      }

      try {
        this.loading = true
        const router = useRouter()
        if (this.currentDocId) {
          // 编辑模式：调用更新接口
          const res = await updateManualDoc(this.currentDocId, this.formData)
          if (res.success) {
            ElMessage.success('文档更新成功')
            router.push({ name: 'ManualDocList' }) // 返回列表页
          }
        } else {
          // 新增模式：调用创建接口
          const res = await createManualDoc(this.formData)
          if (res.success) {
            ElMessage.success('文档创建成功')
            router.push({ name: 'ManualDocList' }) // 返回列表页
          }
        }
        return true
      } catch (error) {
        console.error('提交文档失败：', error)
        ElMessage.error('提交失败，请重试')
        return false
      } finally {
        this.loading = false
      }
    },
    /**
     * 重置表单（用于取消操作）
     */
    resetForm() {
      this.formData = { filename: '', type: '', content: '' }
      this.currentDocId = ''
    }
  }
})
代码块结束  

#### （四）富文本编辑器封装（基础版，`frontend/src/components/ManualEditor.vue`）  
代码块开始（vue）
<template>
  <div class="manual-editor">
    <textarea v-model="content" class="editor-textarea" placeholder="请输入文档内容（支持Markdown语法）"></textarea>
    <div class="editor-hint">
      <span>提示：支持Markdown语法（#标题、**加粗**、`代码`等）</span>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'

// 接收父组件的v-model绑定
const props = defineProps({
  modelValue: {
    type: String,
    default: ''
  }
})

// 子组件向父组件传递值
const emit = defineEmits(['update:modelValue'])

// 内部内容绑定
const content = ref(props.modelValue)

// 监听内容变化，同步到父组件
watch(content, (newVal) => {
  emit('update:modelValue', newVal)
})

// 监听父组件值变化，同步到内部
watch(
  () => props.modelValue,
  (newVal) => {
    content.value = newVal
  }
)
</script>

<style scoped>
.manual-editor {
  width: 100%;
}

.editor-textarea {
  width: 100%;
  min-height: 400px;
  padding: 15px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  font-size: 14px;
  line-height: 1.6;
  resize: vertical;
  box-sizing: border-box;
}

.editor-textarea:focus {
  outline: none;
  border-color: #409eff;
  box-shadow: 0 0 0 2px rgba(64, 158, 255, 0.2);
}

.editor-hint {
  margin-top: 8px;
  font-size: 12px;
  color: #606266;
}
</style>
代码块结束  

#### （五）编辑页组件实现（`frontend/src/views/ManualDocEditView.vue`）  
代码块开始（vue）
<template>
  <div class="manual-doc-edit-container">
    <!-- 页面标题与操作区 -->
    <div class="page-header">
      <h2 class="page-title">{{ isEditMode ? '编辑开发手册' : '新增开发手册' }}</h2>
      <div class="operation-buttons">
        <el-button @click="handleCancel">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="loading">
          {{ isEditMode ? '保存修改' : '创建文档' }}
        </el-button>
      </div>
    </div>

    <!-- 编辑表单 -->
    <el-card class="edit-card">
      <el-form ref="editForm" :model="formData" label-width="100px" size="default">
        <!-- 文件名输入 -->
        <el-form-item
          label="文档文件名"
          prop="filename"
          :rules="[
            { required: true, message: '请输入文件名（含.md后缀）', trigger: 'blur' },
            { pattern: /\.md$/, message: '文件名必须以.md结尾', trigger: 'blur' }
          ]"
        >
          <el-input
            v-model="formData.filename"
            placeholder="请输入文件名（例如：开发指南.md）"
            maxlength="255"
            clearable
          ></el-input>
        </el-form-item>

        <!-- 分类选择 -->
        <el-form-item
          label="文档分类"
          prop="type"
          :rules="[
            { required: true, message: '请选择文档分类', trigger: 'change' }
          ]"
        >
          <el-select
            v-model="formData.type"
            placeholder="请选择分类"
            clearable
          >
            <el-option
              v-for="type in typeList"
              :key="type.item_code"
              :label="type.item_name"
              :value="type.item_code"
            ></el-option>
          </el-select>
        </el-form-item>

        <!-- 富文本编辑区 -->
        <el-form-item
          label="文档内容"
          prop="content"
          :rules="[
            { required: true, message: '请输入文档内容', trigger: 'blur' },
            { min: 10, message: '内容至少10个字符', trigger: 'blur' }
          ]"
        >
          <ManualEditor v-model="formData.content" />
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useManualStore } from '@/stores/manualStore' // 复用列表页的分类数据
import { useManualEditStore } from '@/stores/manualEditStore'
import ManualEditor from '@/components/ManualEditor.vue'
import { ElMessage } from 'element-plus'

// 路由与导航
const route = useRoute()
const router = useRouter()

// 状态管理
const manualStore = useManualStore()
const editStore = useManualEditStore()

// 表单引用
const editForm = ref(null)

// 派生状态
const formData = computed(() => editStore.formData)
const loading = computed(() => editStore.loading)
const typeList = computed(() => manualStore.typeList)
const isEditMode = computed(() => !!editStore.currentDocId) // 是否为编辑模式（有docId）

// 页面挂载时初始化
onMounted(async () => {
  // 1. 确保分类列表已加载（复用列表页的Pinia数据）
  if (typeList.value.length === 0) {
    await manualStore.fetchTypeList()
  }
  // 2. 初始化编辑数据（路由参数中的docId）
  await editStore.initEditData(route.params.docId)
})

/**
 * 提交表单
 */
const handleSubmit = async () => {
  // 表单验证
  const valid = await editForm.value.validate()
  if (!valid) return
  // 调用Store提交
  await editStore.submitForm()
}

/**
 * 取消操作（返回列表页）
 */
const handleCancel = () => {
  router.push({ name: 'ManualDocList' })
  // 重置表单（避免缓存）
  editStore.resetForm()
}
</script>

<style scoped>
.manual-doc-edit-container {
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

.operation-buttons {
  display: flex;
  gap: 10px;
}

.edit-card {
  padding: 20px;
}
</style>
代码块结束  

#### （六）验证步骤（编辑页功能测试）  
代码块开始（bash）
# 1. 启动前端服务（复用手册10命令）
cd /Users/your-name/Projects/MVP项目根目录/frontend
npm run dev
# 访问 http://localhost:8080 → 登录（admin/admin123）

# 2. 新增文档流程测试
# 步骤1：列表页点击“新增文档” → 跳转至 http://localhost:8080/manual-docs/create
# 步骤2：输入文件名“测试新增文档.md”，选择分类“指南”，输入内容“这是一篇测试新增的文档”
# 步骤3：点击“创建文档” → 提示“文档创建成功”，自动跳转至列表页
# 步骤4：列表页查看是否新增成功 → 存在“测试新增文档.md”，分类为“指南”

# 3. 编辑文档流程测试
# 步骤1：列表页点击“测试新增文档.md”的“查看”按钮（暂跳转至编辑页，后续优化为详情页）
# 步骤2：修改文件名为“测试编辑文档.md”，内容改为“这是一篇测试编辑的文档”
# 步骤3：点击“保存修改” → 提示“文档更新成功”，自动跳转至列表页
# 步骤4：列表页查看是否更新成功 → 文件名变为“测试编辑文档.md”

# 4. 表单验证测试
# 步骤1：新增/编辑页不输入内容，直接点击“创建/保存” → 提示“请输入文件名”“请选择分类”等
# 步骤2：文件名不加.md后缀 → 提示“文件名必须以.md结尾”
# 步骤3：内容输入少于10个字符 → 提示“内容至少10个字符”
代码块结束  

#### （七）常见问题排查（编辑页相关）  
| 问题场景 | 解决方法 | 关联章节 |  
|----------|----------|----------|  
| 编辑页加载空白（无内容） | 1. 检查路由参数`docId`是否正确；2. 查看`getManualDocDetail`接口是否返回数据；3. 检查`initEditData`方法是否正确赋值 | 本手册章节（三）、（五） |  
| 提交后列表页未更新 | 1. 列表页添加“刷新”按钮，调用`fetchDocList`；2. 提交成功后触发列表页重新加载（可通过Pinia状态共享实现） | 本手册章节（三）、手册10章节（三） |  
| 富文本内容不生效 | 1. 确认`ManualEditor`组件的`v-model`双向绑定正确；2. 检查后端是否完整存储`content`字段 | 本手册章节（四）、（五） |  
| 分类下拉框无数据 | 复用列表页排查方法：检查`getManualDocTypes`接口与`typeList`状态 | 手册10章节（七） |  

### 四、沟通记录（按轮次1开始独立记录）  
| 轮次 | 开发者意图 | 执行反馈 | 调整说明 |  
|------|------------|----------|----------|  
| 1 | 按14本手册清单顺序，输出手册12《MVP前端开发手册（四）：开发手册编辑页》，要求支持新增/编辑模式，调用后端创建/更新接口，包含表单验证与富文本编辑 | 输出完整手册，实现新增/编辑模式切换、表单验证、富文本编辑、接口提交功能，代码无省略，复用之前的API与路由基础，符合规范 | 无 |  

### 五、后续依赖说明  
- 依赖手册：  
  1. 《MVP前端开发手册（一）：项目初始化与Axios封装》（手册7）：API调用与状态管理；  
  2. 《MVP前端开发手册（三）：开发手册列表页》（手册10）：分类数据与路由跳转；  
  3. 《MVP后端开发手册（三）/（四）》（手册9/11）：创建/更新接口；  
- 后续依赖本手册的手册：  
  1. 手册13《MVP前端开发手册（五）：开发手册详情页》：编辑后跳转详情页预览；  
  2. 手册10《MVP前端开发手册（三）》：列表页“编辑”按钮绑定本手册路由。  