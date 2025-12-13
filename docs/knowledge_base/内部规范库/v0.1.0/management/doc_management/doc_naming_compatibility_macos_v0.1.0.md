// 1. 规则元数据定义（不可修改，修改需走基准版本修改流程）
CONST RULE_METADATA = {
    "rule_name": "文档命名兼容 macOS",  // 规则名称
    "rule_version": "v0.1.0",           // 生效版本
    "propose_time": "开发者反馈macOS无法创建含特殊字符的文档后",  // 提出时间
    "proposer": "AI（基于开发者反馈优化）",  // 提出人
    "background_desc": "解决「macOS禁止文件名含半角冒号(:)、方括号([])，导致文档创建失败」问题，确保跨系统文档创建兼容性",  // 规则背景
    "applicable_scene": "新项目所有文档命名阶段（含技术类/管理类文档），尤其针对macOS环境"  // 适用场景
};

// 2. 核心规则内容（结构化定义，可直接遍历解析）
// 2.1 字符替换规则（键值对结构，AI可直接调用替换）
CONST CHAR_REPLACE_RULES = {
    ":": "：",  // 半角冒号→全角冒号
    "[": "",    // 左方括号→移除
    "]": "",    // 右方括号→移除
    "/": "_"    // 路径分隔符→下划线
};

// 2.2 命名格式要求（明确保留要素，无歧义）
CONST NAMING_FORMAT = {
    "required_elements": ["版本号（如v0.1.0）", "中文描述（如迭代：删除过期目录）", "日期（可选，格式YYYYMMDD）"],
    "example": "v0.1.0 迭代：删除目录_待办清单_20251028.md",  // 合规示例
    "forbidden_chars": [":", "[", "]", "/"]  // 需替换/移除的特殊字符清单
};

// 2.3 验证要求（前置预览动作，可映射为命令调用）
CONST VERIFICATION_REQUIREMENT = {
    "preview_command_template": "touch \"{processed_filename}\"",  // macOS终端预览命令模板
    "command_desc": "创建文档前，在macOS终端执行touch命令，验证处理后的文件名是否可成功创建",
    "success_criteria": "执行命令后无报错，且通过ls命令可查看文件"
};

// 3. 落地执行流程（函数化定义，输入→处理→输出，可直接映射为代码步骤）
FUNCTION execute_naming_flow(original_filename) {
    // 输入：original_filename - 文档原始命名（字符串，如"v0.1.0 迭代:删除过期目录[待办]/清单.md"）
    // 输出：naming_result - 处理结果（含处理后文件名、合规性、下一步动作）
    
    // 步骤1：接收原始命名输入
    INPUT raw_name = original_filename;
    
    // 步骤2：执行字符替换（遍历CHAR_REPLACE_RULES，逐一处理特殊字符）
    LET processed_name = raw_name;
    FOR EACH (forbidden_char IN KEYS(CHAR_REPLACE_RULES)) {
        processed_name = REPLACE(processed_name, forbidden_char, CHAR_REPLACE_RULES[forbidden_char]);
    }
    
    // 步骤3：验证命名格式（检查是否包含required_elements）
    LET missing_elements = [];
    FOR EACH (elem IN NAMING_FORMAT.required_elements) {
        IF elem == "版本号" AND CONTAINS(processed_name, "v") == FALSE {
            PUSH missing_elements, elem;
        } ELSE IF elem == "中文描述" AND IS_CHINESE(processed_name) == FALSE {
            PUSH missing_elements, elem;
        }
    }
    
    // 步骤4：生成处理结果
    LET naming_result = {};
    IF LENGTH(missing_elements) == 0 {
        // 格式合规：输出预览命令
        LET preview_cmd = FORMAT(VERIFICATION_REQUIREMENT.preview_command_template, processed_name);
        naming_result = {
            "is_compliant": TRUE,
            "processed_filename": processed_name,
            "preview_command": preview_cmd,
            "next_action": "在macOS终端执行预览命令：" + preview_cmd + "，验证成功后创建文档",
            "timestamp": CURRENT_TIME()
        };
    } ELSE {
        // 格式不合规：提示补充要素
        naming_result = {
            "is_compliant": FALSE,
            "processed_filename": processed_name,
            "missing_elements": missing_elements,
            "next_action": "补充缺失要素：" + JOIN(missing_elements, "、") + "，参考示例：" + NAMING_FORMAT.example,
            "timestamp": CURRENT_TIME()
        };
    }
    
    // 输出处理结果
    RETURN naming_result;
}

// 4. 合规验证函数（验证命名是否符合macOS要求，可直接调用）
FUNCTION verify_naming_compliance(processed_filename, doc_path) {
    // 输入：processed_filename - 处理后的文件名；doc_path - 文档存储路径（如"docs/v0.1.0/todo/"）
    // 输出：verify_result - 验证结果（布尔值+验证维度）
    
    // 验证维度1：touch命令创建测试（macOS环境）
    LET full_path = CONCAT(doc_path, processed_filename);
    LET create_test_result = EXECUTE_COMMAND(FORMAT("touch \"{}\"", full_path));
    LET is_create_success = (create_test_result.error == NULL);
    
    // 验证维度2：批量字符检查（确保无遗漏特殊字符）
    LET remaining_forbidden_chars = [];
    FOR EACH (char IN NAMING_FORMAT.forbidden_chars) {
        IF CONTAINS(processed_filename, char) == TRUE {
            PUSH remaining_forbidden_chars, char;
        }
    }
    
    // 验证维度3：ls命令显示测试
    LET ls_result = EXECUTE_COMMAND(FORMAT("ls \"{}\"", doc_path));
    LET is_display_success = CONTAINS(ls_result.output, processed_filename) == TRUE;
    
    // 输出验证结果
    RETURN {
        "is_final_compliant": is_create_success AND LENGTH(remaining_forbidden_chars) == 0 AND is_display_success,
        "verify_dimensions": {
            "touch_create": is_create_success ? "创建成功" : "创建失败（" + create_test_result.error + "）",
            "forbidden_chars_check": remaining_forbidden_chars.length == 0 ? "无残留" : "残留：" + JOIN(remaining_forbidden_chars, ", "),
            "ls_display": is_display_success ? "显示正常" : "未找到文件"
        },
        "verify_time": CURRENT_TIME(),
        "full_doc_path": full_path
    };
}

// 5. 辅助工具函数（用于批量处理/日志记录）
FUNCTION batch_process_naming(raw_filename_list, doc_path) {
    // 输入：raw_filename_list - 原始文件名列表；doc_path - 统一存储路径
    // 输出：batch_result - 批量处理结果（含合规/不合规文件清单）
    
    LET compliant_list = [];  // 合规文件清单
    LET non_compliant_list = [];  // 不合规文件清单
    
    FOR EACH (raw_name IN raw_filename_list) {
        // 调用执行流程获取处理结果
        LET single_result = execute_naming_flow(raw_name);
        IF single_result.is_compliant == TRUE {
            // 进一步验证最终合规性
            LET verify_result = verify_naming_compliance(single_result.processed_filename, doc_path);
            IF verify_result.is_final_compliant == TRUE {
                PUSH compliant_list, {
                    "raw_name": raw_name,
                    "processed_name": single_result.processed_filename,
                    "status": "合规"
                };
            } ELSE {
                PUSH non_compliant_list, {
                    "raw_name": raw_name,
                    "processed_name": single_result.processed_filename,
                    "reason": "验证失败：" + verify_result.verify_dimensions.touch_create,
                    "status": "不合规"
                };
            }
        } ELSE {
            PUSH non_compliant_list, {
                "raw_name": raw_name,
                "processed_name": single_result.processed_filename,
                "reason": "格式缺失：" + JOIN(single_result.missing_elements, "、"),
                "status": "不合规"
            };
        }
    }
    
    // 记录批量处理日志
    record_naming_log(compliant_list, non_compliant_list, doc_path);
    
    RETURN {
        "batch_time": CURRENT_TIME(),
        "total_count": LENGTH(raw_filename_list),
        "compliant_count": LENGTH(compliant_list),
        "non_compliant_count": LENGTH(non_compliant_list),
        "compliant_list": compliant_list,
        "non_compliant_list": non_compliant_list
    };
}

// 6. 日志记录函数（关联规范库日志路径）
FUNCTION record_naming_log(compliant_list, non_compliant_list, doc_path) {
    LET log_content = {
        "log_id": GENERATE_UUID(),
        "rule_name": RULE_METADATA.rule_name,
        "batch_time": CURRENT_TIME(),
        "doc_path": doc_path,
        "compliant_count": LENGTH(compliant_list),
        "non_compliant_count": LENGTH(non_compliant_list),
        "non_compliant_reasons": EXTRACT(non_compliant_list, "reason")
    };
    
    // 写入规范库日志目录（与规则存储路径关联）
    WRITE_TO_LOG("docs/knowledge_base/内部规范库/v0.1.0/management/doc_management/logs/", log_content);
    RETURN log_content.log_id;
}