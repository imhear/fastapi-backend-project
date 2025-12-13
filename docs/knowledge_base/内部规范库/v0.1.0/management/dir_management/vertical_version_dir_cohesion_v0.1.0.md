// 1. 规则元数据定义（不可修改，修改需走基准版本修改流程）
CONST RULE_METADATA = {
    "rule_name": "垂直版本目录内聚",  // 规则名称
    "rule_version": "v0.1.0",         // 生效版本
    "propose_time": "v0.1.0→v0.1.1 迭代前",  // 提出时间
    "proposer": "开发者",             // 提出人
    "background_desc": "解决「同版本文档分散在不同类型目录（如docs/todo/、docs/devlog/），检索不便」问题，实现单版本所有文档的目录内聚",  // 规则背景
    "applicable_scene": "新项目所有版本迭代的目录创建、文档存放、归档全阶段"  // 适用场景
};

// 2. 核心规则内容（结构化定义，可直接遍历解析）
// 2.1 临时目录结构（迭代中使用，明确层级与子目录）
CONST TEMP_DIR_STRUCTURE = {
    "root_dir_template": "docs/v{version}/",  // 版本根目录模板（如docs/v0.1.0/）
    "required_subdirs": ["todo/", "devlog/", "action_plan/"],  // 必须包含的子目录
    "root_dir_docs": ["发布说明.md"],  // 根目录直接存放的文档（非子目录内）
    "example": "docs/v0.1.0/ → 包含 todo/、devlog/、action_plan/ 及 v0.1.0_发布说明.md"
};

// 2.2 归档逻辑（迭代后整体移动，不拆分）
CONST ARCHIVE_LOGIC = {
    "source_dir_template": TEMP_DIR_STRUCTURE.root_dir_template,  // 源目录（临时目录）
    "target_dir_template": "docs/guide/version/v{version}/",  // 目标目录（归档目录）
    "move_command_template": "mv {source_dir} {target_dir}",  // 移动命令模板
    "requirement": "整体移动整个版本目录，不拆分子目录或文档（如不单独移动todo/）"
};

// 2.3 禁止操作（明确不可执行的动作，AI可拦截）
CONST FORBIDDEN_OPERATIONS = [
    "拆分同版本文档至不同目录（如将v0.1.0的todo文档移至docs/todo/，devlog移至docs/devlog/）",
    "删除版本根目录下的required_subdirs（如删除v0.1.0/todo/）",
    "归档时仅移动部分子目录/文档（如只移动action_plan/，不移动devlog/）"
];

// 3. 落地执行流程（函数化定义，输入→处理→输出，覆盖目录生命周期）
FUNCTION execute_dir_cohesion_flow(version) {
    // 输入：version - 版本号（如"0.1.0"）
    // 输出：flow_result - 流程执行结果（含目录创建、文档存放、归档状态）
    
    // 步骤1：初始化路径变量
    LET root_dir = FORMAT(TEMP_DIR_STRUCTURE.root_dir_template, version);
    LET subdirs = MAP(TEMP_DIR_STRUCTURE.required_subdirs, dir => root_dir + dir);
    
    // 步骤2：创建临时目录结构（含根目录+子目录）
    LET dir_create_status = {};
    // 2.1 创建根目录
    dir_create_status["root_dir"] = CREATE_DIR(root_dir);  // 调用目录创建函数
    // 2.2 创建子目录
    FOR EACH (subdir IN subdirs) {
        let subdir_name = GET_DIR_NAME(subdir);  // 提取子目录名（如"todo"）
        dir_create_status[subdir_name] = CREATE_DIR(subdir);
    }
    
    // 步骤3：检查目录创建结果
    LET failed_dirs = FILTER(dir_create_status, item => item.success == FALSE);
    IF LENGTH(failed_dirs) > 0 {
        RETURN {
            "flow_status": "目录创建失败",
            "failed_details": MAP(failed_dirs, (v, k) => k + "：" + v.error),
            "timestamp": CURRENT_TIME()
        };
    }
    
    // 步骤4：文档存放指引（输出预期路径）
    LET doc_placement_guide = {
        "todo文档路径": subdirs[0] + "{version}_todo.md",
        "devlog文档路径": subdirs[1] + "{version}_devlog.md",
        "行动方案路径": subdirs[2] + "{version}_action_plan.md",
        "发布说明路径": root_dir + "{version}_发布说明.md"
    };
    
    // 步骤5：归档准备（输出移动命令）
    LET source_dir = root_dir;
    LET target_dir = FORMAT(ARCHIVE_LOGIC.target_dir_template, version);
    LET archive_command = FORMAT(ARCHIVE_LOGIC.move_command_template, source_dir, target_dir);
    
    // 输出流程结果
    RETURN {
        "flow_status": "目录创建成功，待文档存放与归档",
        "created_dirs": {
            "root_dir": root_dir,
            "subdirs": subdirs
        },
        "doc_placement_guide": doc_placement_guide,
        "archive_command": archive_command,
        "next_action": "按指引存放文档，迭代结束后执行归档命令",
        "timestamp": CURRENT_TIME()
    };
}

// 4. 合规验证函数（验证目录结构与归档完整性）
FUNCTION verify_dir_cohesion(version) {
    // 输入：version - 版本号（如"0.1.0"）
    // 输出：verify_result - 验证结果（临时目录+归档目录双维度）
    
    // 验证维度1：临时目录结构合规性（迭代中）
    LET temp_root = FORMAT(TEMP_DIR_STRUCTURE.root_dir_template, version);
    LET temp_subdirs = MAP(TEMP_DIR_STRUCTURE.required_subdirs, dir => temp_root + dir);
    // 检查根目录存在
    let is_root_exist = DIR_EXISTS(temp_root);
    // 检查子目录存在
    let missing_subdirs = [];
    FOR EACH (subdir IN temp_subdirs) {
        IF !DIR_EXISTS(subdir) {
            PUSH(missing_subdirs, subdir);
        }
    }
    // 检查根目录文档存在
    let root_doc = temp_root + version + "_" + TEMP_DIR_STRUCTURE.root_dir_docs[0];
    let is_root_doc_exist = FILE_EXISTS(root_doc);
    
    // 验证维度2：归档目录结构合规性（迭代后）
    let archive_root = FORMAT(ARCHIVE_LOGIC.target_dir_template, version);
    let is_archive_complete = FALSE;
    let archive_check_note = "未执行归档或归档目录不存在";
    IF DIR_EXISTS(archive_root) {
        // 归档目录存在时，检查结构与临时目录一致
        let archive_subdirs = MAP(TEMP_DIR_STRUCTURE.required_subdirs, dir => archive_root + dir);
        let archive_subdirs_exist = EVERY(archive_subdirs, dir => DIR_EXISTS(dir));
        let archive_root_doc = archive_root + version + "_" + TEMP_DIR_STRUCTURE.root_dir_docs[0];
        let is_archive_doc_exist = FILE_EXISTS(archive_root_doc);
        is_archive_complete = archive_subdirs_exist && is_archive_doc_exist;
        archive_check_note = is_archive_complete ? "归档结构与临时目录一致" : "归档结构缺失子目录或文档";
    }
    
    // 输出验证结果
    RETURN {
        "is_temp_compliant": is_root_exist && LENGTH(missing_subdirs) == 0 && is_root_doc_exist,
        "is_archive_compliant": is_archive_complete,
        "verify_dimensions": {
            "临时目录根目录": is_root_exist ? "存在" : "不存在",
            "临时目录子目录": LENGTH(missing_subdirs) == 0 ? "全存在" : "缺失：" + JOIN(missing_subdirs, "、"),
            "临时目录根文档": is_root_doc_exist ? "存在（" + root_doc + "）" : "不存在",
            "归档目录完整性": archive_check_note
        },
        "verify_time": CURRENT_TIME()
    };
}

// 5. 辅助工具函数（禁止操作拦截+日志记录）
FUNCTION intercept_forbidden_ops(operation, version) {
    // 输入：operation - 待执行操作描述；version - 关联版本号
    // 输出：intercept_result - 拦截结果（是否禁止操作）
    
    // 检查操作是否在禁止列表中
    let is_forbidden = ANY(FORBIDDEN_OPERATIONS, op => operation.includes(op));
    IF is_forbidden {
        // 记录拦截日志
        record_intercept_log(operation, version, "拦截成功");
        RETURN {
            "is_allowed": FALSE,
            "reason": "操作违反垂直目录内聚规则，禁止：" + FILTER(FORBIDDEN_OPERATIONS, op => operation.includes(op))[0],
            "suggestion": "请按规则执行整体目录操作，参考命令：" + FORMAT(ARCHIVE_LOGIC.move_command_template, FORMAT(TEMP_DIR_STRUCTURE.root_dir_template, version), FORMAT(ARCHIVE_LOGIC.target_dir_template, version))
        };
    } else {
        RETURN {"is_allowed": TRUE, "reason": "操作符合目录内聚规则"};
    }
}

// 6. 日志记录函数（关联目录管理日志目录）
FUNCTION record_intercept_log(operation, version, status) {
    let log_content = {
        "log_id": GENERATE_UUID(),
        "rule_name": RULE_METADATA.rule_name,
        "operation": operation,
        "version": version,
        "status": status,
        "record_time": CURRENT_TIME()
    };
    
    // 写入规范库日志目录（与规则存储路径关联）
    WRITE_TO_LOG("docs/knowledge_base/内部规范库/v0.1.0/management/dir_management/logs/", log_content);
    RETURN log_content.log_id;
}