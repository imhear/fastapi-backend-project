// 1. 规则元数据定义（不可修改，修改需走基准版本修改流程）
CONST RULE_METADATA = {
    "rule_name": "文档命名兼容macOS（补充）",  // 规则名称（明确“补充”属性）
    "rule_version": "v0.1.3",             // 生效版本
    "propose_time": "未明确（按规则生效版本追溯）",  // 规则未提及，按生效版本默认
    "proposer": "开发者",              // 规则未提及，按常规标注
    "background_desc": "原第2条“文档命名兼容macOS”仅解决“特殊字符（:、[]）”问题，未覆盖“路径含空格导致终端命令解析失败”场景（如vim命令拆分文件），补充两种空格处理标准方法，彻底避免命令执行失败，与第2条规则形成“特殊字符+空格处理”的完整macOS命名兼容方案",  // 背景+协同关系
    "applicable_scene": "新项目所有带空格路径的终端操作（vim/ls/cp/mv等命令），包括新文件创建、旧文件编辑，迭代行动方案模板补充提示"  // 适用场景
};

// 2. 核心规则内容（结构化定义，覆盖两种强制处理方法）
// 2.1 空格处理方法（强制，含适用场景、格式、示例）
CONST SPACE_HANDLING_METHOD = {
    "quote_wrap": {  // 方法1：单引号/双引号包裹（推荐）
        "priority": "推荐（易操作，低出错率）",
        "applicable_scene": "所有终端命令（vim、ls、cp、mv、touch等），无场景限制",
        "format_rule": {
            "single_quote": "命令 '完整带空格路径'",  // 单引号格式（推荐，避免双引号内变量解析）
            "double_quote": "命令 \"完整带空格路径\""   // 双引号格式（兼容需解析变量场景）
        },
        "examples": {
            "edit_doc": "vim 'docs/knowledge_base/规则库/v0.1.3/生效版本 v0.1.3 规则生命周期管理.md'",  // 编辑文档
            "list_doc": "ls 'docs/knowledge_base/规则库/v0.1.3/生效版本 v0.1.3 特殊文档路径规范.md'",    // 查看文档
            "create_doc": "touch 'docs/knowledge_base/规则库/v0.1.3/生效版本 v0.1.3 测试文档.md'"        // 创建文档
        }
    },
    "backslash_escape": {  // 方法2：反斜杠转义（兼容旧习惯）
        "priority": "兼容（需精确控制字符，如脚本）",
        "applicable_scene": "需精确控制路径字符的场景（如shell脚本、自动化命令）",
        "format_rule": "命令 完整路径中每个空格前加\\（反斜杠）",  // 空格前加反斜杠
        "examples": {
            "edit_doc": "vim docs/knowledge_base/规则库/v0.1.3/生效版本\\ v0.1.3\\ 特殊文档路径规范.md",  // 编辑文档
            "copy_doc": "cp docs/knowledge_base/规则库/v0.1.3/生效版本\\ v0.1.3\\ 测试文档.md docs/backup/",  // 复制文档
            "move_doc": "mv docs/knowledge_base/规则库/v0.1.3/生效版本\\ v0.1.3\\ 测试文档.md docs/archive/"  // 移动文档
        }
    }
};

// 2.2 落地步骤（强制，含新文件/旧文件/模板补充）
CONST IMPLEMENTATION_STEPS = [
    {
        "step": 1,
        "action": "新文件/目录操作",
        "requirement": "新增带空格路径的文件/目录时，执行终端命令前必须选择“引号包裹”或“反斜杠转义”，禁止直接输入带空格路径（如禁止“vim docs/生效版本 v0.1.3 文档.md”）"
    },
    {
        "step": 2,
        "action": "旧文件操作",
        "requirement": "现有带空格路径的文件（如编辑、复制、移动），统一优先使用“单引号包裹”路径，减少格式差异"
    },
    {
        "step": 3,
        "action": "模板补充",
        "requirement": "在迭代“行动方案模板”的“终端操作注意事项”模块中，补充“路径含空格时需用引号包裹或反斜杠转义”提示，避免后续遗忘"
    }
];

// 2.3 禁止项（强制，避免错误操作）
CONST FORBIDDEN_OPERATIONS = [
    "禁止直接执行带空格未处理的终端命令（如“vim docs/生效版本 v0.1.3 文档.md”），会导致命令解析失败（如拆分文件）",
    "禁止混合使用两种处理方法（如“vim 'docs/生效版本\\ v0.1.3 文档.md'”），会导致路径解析错误"
];

// 3. 落地执行流程（函数化定义，生成合规终端命令）
FUNCTION execute_space_escape_flow(method_type, command_type, target_path) {
    // 输入：method_type（处理方法："quote_wrap"/"backslash_escape"）；command_type（命令类型："vim"/"ls"/"cp"/"mv"/"touch"）；target_path（带空格的目标路径，如"docs/生效版本 v0.1.3 文档.md"）
    // 输出：flow_result - 合规终端命令生成结果（含命令、操作指引）
    
    // 步骤1：校验输入合法性
    IF !IN_ARRAY(method_type, KEYS(SPACE_HANDLING_METHOD)) {
        RETURN {
            "flow_status": "失败",
            "reason": "处理方法非法，仅支持“quote_wrap”（引号包裹）或“backslash_escape”（反斜杠转义）",
            "timestamp": CURRENT_TIME()
        };
    }
    IF !target_path.includes(" ") {
        RETURN {
            "flow_status": "无需处理",
            "reason": "目标路径无空格，无需执行空格处理，直接执行命令即可（如" + command_type + " " + target_path + "）",
            "timestamp": CURRENT_TIME()
        };
    }
    
    // 步骤2：按方法生成合规命令
    let compliant_command = "";
    IF method_type === "quote_wrap" {
        // 推荐单引号，避免双引号内变量解析问题
        compliant_command = FORMAT("{} '{}'", command_type, target_path);
    } ELSE IF method_type === "backslash_escape" {
        // 替换所有空格为“\ ”（反斜杠+空格）
        let escaped_path = target_path.replace(/ /g, "\\ ");
        compliant_command = FORMAT("{} {}", command_type, escaped_path);
    }
    
    // 步骤3：输出结果（含操作指引）
    RETURN {
        "flow_status": "成功",
        "compliant_command": compliant_command,
        "method_detail": SPACE_HANDLING_METHOD[method_type],
        "operation_guide": method_type === "quote_wrap" 
            ? "执行命令时确保单引号包裹完整路径，避免遗漏路径字符" 
            : "执行命令时确保每个空格前均加反斜杠，尤其是多空格场景",
        "timestamp": CURRENT_TIME()
    };
}

// 4. 合规验证函数（验证终端命令执行正确性）
FUNCTION verify_space_escape(command, target_path) {
    // 输入：command（生成的合规命令，如"vim 'docs/生效版本 v0.1.3 文档.md'"）；target_path（目标路径）
    // 输出：verify_result - 命令执行验证结果（含预期/实际结果）
    
    // 步骤1：模拟终端命令执行（捕获执行状态与提示）
    let execute_result = SIMULATE_TERMINAL_EXEC(command);  // SIMULATE_TERMINAL_EXEC为模拟终端执行函数
    let is_successful = true;
    let error_hint = "";
    
    // 步骤2：判断执行结果（基于macOS终端常见错误）
    IF execute_result.includes("3 files to edit") || execute_result.includes("No such file or directory") {
        // 出现“多文件编辑”或“文件不存在”，说明路径解析失败
        is_successful = false;
        error_hint = "命令执行失败，路径解析错误（可能未处理空格或处理格式错误），错误提示：" + execute_result;
    } ELSE IF execute_result.includes("edited") || execute_result.includes("total") || execute_result.includes("copied") {
        // 出现“编辑完成”“列表统计”“复制成功”，说明执行成功
        is_successful = true;
    }
    
    // 步骤3：输出验证结果
    RETURN {
        "is_compliant": is_successful,
        "verify_details": {
            "input_command": command,
            "target_path": target_path,
            "execute_hint": execute_result,
            "error_hint": error_hint
        },
        "expected_result": "终端仅操作1个目标文件，无“3 files to edit”“No such file or directory”等错误提示",
        "verify_time": CURRENT_TIME()
    };
}

// 5. 辅助工具函数（行动方案模板提示补充+日志记录）
FUNCTION add_template_hint(template_path) {
    // 输入：template_path（行动方案模板路径，如"docs/templates/行动方案模板.md"）
    // 输出：补充提示结果
    let hint_content = "\n### 终端操作注意事项\n路径含空格时，需按以下方法处理：\n1. 推荐：单引号包裹路径（如vim 'docs/生效版本 v0.1.3 文档.md'）；\n2. 兼容：反斜杠转义空格（如vim docs/生效版本\\ v0.1.3\\ 文档.md）；\n禁止直接执行未处理空格的命令，避免解析失败。";
    
    // 向模板文件追加提示内容（模拟）
    APPEND_TO_FILE(template_path, hint_content);
    
    RETURN {
        "add_status": "成功",
        "template_path": template_path,
        "added_hint": hint_content,
        "timestamp": CURRENT_TIME()
    };
}

// 6. 日志记录函数（关联文档管理日志目录，与第2条规则同目录）
FUNCTION record_space_escape_log(flow_result, verify_result) {
    let log_content = {
        "log_id": GENERATE_UUID(),
        "rule_name": RULE_METADATA.rule_name,
        "method_type": flow_result.flow_status === "成功" ? flow_result.method_detail.priority : "无",
        "command_result": flow_result.flow_status,
        "verify_result": verify_result.is_compliant ? "验证通过" : "验证失败（" + verify_result.error_hint + "）",
        "record_time": CURRENT_TIME()
    };
    
    // 与第2条规则日志同目录，便于协同追溯
    WRITE_TO_LOG("docs/knowledge_base/内部规范库/v0.1.0/management/doc_management/logs/", log_content);
    RETURN log_content.log_id;
}