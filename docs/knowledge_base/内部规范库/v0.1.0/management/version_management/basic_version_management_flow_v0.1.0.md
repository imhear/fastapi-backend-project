// 1. 规则元数据定义（不可修改，修改需走基准版本修改流程）
CONST RULE_METADATA = {
    "rule_name": "基础版本管理流程",  // 规则名称
    "rule_version": "v0.1.0",        // 生效版本
    "propose_time": "迭代启动初期",   // 提出时间
    "proposer": "开发者+AI",         // 提出人
    "background_desc": "解决「迭代无标准流程、文档散放」问题，建立「计划→执行→归档」闭环，确保迭代可追溯、文档有序",  // 规则背景
    "applicable_scene": "新项目所有迭代管理阶段（从迭代启动到归档全链路）"  // 适用场景
};

// 2. 核心规则内容（结构化定义，可直接遍历解析）
// 2.1 核心流程（全闭环步骤，数组结构，AI可按顺序执行）
CONST CORE_FLOW = [
    {"step": 1, "name": "版本号确认", "action": "明确迭代版本号（如v0.1.0）及迭代类型", "output": "版本号+迭代类型文档"},
    {"step": 2, "name": "目录创建", "action": "按版本号创建专属目录（如docs/v0.1.0/）", "output": "版本专属目录路径"},
    {"step": 3, "name": "todo文档生成", "action": "编写迭代待办清单，含「任务+负责人+截止时间」", "output": "xxx版本_todo.md"},
    {"step": 4, "name": "devlog文档生成", "action": "记录迭代开发日志，含「每日进展+问题」", "output": "xxx版本_devlog.md"},
    {"step": 5, "name": "发布说明生成", "action": "编写版本发布说明，含「更新内容+影响范围」", "output": "xxx版本_发布说明.md"},
    {"step": 6, "name": "行动方案生成", "action": "制定迭代执行方案，含「步骤+验证标准」", "output": "xxx版本_行动方案.md"},
    {"step": 7, "name": "执行落地", "action": "按行动方案推进，每步验证结果（如目录创建后检查路径）", "output": "执行结果报告"},
    {"step": 8, "name": "归档闭环", "action": "将版本目录整体迁移至docs/guide/version/", "output": "归档路径+完成通知"}
];

// 2.2 版本号规则（语义化版本，键值对明确升级逻辑）
CONST VERSION_RULE = {
    "format": "X.Y.Z（语义化版本，X为主版本号，Y为次版本号，Z为修订号）",
    "upgrade_scenario": {
        "Z升级（修订号）": "仅做结构清理、BUG修复，无新功能",
        "Y升级（次版本号）": "新增功能，不破坏原有结构",
        "X升级（主版本号）": "重大重构，可能破坏原有兼容性（当前迭代暂不涉及）"
    },
    "example": {"结构清理": "v0.1.0→v0.1.1", "功能新增": "v0.1.1→v0.2.0"}
};

// 2.3 文档核心要求（必填要素，AI可检查文档完整性）
CONST DOC_REQUIREMENT = {
    "mandatory_elements": ["版本号", "核心目标", "操作对象"],  // 所有文档必须包含
    "required_docs": ["todo文档", "devlog文档", "发布说明", "行动方案"],  // 每个迭代必须生成的4类文档
    "error_case": "仅写「迭代待办」（缺失版本号+核心目标）",
    "correct_case": "v0.1.0版本_todo.md（含版本号），内容含「核心目标：清理过期目录；操作对象：app/api/old_routes/」"
};

// 3. 落地执行流程（函数化定义，输入→处理→输出，覆盖全闭环）
FUNCTION execute_version_management_flow(iteration_type, target_version) {
    // 输入：iteration_type（迭代类型："结构清理"/"功能新增"）；target_version（目标版本号：如"v0.1.0"）
    // 输出：flow_result - 流程执行结果（含每步状态、输出物、下一步动作）
    
    // 步骤1：初始化流程状态
    LET flow_status = {};
    FOR EACH (step IN CORE_FLOW) {
        flow_status[step.name] = {"status": "未执行", "output": ""};
    }
    
    // 步骤2：按CORE_FLOW顺序执行（示例执行前3步，完整逻辑可遍历执行）
    // 2.1 执行"版本号确认"（step1）
    flow_status["版本号确认"].status = "执行中";
    LET version_confirm_output = FORMAT("版本号：{}，迭代类型：{}", target_version, iteration_type);
    flow_status["版本号确认"].output = version_confirm_output;
    flow_status["版本号确认"].status = "已完成";
    
    // 2.2 执行"目录创建"（step2）
    flow_status["目录创建"].status = "执行中";
    LET dir_path = FORMAT("docs/{}", target_version);
    LET dir_create_result = CREATE_DIR(dir_path);  // 调用目录创建函数
    IF dir_create_result.success == TRUE {
        flow_status["目录创建"].output = dir_path;
        flow_status["目录创建"].status = "已完成";
    } ELSE {
        flow_status["目录创建"].output = "创建失败：" + dir_create_result.error;
        flow_status["目录创建"].status = "失败";
        RETURN {"flow_result": "中断", "error_step": "目录创建", "reason": dir_create_result.error};
    }
    
    // 2.3 执行"文档生成"（step3-step6，批量生成4类文档）
    LET required_docs_output = [];
    FOR EACH (doc_type IN DOC_REQUIREMENT.required_docs) {
        LET doc_name = FORMAT("{}_版本_{}.md", target_version, doc_type.replace("文档", ""));
        LET doc_content = FORMAT("版本号：{}；核心目标：{}；操作对象：{}", target_version, "迭代核心目标", "迭代操作对象");
        LET doc_create_result = CREATE_DOC(dir_path + "/" + doc_name, doc_content);  // 调用文档创建函数
        IF doc_create_result.success == TRUE {
            PUSH required_docs_output, doc_name;
            flow_status[doc_type.replace("文档", "文档生成")].status = "已完成";
            flow_status[doc_type.replace("文档", "文档生成")].output = doc_name;
        }
    }
    
    // 步骤3：生成流程结果
    LET completed_steps = FILTER(flow_status, step => step.status == "已完成");
    LET flow_result = {
        "current_status": LENGTH(completed_steps) == LENGTH(CORE_FLOW) ? "全流程完成" : "部分完成",
        "completed_steps": EXTRACT(completed_steps, "name"),
        "outputs": {
            "版本确认结果": flow_status["版本号确认"].output,
            "目录路径": flow_status["目录创建"].output,
            "生成文档清单": required_docs_output
        },
        "next_action": LENGTH(completed_steps) < 7 ? "执行「执行落地」步骤，验证每步结果" : "执行「归档闭环」步骤，迁移至docs/guide/version/",
        "timestamp": CURRENT_TIME()
    };
    
    // 输出流程结果
    RETURN flow_result;
}

// 4. 合规验证函数（验证流程/文档/版本对齐，可直接调用）
FUNCTION verify_version_compliance(target_version, git_tag, doc_path) {
    // 输入：target_version（目标版本号）；git_tag（Git仓库标签）；doc_path（版本文档路径）
    // 输出：verify_result - 验证结果（布尔值+多维度验证）
    
    // 验证维度1：流程完整性（检查8个核心步骤是否都执行）
    LET flow_record = GET_FLOW_RECORD(target_version);  // 获取流程执行记录
    LET completed_steps = FILTER(flow_record, step => step.status == "已完成");
    let is_flow_complete = LENGTH(completed_steps) == 8;
    
    // 验证维度2：文档完整性（检查4类必填文档是否存在）
    let existing_docs = LIST_DIR(doc_path);  // 列出目录下所有文档
    let missing_docs = [];
    FOR EACH (required_doc IN DOC_REQUIREMENT.required_docs) {
        let doc_pattern = FORMAT("{}_版本_{}", target_version, required_doc.replace("文档", ""));
        let is_exist = ANY(existing_docs, doc => doc.includes(doc_pattern));
        IF !is_exist {
            PUSH(missing_docs, required_doc);
        }
    }
    let is_doc_complete = LENGTH(missing_docs) == 0;
    
    // 验证维度3：版本对齐（Git标签与目标版本号一致）
    let is_version_aligned = (git_tag == target_version);
    
    // 输出验证结果
    RETURN {
        "is_final_compliant": is_flow_complete && is_doc_complete && is_version_aligned,
        "verify_dimensions": {
            "流程完整性": is_flow_complete ? "8个步骤全完成" : "缺失步骤：" + EXTRACT(FILTER(flow_record, s => s.status != "已完成"), "name"),
            "文档完整性": is_doc_complete ? "4类文档全存在" : "缺失文档：" + JOIN(missing_docs, "、"),
            "版本对齐": is_version_aligned ? "Git标签与版本号一致" : "不一致（Git标签：" + git_tag + "，目标版本：" + target_version + "）"
        },
        "verify_time": CURRENT_TIME(),
        "doc_path": doc_path
    };
}

// 5. 辅助工具函数（批量流程管理+日志记录）
FUNCTION batch_execute_version_flow(iteration_list) {
    // 输入：iteration_list（迭代列表，含"version"/"type"/"target"）
    // 输出：batch_result - 批量执行结果
    let success_list = [];
    let fail_list = [];
    
    FOR EACH (iter IN iteration_list) {
        let flow_result = execute_version_management_flow(iter.type, iter.version);
        IF flow_result.current_status == "全流程完成" || flow_result.current_status == "部分完成" {
            PUSH(success_list, {
                "version": iter.version,
                "status": "执行成功",
                "output": flow_result.outputs
            });
        } ELSE {
            PUSH(fail_list, {
                "version": iter.version,
                "status": "执行失败",
                "reason": flow_result.reason
            });
        }
    }
    
    // 记录批量日志
    record_version_log(success_list, fail_list);
    RETURN {
        "batch_time": CURRENT_TIME(),
        "total_count": LENGTH(iteration_list),
        "success_count": LENGTH(success_list),
        "fail_count": LENGTH(fail_list),
        "details": {"success": success_list, "fail": fail_list}
    };
}

// 6. 日志记录函数（关联版本管理日志目录）
FUNCTION record_version_log(success_list, fail_list) {
    let log_content = {
        "log_id": GENERATE_UUID(),
        "rule_name": RULE_METADATA.rule_name,
        "batch_time": CURRENT_TIME(),
        "success_count": LENGTH(success_list),
        "fail_count": LENGTH(fail_list),
        "fail_reasons": EXTRACT(fail_list, "reason")
    };
    
    // 写入规范库日志目录（与规则存储路径关联）
    WRITE_TO_LOG("docs/knowledge_base/内部规范库/v0.1.0/management/version_management/logs/", log_content);
    RETURN log_content.log_id;
}