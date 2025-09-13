// 简化的 Cloudflare Workers 入口
export default {
  async fetch(request, env, ctx) {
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
    
    // 健康检查
    if (url.pathname === '/' || url.pathname === '/health') {
      return new Response(JSON.stringify({
        message: "AI Novel Creator API",
        version: "0.1.0",
        status: "healthy"
      }), {
        status: 200,
        headers: {
          'Content-Type': 'application/json',
          'Access-Control-Allow-Origin': '*'
        }
      });
    }
    
    // API 路由
    if (url.pathname.startsWith('/api/')) {
      const path = url.pathname.replace('/api', '');
      
      // 简单的路由处理
      switch (path) {
        case '/inspiration':
          if (method === 'GET') {
            return new Response(JSON.stringify({
              inspirations: [
                { id: 1, content: "一个失忆的画家在废弃的美术馆里发现了自己的画作", category: "悬疑" },
                { id: 2, content: "在未来的世界里，人类的情绪成为了可交易的货币", category: "科幻" }
              ]
            }), {
              status: 200,
              headers: {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
              }
            });
          }
          break;
          
        case '/global-lines':
          if (method === 'GET') {
            return new Response(JSON.stringify({
              global_lines: [
                { id: 1, content: "主角必须是普通人，但拥有非凡的品质", category: "主题", importance: 5 },
                { id: 2, content: "故事需要有一个出人意料但合乎逻辑的结局", category: "结构", importance: 4 }
              ]
            }), {
              status: 200,
              headers: {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
              }
            });
          }
          break;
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
};