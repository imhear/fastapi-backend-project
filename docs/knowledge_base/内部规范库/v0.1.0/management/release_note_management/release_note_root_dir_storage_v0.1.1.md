// 1. 规则元数据定义（不可修改，修改需走基准版本修改流程）
CONST RULE_METADATA = {
    "rule_name": "发布说明文档直接存放于版本根目录",  // 规则名称
    "rule_version": "v0.1.1",                     // 生效版本
    "propose_time": "v0.1.1 迭代优化时",          // 提出时间
    "proposer": "开发者",                         // 提出人
    "background_desc": "解决「发布说明存于release_notes/子目录，检索需多进一层」问题，将核心文档（发布说明）直接存放于版本根目录，提升检索效率",  // 规则背景
    "applicable_scene": "新项目所有版本迭代的发布说明生成、存放、归档全阶段（与第4条“垂直版本目录内聚”规则协同）"  // 适用场景
};

// 2. 核心规则内容（结构化定义，可直接遍历解析）
// 2.1 存放路径规则（明确根目录路径，禁止子目录）
CONST STORAGE_PATH_RULE = {
    "temp_root_template": "docs/v{version}/",  // 临时版本根目录（迭代中）
    "archive_root_template": "docs/guide/version/v{version}/",  // 归档版本根目录（迭代后）
    "forbidden_subdir": "release_notes/",  // 禁止创建的子目录（不可存放发布说明）
    "requirement": "发布说明必须直接存放于上述根目录，不可嵌套任何子目录（如release_notes/、docs/等）"
};

// 2.2 命名格式规则（含版本号+日期，确保唯一性）
CONST NAMING_RULE = {
    "format_template": "v{version}_发布说明_{date}.md",  // 命名模板（date格式：YYYYMMDD）
    "mandatory_elements": ["版本号（vX.Y.Z）", "“发布说明”关键词", "日期（YYYYMMDD）"],  // 必须包含要素
    "example": {
        "correct": "v0.1.1_发布说明_20251028.md",  // 合规示例
        "incorrect": ["release_notes/v0.1.1_说明.md", "v0.1.1_发布_20251028.md"]  // 不合规模例（缺要素/存子目录）
    }
};

// 2.3 归档协同逻辑（与第4条“垂直目录内聚”规则协同）
CONST ARCHIVE_COLLAB_LOGIC = {
    "collab_rule_name": "垂直版本目录内聚（第4条规则）",  // 协同规则名称
    "collab_requirement": "发布说明随版本根目录整体归档（执行mv {temp_root} {archive_root}），归档后仍存放于归档根目录，不调整位置",
    "collab_verification": "归档后检查归档根目录，发布说明位置需与临时根目录一致（均为根目录）"
};

// 3. 落地执行流程（函数化定义，输入→处理→输出，覆盖全链路）
FUNCTION execute_release_note_flow(version, date) {
    // 输入：version - 版本号（如"0.1.1"）；date - 日期（如"20251028"，格式YYYYMMDD）
    // 输出：flow_result - 执行结果（含文件路径、命令、下一步动作）
    
    // 步骤1：生成发布说明文件名与路径
    LET note_filename = FORMAT(NAMING_RULE.format_template, version, date);
    LET temp_note_path = FORMAT("{}{}", STORAGE_PATH_RULE.temp_root_template, version, note_filename);  // 临时路径
    LET archive_note_path = FORMAT("{}{}", STORAGE_PATH_RULE.archive_root_template, version, note_filename);  // 归档路径
    
    // 步骤2：生成核心执行命令（创建+归档）
    LET create_command = FORMAT("touch {}", temp_note_path);  // 临时目录创建命令
    LET archive_command = FORMAT("mv {} {}", STORAGE_PATH_RULE.temp_root_template.replace("{version}", version), STORAGE_PATH_RULE.archive_root_template.replace("{version}", version));  // 归档命令（协同第4条规则）
    
    // 步骤3：校验禁止操作（是否存在release_notes子目录）
    LET forbidden_subdir_path = FORMAT("{}{}", STORAGE_PATH_RULE.temp_root_template.replace("{version}", version), STORAGE_PATH_RULE.forbidden_subdir);
    LET has_forbidden_subdir = DIR_EXISTS(forbidden_subdir_path);
    
    // 输出执行结果
    RETURN {
        "flow_status": has_forbidden_subdir ? "存在禁止子目录，需删除" : "可执行创建",
        "release_note_info": {
            "filename": note_filename,
            "temp_path": temp_note_path,
            "archive_path": archive_note_path
        },
        "commands": {
            "create_command": create_command,
            "archive_command": archive_command,
            "delete_forbidden_subdir_cmd": has_forbidden_subdir ? FORMAT("rm -rf {}", forbidden_subdir_path) : "无需执行"
        },
        "next_action": has_forbidden_subdir ? "先执行删除禁止子目录命令，再创建发布说明" : "执行创建命令，生成发布说明",
        "timestamp": CURRENT_TIME()
    };
}

// 4. 合规验证函数（验证路径+命名+归档一致性）
FUNCTION verify_release_note_compliance(version, date) {
    // 输入：version - 版本号；date - 日期（YYYYMMDD）
    // 输出：verify_result - 验证结果（多维度合规性）
    
    // 验证维度1：命名合规性（是否含所有要素）
    LET note_filename = FORMAT(NAMING_RULE.format_template, version, date);
    let has_version = CONTAINS(note_filename, "v" + version);
    let has_keyword = CONTAINS(note_filename, "发布说明");
    let has_date = CONTAINS(note_filename, date);
    let is_naming_compliant = has_version && has_keyword && has_date;
    
    // 验证维度2：临时目录存放合规性（是否在根目录，无禁止子目录）
    let temp_root = STORAGE_PATH_RULE.temp_root_template.replace("{version}", version);
    let temp_note_path = temp_root + note_filename;
    let is_temp_exist = FILE_EXISTS(temp_note_path);
    let has_forbidden_subdir = DIR_EXISTS(temp_root + STORAGE_PATH_RULE.forbidden_subdir);
    let is_temp_compliant = is_temp_exist && !has_forbidden_subdir;
    
    // 验证维度3：归档目录存放合规性（与临时目录位置一致）
    let archive_root = STORAGE_PATH_RULE.archive_root_template.replace("{version}", version);
    let archive_note_path = archive_root + note_filename;
    let is_archive_compliant = FALSE;
    let archive_note = "未执行归档或归档目录不存在";
    if (DIR_EXISTS(archive_root)) {
        let is_archive_note_exist = FILE_EXISTS(archive_note_path);
        is_archive_compliant = is_archive_note_exist && !DIR_EXISTS(archive_root + STORAGE_PATH_RULE.forbidden_subdir);
        archive_note = is_archive_compliant ? "归档后存于根目录，无禁止子目录" : "归档后缺失文件或存在禁止子目录";
    }
    
    // 输出验证结果
    RETURN {
        "is_final_compliant": is_naming_compliant && is_temp_compliant && is_archive_compliant,
        "verify_dimensions": {
            "命名合规性": is_naming_compliant ? "符合（含版本号+关键词+日期）" : "不符合（缺失" + JOIN(FILTER([has_version?"":"版本号", has_keyword?"":"关键词", has_date?"":"日期"], i=>i!=""), "、") + "）",
            "临时目录存放": is_temp_compliant ? "符合（根目录存放，无release_notes子目录）" : "不符合（文件缺失或存在禁止子目录）",
            "归档目录存放": archive_note
        },
        "verify_time": CURRENT_TIME(),
        "temp_note_path": temp_note_path,
        "archive_note_path": archive_note_path
    };
}

// 5. 辅助工具函数（批量检查+日志记录）
FUNCTION batch_verify_release_notes(version_date_list) {
    // 输入：version_date_list - 版本-日期列表（如[{"version":"0.1.1","date":"20251028"},...]）
    // 输出：batch_result - 批量验证结果
    let compliant_list = [];
    let non_compliant_list = [];
    
    FOR EACH (item IN version_date_list) {
        let verify_result = verify_release_note_compliance(item.version, item.date);
        let result_item = {
            "version": item.version,
            "filename": FORMAT(NAMING_RULE.format_template, item.version, item.date),
            "is_compliant": verify_result.is_final_compliant,
            "reason": verify_result.is_final_compliant ? "全维度合规" : "不合规维度：" + JOIN(FILTER(verify_result.verify_dimensions, (v,k)=>v.includes("不符合")), "、")
        };
        if (verify_result.is_final_compliant) {
            PUSH(compliant_list, result_item);
        } else {
            PUSH(non_compliant_list, result_item);
        }
    }
    
    // 记录批量日志
    record_release_note_log(compliant_list, non_compliant_list);
    RETURN {
        "batch_time": CURRENT_TIME(),
        "total_count": LENGTH(version_date_list),
        "compliant_count": LENGTH(compliant_list),
        "non_compliant_count": LENGTH(non_compliant_list),
        "details": {"compliant": compliant_list, "non_compliant": non_compliant_list}
    };
}

// 6. 日志记录函数（关联发布说明管理日志目录）
FUNCTION record_release_note_log(compliant_list, non_compliant_list) {
    let log_content = {
        "log_id": GENERATE_UUID(),
        "rule_name": RULE_METADATA.rule_name,
        "batch_time": CURRENT_TIME(),
        "compliant_count": LENGTH(compliant_list),
        "non_compliant_count": LENGTH(non_compliant_list),
        "non_compliant_reasons": EXTRACT(non_compliant_list, "reason")
    };
    
    // 写入规范库日志目录（与规则存储路径关联）
    WRITE_TO_LOG("docs/knowledge_base/内部规范库/v0.1.0/management/release_note_management/logs/", log_content);
    RETURN log_content.log_id;
}