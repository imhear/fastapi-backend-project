// 1. 规则元数据定义（不可修改，修改需走基准版本修改流程）
CONST RULE_METADATA = {
    "rule_name": "迭代核心标识命名标准",  // 规则名称
    "rule_version": "v0.1.2",             // 生效版本
    "propose_time": "2025年（第一阶段改造期）",  // 提出时间
    "proposer": "开发者+AI",              // 提出人
    "background_desc": "原“迭代核心标识”描述自由（如“删除目录”“清理文件”），导致文档检索时需多次匹配，统一“动词-对象(范围)”格式后提升检索效率，降低识别成本，与第6条（发布说明命名）、第7条（中文标识）协同",  // 规则背景
    "applicable_scene": "新项目所有迭代的需求提出、Todo/Devlog/行动方案文档标题生成、迭代标识检索全场景，新文档强制遵循，历史文档暂不修改"  // 适用场景
};

// 2. 核心规则内容（结构化定义，可直接遍历解析）
// 2.1 强制命名格式（动词-对象(范围)，明确各组成部分要求）
CONST MANDATORY_NAMING_FORMAT = {
    "format_template": "{verb}-{object}({scope})",  // 核心格式模板
    "component_requirements": {
        "verb": {  // 仅允许4个明确动词，禁止模糊词
            "allow_list": ["删除", "新增", "修复", "更新"],
            "forbid_list": ["处理", "优化", "调整", "清理", "维护"],
            "requirement": "必须从allow_list中选择，不可自定义动词"
        },
        "object": {  // 明确动作对象，避免模糊
            "allow_type": ["目录", "文件", "接口", "功能", "字段", "依赖"],
            "requirement": "需包含具体属性（如“过期目录”而非“目录”，“ping接口”而非“接口”）"
        },
        "scope": {  // 必须补充范围，禁止省略
            "allow_format": ["路径（如app_api_routes_）", "接口地址（如/api/v1/user/register）", "标识（如v0.1.2_）"],
            "requirement": "不可为空，需明确动作覆盖的具体范围，避免仅写“( )”"
        }
    },
    "separator_requirement": "动词与对象间用“-”连接，对象与范围间用“(”“)”包裹，不可用其他符号（如“_”“/”）"
};

// 2.2 正确/错误示例（结构化呈现，便于AI匹配校验）
CONST NAMING_EXAMPLES = {
    "correct": [
        {
            "scene": "删除场景",
            "identifier": "删除-过期目录(app_api_routes_、app_models_)",
            "match_analysis": "verb=删除（在allow_list），object=过期目录（含具体属性），scope=app_api_routes_、app_models_（范围明确）"
        },
        {
            "scene": "新增场景",
            "identifier": "新增-用户注册接口(/api/v1/user/register)",
            "match_analysis": "verb=新增（在allow_list），object=用户注册接口（含具体属性），scope=/api/v1/user/register（范围明确）"
        },
        {
            "scene": "修复场景",
            "identifier": "修复-ping接口返回格式错误",
            "match_analysis": "verb=修复（在allow_list），object=ping接口返回格式错误（含具体属性），scope=默认覆盖该接口（场景允许简化范围）"
        }
    ],
    "incorrect": [
        {
            "identifier": "清理目录",
            "error_reason": "verb=清理（在forbid_list），scope=省略（未补充具体目录范围）"
        },
        {
            "identifier": "新增接口",
            "error_reason": "object=接口（无具体属性），scope=省略（未补充接口地址/标识）"
        },
        {
            "identifier": "处理-文件()",
            "error_reason": "verb=处理（在forbid_list），scope=空（仅写“()”无实际内容）"
        }
    ]
};

// 2.3 落地范围要求（新文档强制，历史文档暂不修改）
CONST IMPLEMENTATION_SCOPE = {
    "mandatory_targets": [
        "迭代需求文档中的“核心标识”字段",
        "Todo文档标题（如“v0.1.2 迭代：删除-过期目录(app_api_routes_)_待办清单_20251101.md”）",
        "Devlog文档标题（如“v0.1.2 迭代：新增-用户注册接口(/api/v1/user/register)_开发日志_20251101.md”）",
        "行动方案文档标题"
    ],
    "exempt_targets": "历史文档（v0.1.2之前生成的文档）暂不修改，降低改造成本",
    "coordination_rule": "与第7条“文档英文标识改中文”协同——文档标题中的核心标识需用中文，与中文标识（待办清单/开发日志）适配"
};

// 3. 落地执行流程（函数化定义，输入→处理→输出，覆盖标识生成与文档标题）
FUNCTION execute_core_identifier_flow(verb, object, scope, version, doc_type) {
    // 输入：verb（动词）；object（对象）；scope（范围）；version（版本号，如“0.1.2”）；doc_type（文档类型，如“待办清单”“开发日志”）
    // 输出：flow_result - 核心标识与文档标题生成结果（含合规性校验）
    
    // 步骤1：核心标识格式校验（基于component_requirements）
    let validation_result = validate_identifier_format(verb, object, scope);
    if (!validation_result.is_valid) {
        return {
            "flow_status": "失败",
            "reason": "核心标识格式校验不通过：" + JOIN(validation_result.error_reasons, "；"),
            "timestamp": CURRENT_TIME()
        };
    }
    
    // 步骤2：生成合规核心标识
    let core_identifier = FORMAT(MANDATORY_NAMING_FORMAT.format_template, verb, object, scope);
    
    // 步骤3：生成文档标题（与第6条、第7条协同）
    let doc_title = FORMAT("v{version} 迭代：{core_identifier}_{doc_type}_{date}.md", 
        version, core_identifier, doc_type, GET_CURRENT_DATE("YYYYMMDD"));  // GET_CURRENT_DATE为获取当前日期函数
    
    // 输出结果
    return {
        "flow_status": "成功",
        "core_identifier": core_identifier,
        "doc_title": doc_title,
        "validation_details": validation_result,
        "next_action": "1. 将核心标识填入迭代需求文档；2. 按生成的doc_title创建新文档",
        "timestamp": CURRENT_TIME()
    };
}

// 4. 合规验证函数（核心标识格式校验，可直接调用）
FUNCTION validate_identifier_format(verb, object, scope) {
    // 输入：verb（动词）；object（对象）；scope（范围）
    // 输出：validation_result - 格式校验结果（含是否合规、错误原因）
    
    let error_reasons = [];
    let is_valid = true;
    
    // 校验动词（是否在allow_list，不在forbid_list）
    if (!IN_ARRAY(verb, MANDATORY_NAMING_FORMAT.component_requirements.verb.allow_list)) {
        error_reasons.push("动词“" + verb + "”不在允许列表（仅允许" + JOIN(MANDATORY_NAMING_FORMAT.component_requirements.verb.allow_list, "、") + "）");
        is_valid = false;
    }
    if (IN_ARRAY(verb, MANDATORY_NAMING_FORMAT.component_requirements.verb.forbid_list)) {
        error_reasons.push("动词“" + verb + "”为禁止使用的模糊词");
        is_valid = false;
    }
    
    // 校验对象（是否含具体属性，避免模糊）
    let is_object_vague = true;
    FOR EACH (type IN MANDATORY_NAMING_FORMAT.component_requirements.object.allow_type) {
        if (object.includes(type) && object.length > type.length) {  // 如“过期目录”含“目录”且长度更长（非仅“目录”）
            is_object_vague = false;
            break;
        }
    }
    if (is_object_vague) {
        error_reasons.push("对象“" + object + "”模糊，需包含具体属性（如“过期目录”而非“目录”）");
        is_valid = false;
    }
    
    // 校验范围（是否为空，是否符合格式）
    if (TRIM(scope) === "" || TRIM(scope) === "()") {
        error_reasons.push("范围不可省略，需补充具体路径/接口地址/标识（如app_api_routes_）");
        is_valid = false;
    }
    
    return {
        "is_valid": is_valid,
        "error_reasons": error_reasons,
        "valid_details": is_valid ? {
            "verb": "合规（在允许列表）",
            "object": "合规（含具体属性）",
            "scope": "合规（范围明确）"
        } : {}
    };
}

// 5. 辅助工具函数（文档标题批量生成+日志记录）
FUNCTION batch_generate_doc_titles(identifier_list, version) {
    // 输入：identifier_list（核心标识列表，含verb/object/scope/doc_type）；version（版本号）
    // 输出：batch_result - 批量生成结果
    let compliant_list = [];
    let non_compliant_list = [];
    
    FOR EACH (item IN identifier_list) {
        let flow_result = execute_core_identifier_flow(item.verb, item.object, item.scope, version, item.doc_type);
        if (flow_result.flow_status === "成功") {
            PUSH(compliant_list, {
                "core_identifier": flow_result.core_identifier,
                "doc_title": flow_result.doc_title,
                "doc_type": item.doc_type
            });
        } else {
            PUSH(non_compliant_list, {
                "input": item,
                "reason": flow_result.reason
            });
        }
    }
    
    // 记录批量日志
    record_identifier_log(compliant_list, non_compliant_list);
    return {
        "batch_time": CURRENT_TIME(),
        "total_count": LENGTH(identifier_list),
        "compliant_count": LENGTH(compliant_list),
        "non_compliant_count": LENGTH(non_compliant_list),
        "details": { "compliant": compliant_list, "non_compliant": non_compliant_list }
    };
}

// 6. 日志记录函数（关联迭代标识管理日志目录）
FUNCTION record_identifier_log(compliant_list, non_compliant_list) {
    let log_content = {
        "log_id": GENERATE_UUID(),
        "rule_name": RULE_METADATA.rule_name,
        "batch_time": CURRENT_TIME(),
        "compliant_count": LENGTH(compliant_list),
        "non_compliant_count": LENGTH(non_compliant_list),
        "non_compliant_reasons": EXTRACT(non_compliant_list, "reason")
    };
    
    // 写入规范库日志目录（与规则存储路径关联）
    WRITE_TO_LOG("docs/knowledge_base/内部规范库/v0.1.0/management/iteration_identifier_management/logs/", log_content);
    RETURN log_content.log_id;
}