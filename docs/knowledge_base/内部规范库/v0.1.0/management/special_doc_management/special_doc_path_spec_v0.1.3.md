// 1. 规则元数据定义（不可修改，修改需走基准版本修改流程）
CONST RULE_METADATA = {
    "rule_name": "特殊文档路径规范",  // 规则名称
    "rule_version": "v0.1.3",             // 生效版本
    "propose_time": "未明确（按规则生效版本追溯）",  // 规则未提及，按生效版本默认
    "proposer": "开发者",              // 规则未提及，按常规标注
    "background_desc": "特殊文档（ER图、建表SQL、工具脚本）无固定存放路径，检索困难，需按“文档类型分目录+统一命名格式”规范，路径限定在docs/或scripts/下，不新增多余层级；与第2条（文档命名兼容macOS）、第11条（路径空格处理）协同，确保路径可访问、命名合规",  // 背景+协同关系
    "applicable_scene": "新项目所有特殊文档（架构图、数据库脚本、工具脚本）的新增、存放、检索，迭代开发日志的路径补充"  // 适用场景
};

// 2. 核心规则内容（结构化定义，覆盖三类特殊文档）
// 2.1 三类特殊文档规范（强制，含路径、命名格式、示例）
CONST SPECIAL_DOC_SPEC = {
    "architecture_diagram": {  // 1. 架构图（ER图、流程图等）
        "doc_type": "架构图",
        "storage_path": "docs/architecture/",  // 已初始化目录
        "path_requirement": "禁止在该目录下新增子目录，所有架构图直接存放",
        "naming_format": "类型_版本_日期.格式",  // 格式：png/pdf
        "format_requirements": {
            "type": "需明确文档类型（如“ER图”“接口流程图”）",
            "version": "需为生效版本（如“v0.1.3”）",
            "date": "需为8位日期（YYYYMMDD，如“20251030”）",
            "ext": "仅允许png/pdf格式，避免兼容性问题"
        },
        "correct_examples": [
            "ER图_v0.1.3_20251030.png",
            "接口流程图_v0.1.3_20251030.pdf"
        ],
        "error_examples": [
            "er图_0.1.3_20251030.png（类型未用中文“ER图”）",
            "ER图_v0.1.3_20251030.jpg（格式非png/pdf）"
        ]
    },
    "db_script": {  // 2. 数据库脚本（建表/迁移）
        "doc_type": "数据库脚本",
        "storage_path": "scripts/db/",  // 已初始化目录
        "path_requirement": "禁止在该目录下新增子目录，所有数据库脚本直接存放",
        "naming_format": "操作_表名_版本_日期.sql",
        "format_requirements": {
            "operation": "需明确操作类型（如“创建”“迁移”“更新”）",
            "table_name": "需为数据库表名（如“user表”“订单表”）",
            "version": "需为生效版本（如“v0.1.3”）",
            "date": "需为8位日期（YYYYMMDD，如“20251030”）",
            "ext": "仅允许sql格式，确保脚本可执行"
        },
        "correct_examples": [
            "创建_user表_v0.1.3_20251030.sql",
            "迁移_订单表_v0.1.3_20251030.sql"
        ],
        "error_examples": [
            "建表_user_v0.1.3_20251030.sql（操作未用“创建”）",
            "创建_user表_0.1.3_20251030.txt（格式非sql）"
        ]
    },
    "tool_script": {  // 3. 工具脚本（格式化/部署等）
        "doc_type": "工具脚本",
        "storage_path": "scripts/tools/",  // 已存在目录
        "path_requirement": "禁止在该目录下新增子目录，所有工具脚本直接存放",
        "naming_format": "功能_版本.后缀",  // 后缀：sh（Linux）/bat（Windows）
        "format_requirements": {
            "function": "需明确脚本功能（如“代码格式化”“自动归档文档”）",
            "version": "需为生效版本（如“v0.1.3”）",
            "ext": "Linux用sh，Windows用bat，避免跨系统执行问题"
        },
        "correct_examples": [
            "代码格式化_v0.1.3.sh",
            "自动归档文档_v0.1.3.bat"
        ],
        "error_examples": [
            "format_v0.1.3.sh（功能未用中文“代码格式化”）",
            "自动归档文档_v0.1.3.txt（后缀非sh/bat）"
        ]
    }
};

// 2.2 落地步骤（强制，含文档操作、日志补充、空格处理）
CONST IMPLEMENTATION_STEPS = [
    {
        "step": 1,
        "action": "特殊文档新增",
        "requirement": "按“对应文档类型的storage_path+naming_format”存放，禁止自定义路径或命名"
    },
    {
        "step": 2,
        "action": "开发日志补充",
        "requirement": "在迭代开发日志的“文档记录”模块中，补充特殊文档的完整路径（如“docs/architecture/ER图_v0.1.3_20251030.png”），便于追溯"
    },
    {
        "step": 3,
        "action": "路径空格处理",
        "requirement": "若文档路径/命名含空格（如“接口流程图 v0.1.3_20251030.pdf”），需按第11条“文档命名兼容macOS（补充）”规则处理（单引号包裹或反斜杠转义）"
    }
];

// 3. 落地执行流程（函数化定义，生成合规路径与命名）
FUNCTION execute_special_doc_flow(doc_type, doc_details, os_type) {
    // 输入：doc_type（文档类型："architecture_diagram"/"db_script"/"tool_script"）；doc_details（文档详情，如{type:"ER图", version:"v0.1.3", date:"20251030", ext:"png"}）；os_type（系统类型："Linux"/"Windows"，仅工具脚本需用）
    // 输出：flow_result - 合规路径与命名生成结果（含操作指引）
    
    // 步骤1：校验文档类型合法性
    IF !IN_ARRAY(doc_type, KEYS(SPECIAL_DOC_SPEC)) {
        RETURN {
            "flow_status": "失败",
            "reason": "文档类型非法，仅支持“architecture_diagram”（架构图）、“db_script”（数据库脚本）、“tool_script”（工具脚本）",
            "timestamp": CURRENT_TIME()
        };
    }
    let doc_spec = SPECIAL_DOC_SPEC[doc_type];
    
    // 步骤2：生成合规命名
    let compliant_name = "";
    IF doc_type === "architecture_diagram" {
        compliant_name = FORMAT("{}_{}_{}.{}", doc_details.type, doc_details.version, doc_details.date, doc_details.ext);
    } ELSE IF doc_type === "db_script" {
        compliant_name = FORMAT("{}_{}_{}_{}.sql", doc_details.operation, doc_details.table_name, doc_details.version, doc_details.date);
    } ELSE IF doc_type === "tool_script" {
        let ext = os_type === "Linux" ? "sh" : "bat";
        compliant_name = FORMAT("{}_{}.{}", doc_details.function, doc_details.version, ext);
    }
    
    // 步骤3：生成合规存放路径（完整路径=存储路径+合规命名）
    let compliant_full_path = doc_spec.storage_path + compliant_name;
    
    // 步骤4：检查路径空格，关联第11条规则
    let space_handling_tip = "";
    IF compliant_full_path.includes(" ") {
        space_handling_tip = "路径含空格，需按第11条规则处理：推荐单引号包裹（如'{}'）或反斜杠转义（如{}）".format(compliant_full_path, compliant_full_path.replace(/ /g, "\\ "));
    }
    
    // 输出结果
    RETURN {
        "flow_status": "成功",
        "doc_type": doc_spec.doc_type,
        "compliant_naming": compliant_name,
        "compliant_full_path": compliant_full_path,
        "space_handling_tip": space_handling_tip,
        "implementation_guide": IMPLEMENTATION_STEPS,
        "timestamp": CURRENT_TIME()
    };
}

// 4. 合规验证函数（验证目录存在性与命名格式）
FUNCTION verify_special_doc_compliance(doc_type, actual_full_path) {
    // 输入：doc_type（文档类型）；actual_full_path（实际存放路径，如"docs/architecture/ER图_v0.1.3_20251030.png"）
    // 输出：verify_result - 合规验证结果
    
    let doc_spec = SPECIAL_DOC_SPEC[doc_type];
    let is_compliant = true;
    let error_details = [];
    
    // 验证1：目录存在性
    let storage_path = doc_spec.storage_path;
    IF !DIRECTORY_EXISTS(storage_path) {  // DIRECTORY_EXISTS为目录存在性检查函数
        is_compliant = false;
        error_details.push("存储目录不存在：" + storage_path + "，需先初始化该目录");
    }
    
    // 验证2：实际路径是否匹配存储目录
    IF !actual_full_path.startsWith(storage_path) {
        is_compliant = false;
        error_details.push("实际路径未存放在指定目录：应存放在" + storage_path + "，实际路径为" + actual_full_path);
    }
    
    // 验证3：命名格式是否符合规范
    let actual_name = actual_full_path.replace(storage_path, "");  // 提取实际文件名
    let naming_pattern = "";
    IF doc_type === "architecture_diagram" {
        naming_pattern = /^[\u4e00-\u9fa5]+_v\d+\.\d+\.\d+_\d{8}\.(png|pdf)$/;  // 中文类型_版本_日期.格式
    } ELSE IF doc_type === "db_script" {
        naming_pattern = /^[\u4e00-\u9fa5]+_.+_v\d+\.\d+\.\d+_\d{8}\.sql$/;  // 中文操作_表名_版本_日期.sql
    } ELSE IF doc_type === "tool_script" {
        naming_pattern = /^[\u4e00-\u9fa5]+_v\d+\.\d+\.\d+\.(sh|bat)$/;  // 中文功能_版本.后缀
    }
    
    IF !naming_pattern.test(actual_name) {
        is_compliant = false;
        error_details.push("文件名不符合规范：应遵循“" + doc_spec.naming_format + "”，实际文件名为" + actual_name + "，正确示例：" + doc_spec.correct_examples[0]);
    }
    
    // 验证4：路径空格处理（关联第11条）
    IF actual_full_path.includes(" ") && !actual_full_path.startsWith("'") && !actual_full_path.includes("\\ ") {
        is_compliant = false;
        error_details.push("路径含空格但未处理，需按第11条规则用单引号包裹或反斜杠转义");
    }
    
    RETURN {
        "is_compliant": is_compliant,
        "error_details": error_details,
        "verify_items": [
            "目录存在性验证",
            "存储路径匹配验证",
            "命名格式合规验证",
            "路径空格处理验证"
        ],
        "verify_time": CURRENT_TIME()
    };
}

// 5. 辅助工具函数（开发日志路径补充+日志记录）
FUNCTION add_doc_path_to_devlog(devlog_path, doc_full_path) {
    // 输入：devlog_path（开发日志路径，如"docs/Devlog/v0.1.3_开发日志.md"）；doc_full_path（特殊文档完整路径）
    // 输出：补充结果
    let log_content = "\n### 特殊文档记录\n- " + doc_full_path;
    
    // 向开发日志追加路径记录（模拟）
    APPEND_TO_FILE(devlog_path, log_content);
    
    RETURN {
        "add_status": "成功",
        "devlog_path": devlog_path,
        "added_content": log_content,
        "timestamp": CURRENT_TIME()
    };
}

// 6. 日志记录函数（关联特殊文档管理日志目录）
FUNCTION record_special_doc_log(flow_result, verify_result) {
    let log_content = {
        "log_id": GENERATE_UUID(),
        "rule_name": RULE_METADATA.rule_name,
        "doc_type": flow_result.doc_type,
        "flow_status": flow_result.flow_status,
        "verify_status": verify_result.is_compliant ? "合规" : "不合规",
        "record_time": CURRENT_TIME()
    };
    
    // 写入规范库日志目录
    WRITE_TO_LOG("docs/knowledge_base/内部规范库/v0.1.0/management/special_doc_management/logs/", log_content);
    RETURN log_content.log_id;
}