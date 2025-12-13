# ==============================================================================
# 项目文档模板生成工具（最终稳定版 v1.2）
# 功能：生成开发日志/BUG记录/代办计划/发布说明模板 + 清理/帮助功能
# 避坑点：
#   1. 中文文件名使用英文符号 []/_/-，避免兼容性问题。
#   2. bash 变量用 $$ 转义，且必须加大括号 ${VAR}。
#   3. 强制 UTF-8 编码，确保子进程环境正确。
#   4. 命令行用纯 Tab 缩进。
#   5. **不在 bash -c '...' 内部使用 # 注释**，注释写在外部。
# ==============================================================================
.PHONY: help docs-devlog docs-bug docs-todo docs-release clean-docs  # 新增 docs-release 目标

# --- 全局配置（仅新增发布说明模板路径，复用开发日志目录）---
DEVLOG_TPL := docs/template/devlog_template.md
BUG_TPL    := docs/template/bug_template.md
TODO_TPL   := docs/template/todo_template.md
RELEASE_TPL := docs/template/release_notes_template.md

DEVLOG_DIR := docs/devlog
BUG_DIR    := docs/bugs
TODO_DIR   := docs/todo

export LC_ALL=zh_CN.UTF-8
export LANG=zh_CN.UTF-8

help:
	@echo "==================== 文档模板工具（v1.2） ===================="
	@echo "使用命令（需在 backend 目录执行）："
	@echo "  make help          → 显示此帮助信息"
	@echo "  make docs-devlog   → 生成开发日志模板"
	@echo "  make docs-bug      → 生成BUG记录模板"
	@echo "  make docs-todo     → 生成代办计划模板"
	@echo "  make docs-release  → 生成发布说明模板（临时存 docs/devlog/）"
	@echo "  make clean-docs    → 清理未填写的空模板"
	@echo "-------------------------------------------------------------"
	@echo "避坑提示：1. 文件名仅支持英文符号 []/_/-；2. 输入内容不能为空；3. 确保终端是 zsh"
	@echo "=============================================================="

# --- 生成开发日志模板（原有逻辑，无修改）---
docs-devlog:
	# 逻辑：获取日期 -> 读取模块名 -> 校验 -> 创建目录 -> 拼接文件名 -> 复制模板
	bash -c ' \
		DATE=$$(date +%Y%m%d); \
		read -p "请输入模块名（如：数据库、用户认证）：" MODULE; \
		if [ -z "$$MODULE" ]; then echo "❌ 模块名不能为空！"; exit 1; fi; \
		mkdir -p $(DEVLOG_DIR); \
		FILENAME="[$${MODULE}]_devlog_$${DATE}.md"; \
		TARGET="$(DEVLOG_DIR)/$${FILENAME}"; \
		cp -p $(DEVLOG_TPL) "$${TARGET}"; \
		echo "✅ 开发日志模板已生成：$${TARGET}"; \
	'

# --- 生成 BUG 记录模板（原有逻辑，无修改）---
docs-bug:
	# 逻辑：获取日期 -> 读取BUG标题 -> 校验 -> 创建目录 -> 拼接文件名 -> 复制模板
	bash -c ' \
		DATE=$$(date +%Y%m%d); \
		read -p "请输入BUG标题（如：脚本缩进错误）：" TITLE; \
		if [ -z "$$TITLE" ]; then echo "❌ BUG标题不能为空！"; exit 1; fi; \
		mkdir -p $(BUG_DIR); \
		FILENAME="[$${TITLE}]_bug_$${DATE}.md"; \
		TARGET="$(BUG_DIR)/$${FILENAME}"; \
		cp -p $(BUG_TPL) "$${TARGET}"; \
		echo "✅ BUG记录模板已生成：$${TARGET}"; \
	'

# --- 生成代办计划模板（原有逻辑，无修改）---
docs-todo:
	# 逻辑：获取日期 -> 读取计划周期 -> 校验 -> 创建目录 -> 拼接文件名 -> 复制模板
	bash -c ' \
		DATE=$$(date +%Y%m%d); \
		read -p "请输入计划周期（如：本周迭代）：" CYCLE; \
		if [ -z "$$CYCLE" ]; then echo "❌ 计划周期不能为空！"; exit 1; fi; \
		mkdir -p $(TODO_DIR); \
		FILENAME="[$${CYCLE}]_todo_$${DATE}.md"; \
		TARGET="$(TODO_DIR)/$${FILENAME}"; \
		cp -p $(TODO_TPL) "$${TARGET}"; \
		echo "✅ 代办计划模板已生成：$${TARGET}"; \
	'

# --- 新增：生成发布说明模板（逻辑与其他生成目标完全对齐）---
docs-release:
	# 逻辑：获取日期 -> 读取版本号 -> 校验 -> 创建目录（复用devlog） -> 拼接文件名 -> 复制模板
	bash -c ' \
		DATE=$$(date +%Y%m%d); \
		read -p "请输入版本号（如：v0.2.0、v1.3.0）：" VERSION; \
		if [ -z "$$VERSION" ]; then echo "❌ 版本号不能为空！"; exit 1; fi; \
		mkdir -p $(DEVLOG_DIR); \
		FILENAME="$${VERSION}_发布说明_$${DATE}.md"; \
		TARGET="$(DEVLOG_DIR)/$${FILENAME}"; \
		cp -p $(RELEASE_TPL) "$${TARGET}"; \
		echo "✅ 发布说明模板已生成：$${TARGET}"; \
		echo "ℹ️  归档指引：填写后迁移到 docs/guide/version/$${VERSION}/"; \
	'

# --- 清理未填写的空模板（终极无内部注释版）---
# 功能：删除 docs/devlog/docs/bugs/docs/todo 中与原模板大小一致的空文件
# 避坑点：1. 内部无任何 # 注释；2. TPL_SIZE 用 awk "{print \$$5}" 正确转义；3. 续行符 \ 仅用于代码换行
clean-docs:
	bash -c ' \
		clean_empty_template() { \
			local TPL_PATH=$$1; local DIR_PATH=$$2; local FILE_PAT=$$3; local TYPE_NAME=$$4; \
			if [ ! -d "$$DIR_PATH" ] || [ ! -f "$$TPL_PATH" ]; then \
				echo "ℹ️  跳过清理：无$$TYPE_NAME模板目录或模板文件"; \
				return; \
			fi; \
			TPL_SIZE=$$(ls -l "$$TPL_PATH" | awk "{print \$$5}"); \
			MATCH_COUNT=$$(find "$$DIR_PATH" -name "$$FILE_PAT" -size "$${TPL_SIZE}c" | wc -l); \
			if [ "$$MATCH_COUNT" -gt 0 ]; then \
				find "$$DIR_PATH" -name "$$FILE_PAT" -size "$${TPL_SIZE}c" -delete; \
				echo "✅ 清理完成：删除$${MATCH_COUNT}个未填写的$${TYPE_NAME}模板"; \
			else \
				echo "ℹ️  无需清理：无未填写的$${TYPE_NAME}模板"; \
			fi; \
		}; \
		clean_empty_template "$(DEVLOG_TPL)" "$(DEVLOG_DIR)" "*.md" "开发日志"; \
		clean_empty_template "$(RELEASE_TPL)" "$(DEVLOG_DIR)" "*.md" "开发日志"; \
		clean_empty_template "$(BUG_TPL)" "$(BUG_DIR)" "*.md" "BUG记录"; \
		clean_empty_template "$(TODO_TPL)" "$(TODO_DIR)" "*.md" "代办计划"; \
	'