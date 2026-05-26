# CASE-2-B：基于 Nexconn SDK 实现飞书风格聊天应用

## 参考界面

| 页面 | 截图 |
|------|------|
| 落地页 | ![落地页](../image/feishu.png) |
| 登录页 | ![登录页](../image/feishu_logning.png) |
| 聊天主界面 | ![聊天界面](../image/feishu_view.png) |

## 技术方案

- 前端：纯 HTML + CSS + JavaScript（无框架）
- 构建工具：Vite 5
- 通信 SDK：Nexconn ChatUI（`@nexconn/chatui` v26.2.1）
- 底层依赖：`@nexconn/engine`、`@nexconn/chat`、`lit`

## 项目结构

```
src/
├── index.html              # 落地页（产品介绍 + 导航）
├── login.html              # 登录页（用户ID/Token 登录）
├── chat.html               # 聊天主界面（侧边栏 + ChatUI 组件）
├── css/
│   ├── common.css          # 公共样式（CSS 变量、重置）
│   ├── index.css           # 落地页样式
│   ├── login.css           # 登录页样式
│   └── chat.css            # 聊天界面样式
└── js/
    ├── config.js           # Nexconn 凭证配置
    ├── nexconn.js          # SDK 初始化封装
    ├── login.js            # 登录逻辑
    └── chat.js             # 聊天页初始化
package.json
vite.config.js
```

## 实现详情

### 1. 落地页 (index.html)

- 顶部导航栏：Logo + 产品菜单 + 登录/注册按钮
- Hero 区域：标题"AI 驱动的实时通信平台" + 描述 + CTA 按钮
- 核心能力展示：即时通讯、音视频通话、内容审核三卡片

### 2. 登录页 (login.html)

- 左侧：扫码登录区域（QR 占位）+ 用户 ID/Token 表单登录
- 右侧：品牌宣传区（渐变背景 + 标语）
- 登录后将凭证存入 sessionStorage，跳转聊天页

### 3. 聊天主界面 (chat.html)

- 左侧深色导航栏：消息、通讯录、日历图标
- 主区域：使用 Nexconn ChatUI 的 `<nc-chatui-app>` Web Component
- ChatUI 自动渲染会话列表 + 消息面板（含 @提及、富文本、表情回应等）

## Nexconn SDK 集成方式

```javascript
import { NCEngine } from '@nexconn/chat';
import { NCChatUIApplication, ChatUICommand } from '@nexconn/chatui';

// 1. 初始化引擎
NCEngine.initialize({ appKey: 'YOUR_APP_KEY' });

// 2. 连接服务器
await NCEngine.connect({ token: 'YOUR_USER_TOKEN' });

// 3. 初始化 ChatUI
const app = NCChatUIApplication.initialize({
  hooks: {
    reqUserProfiles: async (userIds) => [...],
    reqGroupProfiles: async (groupIds) => [...],
    reqSystemProfiles: async (targetIds) => [...],
    reqGroupMembers: async (groupId) => [...]
  },
  language: 'zh_CN'
});

// 4. 配置功能开关
app.setCommandSwitch(ChatUICommand.SHOW_MESSAGE_STATE, true);
app.setCommandSwitch(ChatUICommand.MENTION_ALL, true);

// 5. 就绪
app.ready();
```

## 使用的 Nexconn 包

| 包名 | 版本 | 用途 |
|------|------|------|
| @nexconn/engine | ^26.2.1 | 底层通信引擎 |
| @nexconn/chat | ^26.2.1 | 聊天 SDK（NCEngine 初始化/连接） |
| @nexconn/chatui | ^26.2.1 | 预构建 Chat UI Web Components |
| lit | ^3.3.3 | Web Components 渲染引擎（peer dep） |

## 运行方式

```bash
# 安装依赖
npm install

# 启动开发服务器
npm run dev

# 生产构建
npm run build
```

## 对接步骤

1. 在 [Nexconn Console](https://console.nexconn.ai) 注册并获取 AppKey
2. 通过 Server API 获取用户 Token
3. 修改 `src/js/config.js` 填入 AppKey
4. 登录页输入用户 ID 和 Token 即可使用

## 构建验证

- `npm run dev` — 三个页面均可正常访问
- `npm run build` — 生产构建成功，输出至 `dist/` 目录

## 结论

基于 Nexconn SDK 可以完整实现飞书风格的聊天界面。ChatUI 的 Web Components 提供了开箱即用的会话列表和消息面板，开发者只需完成引擎初始化、用户连接和 Profile Hook 对接，即可获得完整的即时通讯体验。
