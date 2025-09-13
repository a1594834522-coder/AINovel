// FastAPI 到 Cloudflare Workers 的适配器
// 将 FastAPI 应用转换为 Workers 可处理的格式

import { Router } from './router.js';
import { DatabaseManager } from './database-manager.js';
import { AIService } from './services/ai-service.js';

class FastAPIAdapter {
  constructor() {
    this.router = new Router();
    this.dbManager = null;
    this.aiService = null;
    this.initialized = false;
  }

  // 初始化服务
  async initialize(env) {
    // 初始化数据库
    this.dbManager = new DatabaseManager(env.DB);
    await this.dbManager.initialize();
    
    // 初始化 AI 服务
    this.aiService = new AIService({
      apiKey: env.GEMINI_API_KEY,
      model: env.GEMINI_MODEL || 'gemini-2.5-flash',
      disabled: env.DISABLE_GEMINI === '1'
    });

    // 初始化路由
    this.setupRoutes();
    
    console.log('FastAPI adapter initialized');
  }

  // 设置路由（模拟 FastAPI 的路由结构）
  setupRoutes() {
    // 健康检查
    this.router.get('/', async () => ({
      message: "AI Novel Creator API",
      version: "0.1.0",
      docs: "/docs"
    }));

    this.router.get('/health', async () => ({
      status: "healthy"
    }));

    // 灵感模块路由
    this.router.get('/api/inspiration', async (req) => {
      const inspirations = await this.dbManager.getInspirations();
      return { inspirations };
    });

    this.router.post('/api/inspiration', async (req) => {
      const data = await req.json();
      const inspiration = await this.dbManager.createInspiration(data);
      return { inspiration };
    });

    // 大纲模块路由
    this.router.get('/api/outline', async (req) => {
      const outlines = await this.dbManager.getOutlines();
      return { outlines };
    });

    this.router.post('/api/outline', async (req) => {
      const data = await req.json();
      const outline = await this.dbManager.createOutline(data);
      return { outline };
    });

    // 章节模块路由
    this.router.get('/api/chapter', async (req) => {
      const chapters = await this.dbManager.getChapters();
      return { chapters };
    });

    this.router.post('/api/chapter', async (req) => {
      const data = await req.json();
      const chapter = await this.dbManager.createChapter(data);
      return { chapter };
    });

    // 全局线条路由
    this.router.get('/api/global-lines', async (req) => {
      const globalLines = await this.dbManager.getGlobalLines();
      return { global_lines: globalLines };
    });

    this.router.post('/api/global-lines', async (req) => {
      const data = await req.json();
      const globalLine = await this.dbManager.createGlobalLine(data);
      return { global_line: globalLine };
    });
  }

  // 处理请求
  async handleRequest(request, env, ctx) {
    const url = new URL(request.url);
    const method = request.method;
    
    // 处理 CORS 预检请求
    if (method === 'OPTIONS') {
      return new Response(null, {
        status: 200,
        headers: {
          'Access-Control-Allow-Origin': '*',
          'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
          'Access-Control-Allow-Headers': 'Content-Type, Authorization'
        }
      });
    }

    // 查找匹配的路由
    const handler = this.router.findHandler(method, url.pathname);
    
    if (handler) {
      try {
        const response = await handler(request, env, ctx);
        return new Response(JSON.stringify(response), {
          status: 200,
          headers: {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
            'Access-Control-Allow-Headers': 'Content-Type, Authorization'
          }
        });
      } catch (error) {
        console.error('Route handler error:', error);
        return new Response(JSON.stringify({
          error: 'Route Handler Error',
          message: error.message
        }), {
          status: 500,
          headers: {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*'
          }
        });
      }
    }

    // 404 处理
    return new Response(JSON.stringify({
      error: 'Not Found',
      message: `Route ${method} ${url.pathname} not found`
    }), {
      status: 404,
      headers: {
        'Content-Type': 'application/json',
        'Access-Control-Allow-Origin': '*'
      }
    });
  }
}

// 导出类
export { FastAPIAdapter };