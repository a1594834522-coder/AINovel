// D1 数据库管理器
export class DatabaseManager {
  constructor(dbBinding) {
    this.db = dbBinding;
    this.initialized = false;
  }

  async initialize() {
    if (this.initialized) return;
    
    try {
      // 创建表结构
      await this.createTables();
      this.initialized = true;
      console.log('Database initialized successfully');
    } catch (error) {
      console.error('Database initialization failed:', error);
      throw error;
    }
  }

  async createTables() {
    // 创建灵感表
    await this.db.exec(`
      CREATE TABLE IF NOT EXISTS inspirations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        content TEXT NOT NULL,
        category TEXT DEFAULT 'general',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
      )
    `);

    // 创建大纲表
    await this.db.exec(`
      CREATE TABLE IF NOT EXISTS outlines (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        structure TEXT, -- JSON 格式存储大纲结构
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
      )
    `);

    // 创建章节表
    await this.db.exec(`
      CREATE TABLE IF NOT EXISTS chapters (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        outline_id INTEGER,
        title TEXT NOT NULL,
        content TEXT,
        chapter_number INTEGER,
        status TEXT DEFAULT 'draft',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (outline_id) REFERENCES outlines (id)
      )
    `);

    // 创建全局线条表
    await this.db.exec(`
      CREATE TABLE IF NOT EXISTS global_lines (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        content TEXT NOT NULL,
        category TEXT DEFAULT 'plot',
        importance INTEGER DEFAULT 1,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
      )
    `);
  }

  // 灵感相关操作
  async getInspirations() {
    const result = await this.db.prepare('SELECT * FROM inspirations ORDER BY created_at DESC').all();
    return result.results || [];
  }

  async createInspiration(data) {
    const stmt = this.db.prepare('INSERT INTO inspirations (content, category) VALUES (?, ?)');
    const result = await stmt.bind(data.content, data.category || 'general').run();
    return { id: result.meta.last_row_id, ...data };
  }

  // 大纲相关操作
  async getOutlines() {
    const result = await this.db.prepare('SELECT * FROM outlines ORDER BY created_at DESC').all();
    return result.results || [];
  }

  async createOutline(data) {
    const stmt = this.db.prepare('INSERT INTO outlines (title, description, structure) VALUES (?, ?, ?)');
    const result = await stmt.bind(data.title, data.description, JSON.stringify(data.structure || {})).run();
    return { id: result.meta.last_row_id, ...data };
  }

  // 章节相关操作
  async getChapters() {
    const result = await this.db.prepare('SELECT * FROM chapters ORDER BY created_at DESC').all();
    return result.results || [];
  }

  async createChapter(data) {
    const stmt = this.db.prepare('INSERT INTO chapters (outline_id, title, content, chapter_number, status) VALUES (?, ?, ?, ?, ?)');
    const result = await stmt.bind(
      data.outline_id,
      data.title,
      data.content,
      data.chapter_number,
      data.status || 'draft'
    ).run();
    return { id: result.meta.last_row_id, ...data };
  }

  // 全局线条相关操作
  async getGlobalLines() {
    const result = await this.db.prepare('SELECT * FROM global_lines ORDER BY importance DESC, created_at DESC').all();
    return result.results || [];
  }

  async createGlobalLine(data) {
    const stmt = this.db.prepare('INSERT INTO global_lines (content, category, importance) VALUES (?, ?, ?)');
    const result = await stmt.bind(
      data.content,
      data.category || 'plot',
      data.importance || 1
    ).run();
    return { id: result.meta.last_row_id, ...data };
  }
}