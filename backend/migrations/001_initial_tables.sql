-- AI 小说平台数据库初始化脚本
-- 适用于 Cloudflare D1 (SQLite 兼容)

-- 1. 创建灵感表
CREATE TABLE IF NOT EXISTS inspirations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content TEXT NOT NULL,
    category TEXT DEFAULT 'general',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 2. 创建小说大纲表
CREATE TABLE IF NOT EXISTS outlines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    structure TEXT, -- JSON 格式存储大纲结构
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 3. 创建章节表
CREATE TABLE IF NOT EXISTS chapters (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    outline_id INTEGER,
    title TEXT NOT NULL,
    content TEXT,
    chapter_number INTEGER,
    status TEXT DEFAULT 'draft',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (outline_id) REFERENCES outlines (id) ON DELETE CASCADE
);

-- 4. 创建全局线条表
CREATE TABLE IF NOT EXISTS global_lines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content TEXT NOT NULL,
    category TEXT DEFAULT 'plot',
    importance INTEGER DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 5. 创建索引优化查询性能
CREATE INDEX IF NOT EXISTS idx_inspirations_category ON inspirations(category);
CREATE INDEX IF NOT EXISTS idx_inspirations_created_at ON inspirations(created_at);

CREATE INDEX IF NOT EXISTS idx_outlines_created_at ON outlines(created_at);

CREATE INDEX IF NOT EXISTS idx_chapters_outline_id ON chapters(outline_id);
CREATE INDEX IF NOT EXISTS idx_chapters_number ON chapters(chapter_number);
CREATE INDEX IF NOT EXISTS idx_chapters_status ON chapters(status);
CREATE INDEX IF NOT EXISTS idx_chapters_created_at ON chapters(created_at);

CREATE INDEX IF NOT EXISTS idx_global_lines_category ON global_lines(category);
CREATE INDEX IF NOT EXISTS idx_global_lines_importance ON global_lines(importance);
CREATE INDEX IF NOT EXISTS idx_global_lines_created_at ON global_lines(created_at);

-- 6. 插入默认数据（可选）

-- 默认灵感数据
INSERT OR IGNORE INTO inspirations (content, category) VALUES 
('一个失忆的画家在废弃的美术馆里发现了自己的画作，每一幅都预示着未来的片段。', '悬疑'),
('在未来的世界里，人类的情绪成为了可交易的货币，穷人们不得不出售自己的快乐来换取生存。', '科幻'),
('一家只在午夜营业的书店，里面的书籍都会在读者翻开时改变内容，显示读者内心最渴望知道的故事。', '奇幻'),
('一个小镇上，居民们每周二会集体失去某个记忆，没人知道这是诅咒还是保护。', '悬疑'),
('人工智能开始做梦，它梦境中的代码开始影响现实世界。', '科幻');

-- 默认全局线条示例
INSERT OR IGNORE INTO global_lines (content, category, importance) VALUES
('主角必须是普通人，但拥有非凡的品质', '主题', 5),
('故事需要有一个出人意料但合乎逻辑的结局', '结构', 4),
('每个重要角色都要有完整的背景故事', '角色', 3),
('情节发展要保持紧凑，避免拖沓', '节奏', 4),
('要有足够的情感冲突和内心挣扎', '情感', 3);

-- 创建触发器，自动更新 updated_at 字段
CREATE TRIGGER IF NOT EXISTS update_inspirations_timestamp 
AFTER UPDATE ON inspirations
BEGIN
    UPDATE inspirations SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

CREATE TRIGGER IF NOT EXISTS update_outlines_timestamp 
AFTER UPDATE ON outlines
BEGIN
    UPDATE outlines SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

CREATE TRIGGER IF NOT EXISTS update_chapters_timestamp 
AFTER UPDATE ON chapters
BEGIN
    UPDATE chapters SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

CREATE TRIGGER IF NOT EXISTS update_global_lines_timestamp 
AFTER UPDATE ON global_lines
BEGIN
    UPDATE global_lines SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

-- 输出初始化完成信息
SELECT 'Database initialization completed successfully!' as message;