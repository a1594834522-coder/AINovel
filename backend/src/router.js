// 简单的路由器实现
export class Router {
  constructor() {
    this.routes = {
      GET: [],
      POST: [],
      PUT: [],
      DELETE: [],
      OPTIONS: []
    };
  }

  // 添加 GET 路由
  get(path, handler) {
    this.routes.GET.push({ path, handler });
  }

  // 添加 POST 路由
  post(path, handler) {
    this.routes.POST.push({ path, handler });
  }

  // 添加 PUT 路由
  put(path, handler) {
    this.routes.PUT.push({ path, handler });
  }

  // 添加 DELETE 路由
  delete(path, handler) {
    this.routes.DELETE.push({ path, handler });
  }

  // 查找匹配的处理器
  findHandler(method, pathname) {
    const routes = this.routes[method] || [];
    
    for (const route of routes) {
      // 将路由路径转换为正则表达式
      const pattern = route.path
        .replace(/\*/g, '.*')
        .replace(/:[^/]+/g, '[^/]+')
        .replace(/\//g, '\\/');
      
      const regex = new RegExp(`^${pattern}$`);
      
      if (regex.test(pathname)) {
        return route.handler;
      }
    }
    
    return null;
  }
}