// 1. 规则元数据定义（不可修改，修改需走基准版本修改流程）
CONST RULE_METADATA = {
    "rule_name": "需求歧义研判前置",  // 规则名称
    "rule_version": "v0.1.0",        // 生效版本
    "propose_time": "首次迭代需求描述偏差后",  // 提出时间
    "proposer": "AI（基于开发者反馈优化）",   // 提出人
    "background_desc": "解决「需求未明确路径/边界导致文档返工」问题，从源头降低沟通成本",  // 规则背景
    "applicable_scene": "新项目所有迭代需求接收后、版本确认前"  // 适用场景
};

// 2. 核心规则内容（研判时机+研判要点，结构化定义）
// 2.1 研判时机常量（触发节点）
CONST JUDGMENT_TRIGGER = "开发者提出迭代需求后，执行「版本确认」动作前";

// 2.2 研判核心要点（4要点，键值对结构，可直接遍历解析）
CONST JUDGMENT_KEY_POINTS = {
    "point_1": {
        "key": "操作对象",
        "requirement": "需明确完整路径（如「app/api/routes/v2/」，非「routes目录」）",
        "error_case": "仅描述「删除routes目录」（无完整路径）",
        "correct_case": "删除二级目录「app/api/routes/」"
    },
    "point_2": {
        "key": "操作边界",
        "requirement": "需明确「不影响的范围」（如「不涉及app/api/v1/」）",
        "error_case": "仅描述「修改routes目录」（无边界）",
        "correct_case": "修改「app/api/routes/」，不影响「app/api/v1/」「app/utils/」"
    },
    "point_3": {
        "key": "目标状态",
        "requirement": "需对齐项目结构目标（如「符合新项目规范库/management/路径结构」）",
        "error_case": "仅描述「整理需求文档」（无状态标准）",
        "correct_case": "整理需求文档，确保符合「新项目规范库/management/requirement/」路径结构"
    },
    "point_4": {
        "key": "版本预期",
        "requirement": "需符合语义化版本规则（如「迭代至v0.1.1」，非「更新版本」）",
        "error_case": "仅描述「更新需求版本」（无具体版本）",
        "correct_case": "需求迭代后版本更新为「v0.1.1」，符合语义化版本规则"
    }
};

// 3. 落地执行流程（函数化定义，输入→处理→输出，可直接映射为代码步骤）
FUNCTION execute_judgment_flow(developer_requirement) {
    // 输入：developer_requirement - 开发者提出的迭代需求（字符串/JSON）
    // 输出：judgment_result - 研判结果（含「是否通过」「偏差点」「下一步动作」）
    
    // 步骤1：接收需求输入
    INPUT requirement = developer_requirement;
    
    // 步骤2：执行4要点研判（遍历JUDGMENT_KEY_POINTS，逐一校验）
    LET ambiguity_points = [];  // 存储歧义点
    FOR EACH (point IN JUDGMENT_KEY_POINTS) {
        LET is_compliant = check_compliance(requirement, point.requirement);
        IF is_compliant == FALSE {
            PUSH ambiguity_points, {
                "point_key": point.key,
                "missing_content": point.requirement,
                "error_case_ref": point.error_case
            };
        }
    }
    
    // 步骤3：生成研判结果
    LET judgment_result = {};
    IF LENGTH(ambiguity_points) == 0 {
        // 无歧义：进入版本确认
        judgment_result = {
            "is_passed": TRUE,
            "ambiguity_points": [],
            "next_action": "执行「版本号确认」流程（参考版本管理规则）",
            "timestamp": CURRENT_TIME()
        };
    } ELSE {
        // 有歧义：要求补充
        judgment_result = {
            "is_passed": FALSE,
            "ambiguity_points": ambiguity_points,
            "next_action": "向开发者反馈歧义点，要求补充「" + JOIN(ambiguity_points.point_key, ",") + "」相关信息",
            "timestamp": CURRENT_TIME()
        };
    }
    
    // 输出研判结果
    RETURN judgment_result;
}

// 4. 合规验证函数（验证需求是否符合规则，可直接调用）
FUNCTION verify_compliance(final_requirement) {
    // 输入：final_requirement - 开发者补充后的最终需求（字符串/JSON）
    // 输出：verify_result - 验证结果（布尔值+验证维度）
    
    // 验证维度1：需求描述完整性（是否包含4要点核心信息）
    LET is_complete = TRUE;
    FOR EACH (point IN JUDGMENT_KEY_POINTS) {
        IF CONTAINS(final_requirement, point.requirement) == FALSE {
            is_complete = FALSE;
            BREAK;
        }
    }
    
    // 验证维度2：返工率监测（长期验证，需关联文档修改日志）
    LET rework_logs = GET_DOC_REWORK_LOGS(final_requirement.related_doc_id);
    LET has_rework = FALSE;
    FOR EACH (log IN rework_logs) {
        IF log.reason IN ["路径偏差", "边界模糊", "目标状态不明确"] {
            has_rework = TRUE;
            BREAK;
        }
    }
    
    // 输出验证结果
    RETURN {
        "is_compliant": is_complete AND (has_rework == FALSE),
        "verify_dimensions": {
            "description_completeness": is_complete,
            "rework_rate": has_rework ? "存在返工" : "无返工"
        },
        "verify_time": CURRENT_TIME()
    };
}

// 5. 辅助工具函数（可选调用，用于日志记录）
FUNCTION record_judgment_log(judgment_result, operator) {
    // 输入：judgment_result - 研判结果，operator - 执行人（AI/开发者）
    // 输出：log_id - 日志ID（用于追溯）
    
    LET log_content = {
        "log_id": GENERATE_UUID(),
        "rule_name": RULE_METADATA.rule_name,
        "rule_version": RULE_METADATA.rule_version,
        "judgment_result": judgment_result,
        "operator": operator,
        "create_time": CURRENT_TIME()
    };
    
    // 写入日志库（关联新项目规范库日志路径）
    WRITE_TO_LOG("management/requirement/pre_judgment/logs/", log_content);
    
    RETURN log_content.log_id;
}