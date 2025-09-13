# AI Novel Frontend

基于React + Vite + TypeScript的AI小说创作平台前端。

## 功能特性

- 🎨 现代化的用户界面
- ⚡ 基于Vite的快速开发体验
- 📱 响应式设计
- 🎭 实时创作状态展示
- 🔄 全局线可视化编辑器
- 📖 章节阅读和编辑体验

## 技术栈

- **框架**: React 18 + TypeScript
- **构建工具**: Vite
- **样式**: Tailwind CSS
- **状态管理**: Zustand
- **路由**: React Router v6
- **HTTP客户端**: Axios
- **UI组件**: Radix UI + Lucide React
- **测试**: Jest + Testing Library

## 快速开始

### 安装依赖
```bash
npm install
```

### 开发模式
```bash
npm run dev
```

### 构建生产版本
```bash
npm run build
```

### 代码检查
```bash
npm run lint
npm run type-check
```

### 测试
```bash
npm run test
npm run test:coverage
```

## 项目结构

```
frontend/
├── src/
│   ├── components/     # React组件
│   │   ├── InspirationInput.tsx
│   │   ├── OutlineView.tsx
│   │   ├── ChapterReader.tsx
│   │   ├── GlobalLinesEditor.tsx
│   │   └── CreationControl.tsx
│   ├── services/       # API服务
│   │   └── api.ts
│   ├── store/         # 状态管理
│   │   └── novelStore.ts
│   ├── hooks/         # 自定义Hooks
│   │   └── useNovelUpdates.ts
│   ├── styles/        # 样式文件
│   │   └── theme.ts
│   ├── tests/         # 测试文件
│   │   ├── components/
│   │   └── hooks/
│   ├── App.tsx
│   ├── main.tsx
│   └── vite-env.d.ts
├── public/            # 静态资源
├── package.json
├── vite.config.ts
├── tsconfig.json
├── tailwind.config.js
└── index.html
```

## 主要组件

### InspirationInput
灵感输入组件，用户提供创作灵感和设置。

### OutlineView
大纲展示组件，可视化小说结构和章节规划。

### ChapterReader
章节阅读器，支持阅读和基本编辑功能。

### GlobalLinesEditor
全局线编辑器，管理世界线、人物线、感情线。

### CreationControl
创作控制面板，控制创作流程和状态。

## 开发指南

### 状态管理
使用Zustand进行状态管理，所有小说相关状态集中在`novelStore`中。

### API调用
使用`api.ts`中的封装函数进行后端API调用，统一错误处理。

### 样式规范
- 使用Tailwind CSS进行样式编写
- 遵循设计系统的颜色和间距规范
- 组件使用CSS Modules或Styled Components

### 测试策略
- 组件测试: Testing Library
- Hook测试: 自定义测试工具
- 集成测试: Mock API响应

## 环境配置

确保后端API服务器运行在`http://localhost:8000`，或修改`vite.config.ts`中的代理配置。

## 许可证

MIT License