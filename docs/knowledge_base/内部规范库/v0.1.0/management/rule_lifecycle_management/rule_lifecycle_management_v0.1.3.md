// 1. 规则元数据定义（不可修改，修改需走基准版本修改流程）
CONST RULE_METADATA = {
    "rule_name": "规则生命周期管理",  // 规则名称
    "rule_version": "v0.1.3",             // 生效版本
    "propose_time": "未明确（按规则生效版本追溯）",  // 规则未提及，按生效版本默认
    "proposer": "开发者",              // 规则未提及，按常规标注
    "background_desc": "仅记录“新增”规则，旧规则修改/废弃后无标注，导致开发者误用，需通过“生效/修改/废弃”三种状态管理全生命周期，适配所有知识库规则（v0.1.0~未来版本），与第5条“知识库规则生效版本标注”协同",  // 规则背景+协同关系
    "applicable_scene": "新项目所有知识库规则的新增、修改、废弃操作，包括文档标注、变更记录同步，旧规则追溯"  // 适用场景
};

// 2. 核心规则内容（结构化定义，覆盖三种状态）
// 2.1 生命周期状态定义（强制，含含义与标注要求）
CONST LIFECYCLE_STATUS = {
    "active": {  // 生效状态
        "meaning": "当前需遵循的规则，无替代或废弃情况",
        "mark_requirements": {
            "doc_title": "无特殊标识，仅含规则名称+生效版本（如“生效版本 v0.1.3 规则生命周期管理.md”）",
            "change_record": "标注“新增”，记录“规则名称（新增，生效版本vX.Y.Z）”"
        },
        "example": {
            "doc_title": "生效版本 v0.1.3 规则生命周期管理.md",
            "change_record": "规则生命周期管理（新增，生效版本v0.1.3）"
        }
    },
    "modified": {  // 修改状态（旧规则失效，新规则替代）
        "meaning": "旧规则被优化，原规则不再适用，需关联替代版本",
        "mark_requirements": {
            "new_doc_title": "加“（基于vX.Y.Z修改）”标识（如“生效版本 v0.1.3 文档命名规范（基于v0.1.2修改）.md”）",
            "old_doc_mark": "旧文档首段加“【已修改，替代规则见vX.Y.Z】”",
            "change_record": "标注“修改”，记录“规则名称（修改，替代vX.Y.Z，生效版本vA.B.C）”"
        },
        "example": {
            "new_doc_title": "生效版本 v0.1.3 文档命名规范（基于v0.1.2修改）.md",
            "old_doc_mark": "【已修改，替代规则见v0.1.3】",
            "change_record": "文档命名规范（修改，替代v0.1.2，生效版本v0.1.3）"
        }
    },
    "deprecated": {  // 废弃状态（规则不再适用）
        "meaning": "规则因工具迁移、业务变更等原因完全失效，无替代规则",
        "mark_requirements": {
            "old_doc_mark": "旧文档首段加“【已废弃，原因：XXX】”（原因需具体，如“工具从Linux迁移到Windows”）",
            "change_record": "标注“废弃”，记录“规则名称（废弃，原因：XXX，废弃版本vX.Y.Z）”"
        },
        "example": {
            "old_doc_mark": "【已废弃，原因：makefile乱码问题解决，无需英文标识过渡规则】",
            "change_record": "临时英文标识规则（废弃，原因：makefile乱码问题解决，废弃版本v0.1.3）"
        }
    }
};

// 2.2 操作流程（按状态分类，可直接执行）
CONST OPERATION_FLOW = {
    "active_flow": [  // 生效规则操作流程
        "1. 生成规则文档，标题按“生效版本 vX.Y.Z 规则名称.md”格式命名；",
        "2. 在对应版本的“变更记录”中标注“新增”；",
        "3. 无需额外标注，直接存档至知识库规范库。"
    ],
    "modified_flow": [  // 修改规则操作流程
        "1. 生成新规则文档，标题加“（基于vX.Y.Z修改）”；",
        "2. 在旧规则文档首段添加“已修改”标注，明确替代版本；",
        "3. 在新规则生效版本的“变更记录”中标注“修改”，关联旧版本；",
        "4. 新/旧文档均存档，旧文档标注后不删除，供追溯。"
    ],
    "deprecated_flow": [  // 废弃规则操作流程
        "1. 在待废弃规则文档首段添加“已废弃”标注，明确具体原因；",
        "2. 在当前版本的“变更记录”中标注“废弃”，记录原因与废弃版本；",
        "3. 废弃文档不删除，存档至“deprecated_rules/”子目录，便于追溯。"
    ]
};

// 3. 落地执行流程（函数化定义，输入→处理→输出）
FUNCTION execute_rule_lifecycle_flow(status_type, rule_name, version_info, extra_info) {
    // 输入：status_type（状态类型：active/modified/deprecated）；rule_name（规则名称）；version_info（版本信息，如{active_ver:"v0.1.3", old_ver:"v0.1.2"}）；extra_info（额外信息，如废弃原因）
    // 输出：flow_result - 生命周期操作结果（含文档标题、标注内容、变更记录）
    
    // 步骤1：校验状态类型合法性
    IF !IN_ARRAY(status_type, KEYS(LIFECYCLE_STATUS)) {
        RETURN {
            "flow_status": "失败",
            "reason": "状态类型非法，仅支持active/modified/deprecated",
            "timestamp": CURRENT_TIME()
        };
    }
    
    // 步骤2：按状态生成操作内容
    let doc_title = "";
    let old_doc_mark = "";
    let change_record = "";
    
    // 生效状态（active）
    IF status_type === "active" {
        doc_title = FORMAT("生效版本 {}_{}.md", version_info.active_ver, rule_name);
        change_record = FORMAT("{}（新增，生效版本{}）", rule_name, version_info.active_ver);
    }
    // 修改状态（modified）
    ELSE IF status_type === "modified" {
        // 校验旧版本是否存在
        IF !HAS_KEY(version_info, "old_ver") {
            RETURN {
                "flow_status": "失败",
                "reason": "修改状态需提供旧版本（old_ver）",
                "timestamp": CURRENT_TIME()
            };
        }
        doc_title = FORMAT("生效版本 {}_{}（基于{}修改）.md", version_info.active_ver, rule_name, version_info.old_ver);
        old_doc_mark = FORMAT("【已修改，替代规则见{}】", version_info.active_ver);
        change_record = FORMAT("{}（修改，替代{}，生效版本{}）", rule_name, version_info.old_ver, version_info.active_ver);
    }
    // 废弃状态（deprecated）
    ELSE IF status_type === "deprecated" {
        // 校验废弃原因是否存在
        IF TRIM(extra_info.reason) === "" {
            RETURN {
                "flow_status": "失败",
                "reason": "废弃状态需提供具体原因（extra_info.reason）",
                "timestamp": CURRENT_TIME()
            };
        }
        old_doc_mark = FORMAT("【已废弃，原因：{}】", extra_info.reason);
        change_record = FORMAT("{}（废弃，原因：{}，废弃版本{}）", rule_name, extra_info.reason, version_info.deprecate_ver);
    }
    
    // 步骤3：输出操作结果（含执行流程指引）
    RETURN {
        "flow_status": "成功",
        "operation_content": {
            "doc_title": doc_title || "无新文档（废弃状态仅标注旧文档）",
            "old_doc_mark": old_doc_mark || "无旧文档标注（生效状态无需）",
            "change_record": change_record
        },
        "execute_guide": OPERATION_FLOW[status_type + "_flow"],  // 对应状态的操作流程
        "timestamp": CURRENT_TIME()
    };
}

// 4. 合规验证函数（验证标注与流程正确性）
FUNCTION verify_lifecycle_compliance(status_type, actual_content, version_info) {
    // 输入：status_type（状态类型）；actual_content（实际操作内容，如{doc_title:"...", old_doc_mark:"..."}）；version_info（版本信息）
    // 输出：verify_result - 合规验证结果
    
    let is_compliant = true;
    let error_details = [];
    let standard = LIFECYCLE_STATUS[status_type];
    
    // 验证文档标题（生效/修改状态需验证，废弃状态无需）
    IF status_type === "active" || status_type === "modified" {
        let standard_title_pattern = status_type === "active" 
            ? new RegExp(`生效版本 ${version_info.active_ver.replace(/\./g, '\\.')} ${rule_name}`)
            : new RegExp(`生效版本 ${version_info.active_ver.replace(/\./g, '\\.')} .*（基于${version_info.old_ver.replace(/\./g, '\\.')}修改）`);
        
        IF !standard_title_pattern.test(actual_content.doc_title) {
            is_compliant = false;
            error_details.push(`文档标题不符合${status_type}状态标准，应为“${standard.mark_requirements.doc_title || standard.mark_requirements.new_doc_title}”`);
        }
    }
    
    // 验证旧文档标注（修改/废弃状态需验证，生效状态无需）
    IF status_type === "modified" || status_type === "deprecated" {
        let standard_mark = status_type === "modified" 
            ? FORMAT("【已修改，替代规则见{}】", version_info.active_ver)
            : FORMAT("【已废弃，原因：{}】", actual_content.reason);
        
        IF actual_content.old_doc_mark !== standard_mark {
            is_compliant = false;
            error_details.push(`旧文档标注不符合${status_type}状态标准，应为“${standard_mark}”`);
        }
    }
    
    // 验证变更记录
    let standard_record = status_type === "active" 
        ? FORMAT("{}（新增，生效版本{}）", actual_content.rule_name, version_info.active_ver)
        : status_type === "modified"
            ? FORMAT("{}（修改，替代{}，生效版本{}）", actual_content.rule_name, version_info.old_ver, version_info.active_ver)
            : FORMAT("{}（废弃，原因：{}，废弃版本{}）", actual_content.rule_name, actual_content.reason, version_info.deprecate_ver);
    
    IF actual_content.change_record !== standard_record {
        is_compliant = false;
        error_details.push(`变更记录不符合${status_type}状态标准，应为“${standard_record}”`);
    }
    
    RETURN {
        "is_compliant": is_compliant,
        "error_details": error_details,
        "standard_content": standard,
        "verify_time": CURRENT_TIME()
    };
}

// 5. 辅助工具函数（变更记录同步+废弃文档归档）
FUNCTION sync_change_record(version, record_list) {
    // 输入：version（版本号，如"v0.1.3"）；record_list（变更记录列表，如["规则1（新增）","规则2（修改）"]）
    // 输出：同步结果，将记录写入对应版本的“变更记录.md”
    let record_file_path = FORMAT("docs/knowledge_base/内部规范库/v0.1.0/version_changes/{}_变更记录.md", version);
    // 写入文件逻辑（模拟）
    WRITE_FILE(record_file_path, JOIN(record_list, "\n"));
    
    RETURN {
        "sync_status": "成功",
        "record_file_path": record_file_path,
        "record_count": LENGTH(record_list),
        "sync_time": CURRENT_TIME()
    };
}

// 6. 日志记录函数（关联生命周期管理日志目录）
FUNCTION record_lifecycle_log(flow_result, verify_result) {
    let log_content = {
        "log_id": GENERATE_UUID(),
        "rule_name": RULE_METADATA.rule_name,
        "status_type": flow_result.operation_content ? flow_result.operation_content.change_record.includes("新增") ? "active" : flow_result.operation_content.change_record.includes("修改") ? "modified" : "deprecated" : "",
        "flow_status": flow_result.flow_status,
        "verify_status": verify_result.is_compliant ? "合规" : "不合规",
        "record_time": CURRENT_TIME()
    };
    
    // 写入规范库日志目录
    WRITE_TO_LOG("docs/knowledge_base/内部规范库/v0.1.0/management/rule_lifecycle_management/logs/", log_content);
    RETURN log_content.log_id;
}