// 1. 规则元数据定义（不可修改，修改需走基准版本修改流程）
CONST RULE_METADATA = {
    "rule_name": "所有文档类型英文标识改为中文",  // 规则名称
    "rule_version": "v0.1.1",                     // 生效版本
    "propose_time": "v0.1.1 迭代中",              // 提出时间
    "proposer": "开发者",                         // 提出人
    "background_desc": "此前为排查makefile乱码临时用英文标识（如todo、devlog），现问题解决，回归中文以贴合中文开发者习惯，降低认知成本",  // 规则背景
    "applicable_scene": "新项目所有文档（新创建文档命名、历史文档批量迁移、文档检索），与第2条（命名兼容macOS）、第6条（发布说明存放）协同"  // 适用场景
};

// 2. 核心规则内容（结构化定义，可直接遍历解析）
// 2.1 英文-中文标识映射（键值对，AI可直接遍历替换）
CONST ENG2CN_MAPPING = {
    "todo": "待办清单",
    "devlog": "开发日志",
    "action_plan": "行动方案",
    "release_notes": "发布说明",
    "bugs": "问题记录"
};

// 2.2 中文标识命名格式（与第2、6条规则协同，确保兼容性）
CONST CN_NAMING_FORMAT = {
    "format_template": "v{version} 迭代：{core_goal}_{cn_identifier}_{date}.md",  // 命名模板
    "mandatory_elements": ["版本号（vX.Y.Z）", "核心目标（如删除目录）", "中文标识（如待办清单）", "日期（YYYYMMDD）"],
    "example": {
        "correct": "v0.1.1 迭代：删除目录_待办清单_20251028.md",  // 合规示例
        "incorrect": ["v0.1.1_todo_20251028.md", "迭代：删除目录_待办清单.md"]  // 不合规模例（缺版本号/英文标识）
    },
    "compatibility_requirement": "中文标识仅替换文件名中的英文部分，不修改路径结构（如docs/v0.1.1/待办清单/ 路径不变，仅文件名改中文）"
};

// 2.3 历史文档迁移规则（批量替换逻辑）
CONST HISTORY_MIGRATION_RULE = {
    "batch_replace_cmd_template": "rename 's/{eng_identifier}/{cn_identifier}/' {doc_path}*.md",  // 批量替换命令模板（Linux rename工具）
    "alternative_cmd_template": "find {doc_path} -name '*{eng_identifier}*.md' -exec mv {} $(echo {} | sed 's/{eng_identifier}/{cn_identifier}/') \\;",  // 兼容无rename工具的场景
    "migration_scope": "所有含ENG2CN_MAPPING中英文标识的历史文档（如v0.1.0版本的todo文档、devlog文档）",
    "migration_deadline": "3个协作轮次内完成全量迁移，避免中英文标识混用"
};

// 3. 落地执行流程（函数化定义，输入→处理→输出，覆盖新文档/历史文档）
FUNCTION execute_eng2cn_flow(flow_type, version, core_goal, date, doc_path) {
    // 输入：flow_type（流程类型："new"新文档/"history"历史文档）；version（版本号）；core_goal（核心目标）；date（日期YYYYMMDD）；doc_path（文档路径）
    // 输出：flow_result - 执行结果（含文件名、命令、下一步动作）
    
    // 步骤1：新文档命名（flow_type="new"）
    IF flow_type == "new" {
        // 遍历中文标识，生成所有可能的文档名（如待办清单、开发日志）
        LET new_doc_names = [];
        FOR EACH (cn_id IN VALUES(ENG2CN_MAPPING)) {
            LET doc_name = FORMAT(CN_NAMING_FORMAT.format_template, version, core_goal, cn_id, date);
            PUSH(new_doc_names, doc_name);
        }
        RETURN {
            "flow_status": "新文档命名完成",
            "new_doc_names": new_doc_names,
            "create_cmd_example": FORMAT("touch {}/{}", doc_path, new_doc_names[0]),  // 示例创建命令（待办清单文档）
            "next_action": "按生成的中文标识文件名创建新文档，避免使用英文标识",
            "timestamp": CURRENT_TIME()
        };
    }
    
    // 步骤2：历史文档迁移（flow_type="history"）
    ELSE IF flow_type == "history" {
        // 生成所有英文标识的批量替换命令
        LET batch_cmds = [];
        FOR EACH (eng_id IN KEYS(ENG2CN_MAPPING)) {
            LET cn_id = ENG2CN_MAPPING[eng_id];
            LET standard_cmd = FORMAT(HISTORY_MIGRATION_RULE.batch_replace_cmd_template, eng_id, cn_id, doc_path);
            LET alternative_cmd = FORMAT(HISTORY_MIGRATION_RULE.alternative_cmd_template, doc_path, eng_id, eng_id, cn_id);
            PUSH(batch_cmds, {
                "eng_identifier": eng_id,
                "cn_identifier": cn_id,
                "standard_cmd": standard_cmd,
                "alternative_cmd": alternative_cmd
            });
        }
        RETURN {
            "flow_status": "历史文档迁移命令生成完成",
            "batch_cmds": batch_cmds,
            "migration_scope": HISTORY_MIGRATION_RULE.migration_scope,
            "next_action": "选择适配环境的命令执行批量替换，替换后验证文件名",
            "timestamp": CURRENT_TIME()
        };
    }
}

// 4. 合规验证函数（验证中文标识替换效果）
FUNCTION verify_eng2cn_compliance(verify_type, doc_path, target_cn_id) {
    // 输入：verify_type（验证类型："filename"文件名检查/"search"检索测试）；doc_path（文档路径）；target_cn_id（目标中文标识：如"待办清单"）
    // 输出：verify_result - 验证结果
    
    // 验证维度1：文件名检查（无英文标识残留）
    IF verify_type == "filename" {
        // 列出路径下所有文档，检查是否含目标中文标识、无对应英文标识
        LET all_docs = LIST_DIR(doc_path + "*.md");
        LET has_cn_doc = ANY(all_docs, doc => CONTAINS(doc, target_cn_id));
        LET target_eng_id = GET_KEY_BY_VALUE(ENG2CN_MAPPING, target_cn_id);  // 根据中文标识反查英文标识
        LET has_eng_doc = ANY(all_docs, doc => CONTAINS(doc, target_eng_id));
        
        RETURN {
            "is_compliant": has_cn_doc && !has_eng_doc,
            "verify_details": {
                "含目标中文标识文档": has_cn_doc ? "存在" : "缺失",
                "残留英文标识文档": has_eng_doc ? "存在（需删除/替换）" : "无",
                "检查路径": doc_path
            },
            "verify_time": CURRENT_TIME()
        };
    }
    
    // 验证维度2：检索测试（中文关键词可找到文档）
    ELSE IF verify_type == "search" {
        // 执行find命令检索中文标识文档
        LET search_cmd = FORMAT("find {} -name '*{}*.md'", doc_path, target_cn_id);
        LET search_result = EXECUTE_COMMAND(search_cmd);
        LET found_count = LENGTH(SPLIT(search_result.output, "\n")) - 1;  // 排除空行
        
        RETURN {
            "is_compliant": found_count > 0,
            "verify_details": {
                "检索命令": search_cmd,
                "找到文档数量": found_count,
                "部分结果示例": found_count > 0 ? SPLIT(search_result.output, "\n")[0] : "无"
            },
            "verify_time": CURRENT_TIME()
        };
    }
}

// 5. 辅助工具函数（反查英文标识+日志记录）
FUNCTION get_eng_identifier(cn_identifier) {
    // 输入：cn_identifier（中文标识）
    // 输出：对应的英文标识（用于历史文档反查）
    LET eng_id = GET_KEY_BY_VALUE(ENG2CN_MAPPING, cn_identifier);
    IF eng_id == NULL {
        RETURN {
            "is_valid": FALSE,
            "message": "无匹配的英文标识，中文标识需在" + JOIN(VALUES(ENG2CN_MAPPING), "、") + "中"
        };
    }
    RETURN {
        "is_valid": TRUE,
        "eng_identifier": eng_id
    };
}

// 6. 日志记录函数（关联文档标识管理日志目录）
FUNCTION record_eng2cn_log(flow_type, result, target_id) {
    let log_content = {
        "log_id": GENERATE_UUID(),
        "rule_name": RULE_METADATA.rule_name,
        "flow_type": flow_type,  // "new"/"history"
        "target_identifier": target_id,  // 目标标识（中文/英文）
        "flow_result": result.flow_status,
        "record_time": CURRENT_TIME()
    };
    
    // 写入规范库日志目录（与规则存储路径关联）
    WRITE_TO_LOG("docs/knowledge_base/内部规范库/v0.1.0/management/doc_identifier_management/logs/", log_content);
    RETURN log_content.log_id;
}