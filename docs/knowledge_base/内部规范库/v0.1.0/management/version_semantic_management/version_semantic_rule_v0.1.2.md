// 1. 规则元数据定义（不可修改，修改需走基准版本修改流程）
CONST RULE_METADATA = {
    "rule_name": "版本号语义化具体规则",  // 规则名称
    "rule_version": "v0.1.2",             // 生效版本
    "propose_time": "2025年（第一阶段改造期）",  // 提出时间
    "proposer": "开发者+AI",              // 提出人
    "background_desc": "原规则仅提及“结构清理升修订号”，未明确主/次/修订号具体变更条件，导致版本升级混乱，统一规则后确保版本号“语义清晰、可预测”，遵循Semantic Versioning 2.0.0适配中小型项目",  // 规则背景
    "applicable_scene": "新项目所有迭代的版本号确定、升级、验证全阶段，与第3条（基础版本管理流程）协同"  // 适用场景
};

// 2. 核心规则内容（结构化定义，可直接遍历解析）
// 2.1 版本号格式规则（强制）
CONST VERSION_FORMAT = {
    "format_template": "v{X}.{Y}.{Z}",  // X=主版本号，Y=次版本号，Z=修订号
    "format_requirement": "X、Y、Z均为非负整数，禁止使用小数（如v0.1.0.1）、字母（如v0.1.a）",
    "initial_version": "项目首次上线为v1.0.0，迭代中按规则升级（如v0.1.0→v0.1.1→v0.2.0）",
    "error_example": ["v0.1", "v0.1.0.1", "v0.1.a"],  // 不合规模例
    "correct_example": ["v0.1.0", "v1.2.3", "v2.0.0"]  // 合规示例
};

// 2.2 各版本号变更条件（强制，键值对结构，含条件/场景/示例）
CONST VERSION_UPGRADE_CONDITION = {
    "X": {  // 主版本号
        "upgrade_conditions": [
            "项目架构重大调整（如从FastAPI迁移到Django）",
            "不兼容的API变更（如删除核心接口、修改接口入参/出参格式，旧客户端无法使用）",
            "数据库表结构重构（如删除核心表、修改主键字段）"
        ],
        "scene_examples": [
            "后端框架从FastAPI改为Flask",
            "删除`/api/v1/user/info`接口",
            "用户表user_id从int改为uuid"
        ],
        "upgrade_example": ["v1.0.0→v2.0.0", "v0.3.0→v1.0.0"]
    },
    "Y": {  // 次版本号
        "upgrade_conditions": [
            "新增功能（如新增接口、新增页面、新增业务逻辑，不影响旧功能）",
            "兼容的API扩展（如给现有接口加可选参数、新增接口但不修改旧接口）",
            "数据库表新增字段（非主键，不影响旧查询）"
        ],
        "scene_examples": [
            "新增`/api/v1/user/register`接口",
            "给`/api/v1/user/info`加可选参数`detail=true`",
            "用户表新增`avatar_url`字段"
        ],
        "upgrade_example": ["v0.1.2→v0.2.0", "v1.3.5→v1.4.0"]
    },
    "Z": {  // 修订号
        "upgrade_conditions": [
            "结构清理（删除过期目录/文件、删除无用注释，无代码逻辑变更）",
            "BUG修复（不影响接口逻辑，如修复参数校验错误、修复返回格式错误，旧客户端无感知）",
            "文档更新（仅修改文档内容，无代码变更）",
            "依赖版本更新（如将requests从2.25.1更新到2.31.0，无功能影响）"
        ],
        "scene_examples": [
            "删除过期目录app/api/routes/",
            "修复`/ping`接口返回格式错误（少逗号）",
            "补充开发日志中的测试步骤",
            "更新poetry.lock中的依赖版本"
        ],
        "upgrade_example": ["v0.1.0→v0.1.1", "v2.0.3→v2.0.4"]
    }
};

// 2.3 禁止项（强制，数组结构，AI可拦截违规操作）
CONST VERSION_FORBIDDEN_OP = [
    {
        "operation": "跨层级升级",
        "description": "仅做结构清理（应升Z），不可从v0.1.0→v0.2.0（升Y）；仅新增功能（应升Y），不可从v0.1.0→v1.0.0（升X）",
        "error_example": "结构清理→v0.1.0→v0.2.0"
    },
    {
        "operation": "版本号回退",
        "description": "已发布v0.1.2，不可再发布v0.1.1（低版本），避免版本混乱",
        "error_example": "v0.1.2→v0.1.1"
    },
    {
        "operation": "版本号跳号",
        "description": "需按顺序升级，v0.1.0后应先到v0.1.1，再到v0.1.2，不可直接到v0.1.2",
        "error_example": "v0.1.0→v0.1.2"
    }
];

// 3. 落地执行流程（函数化定义，输入→处理→输出，覆盖版本判定全流程）
FUNCTION execute_version_semantic_flow(current_version, iteration_type, iteration_details) {
    // 输入：current_version（当前版本，如"v0.1.1"）；iteration_type（迭代类型，如"BUG修复"/"新增功能"/"架构调整"）；iteration_details（迭代详情，如"修复/ping接口返回格式错误"）
    // 输出：flow_result - 版本升级结果（含目标版本、理由、验证点）
    
    // 步骤1：解析当前版本（提取X、Y、Z）
    LET [X, Y, Z] = SPLIT(REMOVE_PREFIX(current_version, "v"), ".") → MAP TO INTEGER;
    IF LENGTH([X, Y, Z]) != 3 {
        RETURN {
            "flow_status": "失败",
            "reason": "当前版本格式错误，需符合" + VERSION_FORMAT.format_template,
            "timestamp": CURRENT_TIME()
        };
    }
    
    // 步骤2：匹配版本升级层级（X/Y/Z）
    LET target_level = "";
    LET upgrade_reason = "";
    // 匹配X（主版本号）
    IF iteration_type IN ["架构调整", "API不兼容变更", "数据库重构"] OR ANY(VERSION_UPGRADE_CONDITION.X.upgrade_conditions, cond => iteration_details.includes(cond)) {
        target_level = "X";
        upgrade_reason = "迭代详情含" + FILTER(VERSION_UPGRADE_CONDITION.X.upgrade_conditions, cond => iteration_details.includes(cond))[0] + "，符合X升级条件";
    }
    // 匹配Y（次版本号）
    ELSE IF iteration_type IN ["新增功能", "API扩展", "数据库加字段"] OR ANY(VERSION_UPGRADE_CONDITION.Y.upgrade_conditions, cond => iteration_details.includes(cond)) {
        target_level = "Y";
        upgrade_reason = "迭代详情含" + FILTER(VERSION_UPGRADE_CONDITION.Y.upgrade_conditions, cond => iteration_details.includes(cond))[0] + "，符合Y升级条件";
    }
    // 匹配Z（修订号）
    ELSE IF iteration_type IN ["结构清理", "BUG修复", "文档更新", "依赖更新"] OR ANY(VERSION_UPGRADE_CONDITION.Z.upgrade_conditions, cond => iteration_details.includes(cond)) {
        target_level = "Z";
        upgrade_reason = "迭代详情含" + FILTER(VERSION_UPGRADE_CONDITION.Z.upgrade_conditions, cond => iteration_details.includes(cond))[0] + "，符合Z升级条件";
    }
    ELSE {
        RETURN {
            "flow_status": "失败",
            "reason": "无法匹配迭代类型与版本层级，迭代详情：" + iteration_details,
            "timestamp": CURRENT_TIME()
        };
    }
    
    // 步骤3：计算目标版本（避免跨层级/回退/跳号）
    LET [target_X, target_Y, target_Z] = [X, Y, Z];
    IF target_level == "X" {
        target_X = X + 1;
        target_Y = 0;  // X升级时，Y、Z重置为0
        target_Z = 0;
    } ELSE IF target_level == "Y" {
        target_Y = Y + 1;
        target_Z = 0;  // Y升级时，Z重置为0
    } ELSE IF target_level == "Z" {
        target_Z = Z + 1;
    }
    LET target_version = FORMAT(VERSION_FORMAT.format_template, target_X, target_Y, target_Z);
    
    // 步骤4：检查是否违反禁止项
    LET forbidden_check = check_forbidden_op(current_version, target_version, target_level);
    IF forbidden_check.is_forbidden {
        RETURN {
            "flow_status": "失败",
            "reason": forbidden_check.reason,
            "timestamp": CURRENT_TIME()
        };
    }
    
    // 输出流程结果
    RETURN {
        "flow_status": "成功",
        "current_version": current_version,
        "target_version": target_version,
        "upgrade_level": target_level,
        "upgrade_reason": upgrade_reason,
        "next_action": "1. 在Todo文档“迭代目标”中标注版本号升级理由；2. 确保Git标签、代码版本、文档版本对齐为" + target_version,
        "timestamp": CURRENT_TIME()
    };
}

// 4. 辅助检查函数（禁止项检查+版本解析）
FUNCTION check_forbidden_op(current_version, target_version, target_level) {
    // 检查是否违反禁止项
    LET [curr_X, curr_Y, curr_Z] = SPLIT(REMOVE_PREFIX(current_version, "v"), ".") → MAP TO INTEGER;
    LET [tar_X, tar_Y, tar_Z] = SPLIT(REMOVE_PREFIX(target_version, "v"), ".") → MAP TO INTEGER;
    
    // 检查跨层级升级（如应升Z却升Y）
    IF (target_level == "Z" && (tar_Y > curr_Y || tar_X > curr_X)) {
        return {
            "is_forbidden": TRUE,
            "reason": "违反“禁止跨层级升级”：应升Z（修订号），实际升Y/X，当前版本" + current_version + "→目标版本" + target_version
        };
    }
    IF (target_level == "Y" && tar_X > curr_X) {
        return {
            "is_forbidden": TRUE,
            "reason": "违反“禁止跨层级升级”：应升Y（次版本号），实际升X，当前版本" + current_version + "→目标版本" + target_version
        };
    }
    
    // 检查版本回退（目标版本<当前版本）
    IF (tar_X < curr_X) || (tar_X == curr_X && tar_Y < curr_Y) || (tar_X == curr_X && tar_Y == curr_Y && tar_Z < curr_Z) {
        return {
            "is_forbidden": TRUE,
            "reason": "违反“禁止版本回退”：当前版本" + current_version + "→目标版本" + target_version + "（目标版本更低）"
        };
    }
    
    // 检查跳号（如Z从1→3，跳过2）
    IF (target_level == "Z" && tar_Z - curr_Z > 1) {
        return {
            "is_forbidden": TRUE,
            "reason": "违反“禁止版本跳号”：Z（修订号）从" + curr_Z + "→" + tar_Z + "，需按顺序升级（如1→2→3）"
        };
    }
    IF (target_level == "Y" && tar_Y - curr_Y > 1) {
        return {
            "is_forbidden": TRUE,
            "reason": "违反“禁止版本跳号”：Y（次版本号）从" + curr_Y + "→" + tar_Y + "，需按顺序升级"
        };
    }
    IF (target_level == "X" && tar_X - curr_X > 1) {
        return {
            "is_forbidden": TRUE,
            "reason": "违反“禁止版本跳号”：X（主版本号）从" + curr_X + "→" + tar_X + "，需按顺序升级"
        };
    }
    
    return {"is_forbidden": FALSE, "reason": ""};
}

// 5. 合规验证函数（针对规则中的2个场景测试）
FUNCTION verify_version_semantic(scene_type, current_version) {
    // 输入：scene_type（场景类型："scene1"修复/ping接口/"scene2"新增登录接口）；current_version（当前版本）
    // 输出：verify_result - 验证结果（含判定正确性）
    
    LET iteration_details = "";
    LET expected_level = "";
    LET expected_version = "";
    
    // 场景1：修复/ping接口返回格式错误
    IF scene_type == "scene1" {
        iteration_details = "修复/ping接口返回格式错误";
        expected_level = "Z";
        LET [X, Y, Z] = SPLIT(REMOVE_PREFIX(current_version, "v"), ".") → MAP TO INTEGER;
        expected_version = FORMAT(VERSION_FORMAT.format_template, X, Y, Z + 1);
    }
    // 场景2：新增用户登录接口
    ELSE IF scene_type == "scene2" {
        iteration_details = "新增用户登录接口（/api/v1/user/login）";
        expected_level = "Y";
        LET [X, Y, Z] = SPLIT(REMOVE_PREFIX(current_version, "v"), ".") → MAP TO INTEGER;
        expected_version = FORMAT(VERSION_FORMAT.format_template, X, Y + 1, 0);
    }
    
    // 调用执行流程获取实际结果
    LET flow_result = execute_version_semantic_flow(current_version, "", iteration_details);
    LET is_correct = (flow_result.flow_status == "成功" && flow_result.upgrade_level == expected_level && flow_result.target_version == expected_version);
    
    // 输出验证结果
    RETURN {
        "scene_type": scene_type,
        "iteration_details": iteration_details,
        "current_version": current_version,
        "expected_result": {
            "upgrade_level": expected_level,
            "target_version": expected_version
        },
        "actual_result": flow_result.flow_status == "成功" ? {
            "upgrade_level": flow_result.upgrade_level,
            "target_version": flow_result.target_version
        } : "判定失败（" + flow_result.reason + "）",
        "is_correct": is_correct,
        "verify_time": CURRENT_TIME()
    };
}

// 6. 日志记录函数（关联版本语义管理日志目录）
FUNCTION record_version_semantic_log(flow_result, scene_verify_result) {
    let log_content = {
        "log_id": GENERATE_UUID(),
        "rule_name": RULE_METADATA.rule_name,
        "record_time": CURRENT_TIME(),
        "flow_result": flow_result.flow_status == "成功" ? flow_result : "流程执行失败：" + flow_result.reason,
        "scene_verify_result": scene_verify_result.is_correct ? "场景验证正确" : "场景验证错误（" + scene_verify_result.actual_result + "）"
    };
    
    // 写入规范库日志目录（与规则存储路径关联）
    WRITE_TO_LOG("docs/knowledge_base/内部规范库/v0.1.0/management/version_semantic_management/logs/", log_content);
    RETURN log_content.log_id;
}