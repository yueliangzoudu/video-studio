# PPT 工作室 - 三端订单管理系统

AI 获客 + 自动报价 + 智能派单 + 多人协作交付的 PPT 工作室系统。

## 系统架构

`
闲鱼 ──> AI客服 ──> 自动报价 ──> 自动建单 ──> 订单中心 ──> 兼职接单 ──> 审核 ──> 闲鱼交付
`

## 技术栈

| 技术 | 用途 |
|------|------|
| Next.js 16 | React 框架 |
| TypeScript | 类型安全 |
| Tailwind CSS v4 | 样式 |
| Supabase | 数据库 + 认证 |
| Vercel | 部署 |
| Lucide React | 图标库 |

## 页面路由

| 路由 | 页面 | 说明 |
|------|------|------|
| / | 首页 | 4个入口 + AI客服 + 动漫背景轮播 |
| /ai-cs | AI 智能客服 | 需求采集 + 自动报价 + 自动建单 |
| /orders/[token] | 客户端 | 查看订单状态、留言沟通、文件下载、申请仲裁 |
| /editor | 兼职端 | 可接订单、我的订单、收入统计、历史记录 |
| /admin | 管理端 | 数据看板、订单管理、财务统计 |

## 功能特性

### AI 智能客服
- AI 对话采集需求
- 自动计算价格（基础价 + 页数附加 + 加急费 + 附加服务）
- 一键建单

### 客户端
- 订单进度追踪（待接单 → 制作中 → 待审核 → 已交付）
- 免费修改次数管理（1次大改 + 2次小改）
- 留言沟通系统
- 文件上传与下载
- 仲裁纠纷入口

### 兼职端
- 可接订单列表
- 我的订单管理
- 本月收入统计
- 历史记录查询

### 管理端
- 数据看板（今日/本月订单、收入、兼职人数）
- 收入趋势图表
- 订单状态分布
- 订单管理（创建、派单、审核）
- 财务统计（营业额、成本、利润）

### 视觉特性
- 5 种动漫风格背景轮播（月夜、晨曦、星空、樱花、极光）
- CSS 粒子飘落特效
- 双图交叉淡入淡出过渡
- 暗色叠加层保证可读性

## 本地运行

`ash
# 安装依赖
npm install

# 开发模式
npm run dev

# 构建
npm run build

# 生产模式
npm start
`

## 环境变量

复制 .env.local 文件并填入 Supabase 配置：

`
NEXT_PUBLIC_SUPABASE_URL=你的Supabase项目URL
NEXT_PUBLIC_SUPABASE_ANON_KEY=你的Supabase匿名密钥
`

## 数据库设置

1. 在 [Supabase](https://supabase.com) 注册免费账号
2. 创建新项目
3. 进入 SQL Editor
4. 复制 src/lib/database.sql 中的全部 SQL 执行
5. 将项目 URL 和 anon key 填入 .env.local

## 部署到 Vercel

1. 将代码推送到 GitHub
2. 在 [Vercel](https://vercel.com) 导入仓库
3. 添加环境变量 NEXT_PUBLIC_SUPABASE_URL 和 NEXT_PUBLIC_SUPABASE_ANON_KEY
4. 部署完成

## 成本预算

| 阶段 | 项目 | 月费用 |
|------|------|--------|
| 第一阶段 | 域名 + Vercel + Supabase | 约50元/年 |
| 第二阶段 | DeepSeek API (AI客服) | 约10-30元/月 |
| 第三阶段 | 云存储 | 约10-20元/月 |
| 第四阶段 | 独立服务器 (50单+/天) | 约100-300元/月 |

## 项目结构

`
video-studio-web/
├── public/images/        # 背景图片 (SVG)
├── src/
│   ├── app/              # 页面路由
│   │   ├── admin/        # 管理端
│   │   ├── ai-cs/        # AI客服
│   │   ├── editor/       # 兼职端
│   │   └── orders/[token]/ # 客户端
│   ├── components/       # 共享组件
│   │   ├── Navbar.tsx
│   │   └── AnimeBackground.tsx
│   ├── lib/              # 工具库
│   │   ├── supabase.ts   # Supabase 客户端
│   │   └── database.sql  # 数据库建表脚本
│   └── types/            # TypeScript 类型
├── .env.local            # 环境变量
└── package.json
`

## 开发规划

### 第一阶段 ✅ (已完成)
- [x] AI客服需求采集 UI
- [x] 自动报价计算
- [x] 自动建单确认
- [x] 三端订单系统 (客户端/兼职端/管理端)
- [x] 导航栏系统
- [x] 动漫背景轮播
- [x] 粒子飘落特效

### 第二阶段 (待开发)
- [ ] Supabase 数据库连接
- [ ] 真实用户认证
- [ ] 留言系统后端
- [ ] 文件上传功能
- [ ] 财务统计数据

### 第三阶段 (待开发)
- [ ] AI 生成 PPT 大纲
- [ ] AI 生成内容初稿
- [ ] AI 辅助排版

### 第四阶段 (待开发)
- [ ] AI PPT Studio 自动化
- [ ] 消息通知系统
- [ ] 智能派单算法
