// 1. 规则元数据定义（不可修改，修改需走基准版本修改流程）
CONST RULE_METADATA = {
    "rule_name": "知识库所有规则添加生效版本标注",  // 规则名称
    "rule_version": "v0.1.1",                     // 生效版本（规则自身生效版本）
    "propose_time": "v0.1.1 迭代后",              // 提出时间
    "proposer": "开发者",                         // 提出人
    "background_desc": "解决「多版本规则混用，无法判断某规则从哪个版本生效」问题，实现「规则文档/知识库章节-生效版本」强绑定，便于版本追溯",  // 规则背景
    "applicable_scene": "新项目所有规则文档创建（新规则）、历史规则文档补全（旧规则）、知识库章节更新全场景"  // 适用场景
};

// 2. 核心规则内容（结构化定义，可直接遍历解析）
// 2.1 生效版本标注格式（明确格式/位置，无歧义）
CONST VERSION_MARK_FORMAT = {
    "mark_prefix": "【生效版本 v",  // 标注前缀
    "mark_suffix": "】",            // 标注后缀
    "full_format_template": "{mark_prefix}{version}{mark_suffix}{content_title}",  // 完整标注模板
    "doc_title_example": "【生效版本 v0.1.1】知识库规则生效版本标注.md",  // 规则文档标题示例
    "kb_chapter_example": "【生效版本 v0.1.0】垂直版本目录内聚"  // 知识库章节标题示例
};

// 2.2 标注位置要求（明确需标注的载体）
CONST MARK_POSITION_REQUIREMENT = {
    "mandatory_targets": [
        "新创建的规则文档标题（如.md文件名）",
        "现有历史规则文档标题（补全标注）",
        "知识库所有规则相关章节标题（如管理类规则章节、技术类规则章节）"
    ],
    "forbidden_position": "标注不可放在文档内容中间/末尾，仅允许放在标题首段/章节标题开头"
};

// 2.3 维护要求（新规则创建+旧规则补全）
CONST MAINTENANCE_REQUIREMENT = {
    "new_rule_requirement": "新规则文档创建时，必须在标题中包含生效版本标注，否则无法纳入规范库",
    "old_rule_requirement": "历史规则（如v0.1.0生效的规则）需在3个协作轮次内补全标注，补全后更新文件名称",
    "change_record_requirement": "规则内容变更时，需同步更新标注的生效版本（如v0.1.0→v0.1.1），并在变更记录中注明「版本升级原因」"
};

// 3. 落地执行流程（函数化定义，输入→处理→输出，覆盖新规则/旧规则）
FUNCTION execute_version_marking_flow(rule_type, target_version, content_title) {
    // 输入：rule_type（规则类型："new"新规则/"old"旧规则）；target_version（生效版本：如"0.1.1"）；content_title（规则标题：如"知识库规则生效版本标注"）
    // 输出：flow_result - 标注执行结果（含标注后标题、下一步动作）
    
    // 步骤1：生成完整标注标题
    LET full_mark = FORMAT("{}{}{}", VERSION_MARK_FORMAT.mark_prefix, target_version, VERSION_MARK_FORMAT.mark_suffix);
    LET marked_title = FORMAT(VERSION_MARK_FORMAT.full_format_template, full_mark, content_title);
    
    // 步骤2：按规则类型执行不同动作
    LET action_details = {};
    IF rule_type == "new" {
        // 新规则：生成文档标题+校验标注合规性
        LET doc_filename = marked_title + ".md";
        let is_filename_compliant = CHECK_FILENAME_MARK(doc_filename);  // 校验文件名是否含标注
        action_details = {
            "action_type": "新规则文档创建",
            "marked_doc_filename": doc_filename,
            "is_compliant": is_filename_compliant,
            "next_step": is_filename_compliant ? "将文档纳入规范库对应目录" : "重新生成含标注的文档标题"
        };
    } ELSE IF rule_type == "old" {
        // 旧规则：生成补全标注后的标题+输出更新指令
        let old_doc_filename = content_title + ".md";  // 原无标注文件名
        let new_doc_filename = marked_title + ".md";    // 补全标注后文件名
        action_details = {
            "action_type": "旧规则文档补全",
            "old_filename": old_doc_filename,
            "new_filename": new_doc_filename,
            "update_command": FORMAT("mv {} {}", old_doc_filename, new_doc_filename),  // 文件重命名命令
            "next_step": "执行更新命令，补全标注后同步至知识库"
        };
    }
    
    // 输出流程结果
    RETURN {
        "flow_status": "标注生成完成",
        "marked_title": marked_title,
        "action_details": action_details,
        "timestamp": CURRENT_TIME()
    };
}

// 4. 合规验证函数（验证标注是否符合要求，可直接调用）
FUNCTION verify_version_marking(target, target_type) {
    // 输入：target（待验证对象：如文档标题"【生效版本 v0.1.1】xxx.md"/章节标题"【生效版本 v0.1.0】xxx"）；target_type（对象类型："doc_title"文档标题/"kb_chapter"知识库章节）
    // 输出：verify_result - 验证结果（含合规性、偏差点）
    
    // 验证维度1：标注格式合规性（是否含正确前缀/后缀）
    let has_correct_prefix = STARTS_WITH(target, VERSION_MARK_FORMAT.mark_prefix);
    let has_correct_suffix = CONTAINS(target, VERSION_MARK_FORMAT.mark_suffix);
    let is_format_compliant = has_correct_prefix && has_correct_suffix;
    
    // 验证维度2：标注位置合规性（是否在开头）
    let mark_end_index = INDEX_OF(target, VERSION_MARK_FORMAT.mark_suffix) + LENGTH(VERSION_MARK_FORMAT.mark_suffix);
    let is_position_compliant = (mark_end_index <= LENGTH(VERSION_MARK_FORMAT.mark_prefix) + 10);  // 确保标注在标题开头（10字符内）
    
    // 验证维度3：版本号有效性（是否符合X.Y.Z格式）
    let version_match = REGEX_MATCH(target, /v\d+\.\d+\.\d+/);  // 匹配vX.Y.Z格式
    let is_version_valid = (version_match != NULL);
    
    // 整合验证结果
    let is_final_compliant = is_format_compliant && is_position_compliant && is_version_valid;
    let deviation_points = [];
    IF !is_format_compliant { deviation_points.push("标注格式错误（缺失前缀/后缀）"); }
    IF !is_position_compliant { deviation_points.push("标注位置错误（未在标题开头）"); }
    IF !is_version_valid { deviation_points.push("版本号格式错误（需符合vX.Y.Z）"); }
    
    // 输出验证结果
    RETURN {
        "is_final_compliant": is_final_compliant,
        "verify_dimensions": {
            "格式合规性": is_format_compliant ? "符合" : "不符合（" + JOIN(FILTER(deviation_points, p => p.includes("格式")), "、") + "）",
            "位置合规性": is_position_compliant ? "符合" : "不符合（" + JOIN(FILTER(deviation_points, p => p.includes("位置")), "、") + "）",
            "版本号有效性": is_version_valid ? "符合（" + version_match + "）" : "不符合（" + JOIN(FILTER(deviation_points, p => p.includes("版本号")), "、") + "）"
        },
        "deviation_points": deviation_points,
        "verify_time": CURRENT_TIME(),
        "target_type": target_type
    };
}

// 5. 辅助工具函数（知识库检索+日志记录）
FUNCTION search_kb_by_version(version) {
    // 输入：version - 待检索的生效版本（如"0.1.1"）
    // 输出：search_result - 检索结果（含匹配的规则文档/章节）
    
    let search_mark = FORMAT("{}{}{}", VERSION_MARK_FORMAT.mark_prefix, version, VERSION_MARK_FORMAT.mark_suffix);
    // 检索规范库中的规则文档
    let doc_search_result = SEARCH_DIR("docs/knowledge_base/内部规范库/v0.1.0/", FORMAT("{}*.md", search_mark));
    // 检索知识库章节标题
    let chapter_search_result = SEARCH_KB_CHAPTERS(search_mark);  // 假设SEARCH_KB_CHAPTERS为知识库章节检索函数
    
    return {
        "search_version": version,
        "search_mark": search_mark,
        "matching_docs": doc_search_result,  // 匹配的规则文档列表（如["【生效版本 v0.1.1】xxx.md"]）
        "matching_chapters": chapter_search_result,  // 匹配的知识库章节列表
        "total_matching_count": LENGTH(doc_search_result) + LENGTH(chapter_search_result),
        "search_time": CURRENT_TIME()
    };
}

// 6. 日志记录函数（关联版本标注日志目录）
FUNCTION record_marking_log(marked_title, target_type, verify_result) {
    let log_content = {
        "log_id": GENERATE_UUID(),
        "rule_name": RULE_METADATA.rule_name,
        "marked_title": marked_title,
        "target_type": target_type,  // "doc_title"/"kb_chapter"
        "is_compliant": verify_result.is_final_compliant,
        "deviation_points": verify_result.deviation_points,
        "record_time": CURRENT_TIME()
    };
    
    // 写入规范库日志目录（与规则存储路径关联）
    WRITE_TO_LOG("docs/knowledge_base/内部规范库/v0.1.0/management/knowledge_base_management/logs/", log_content);
    RETURN log_content.log_id;
}