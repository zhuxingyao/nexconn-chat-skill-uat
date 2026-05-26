# CASE-4-B：使用 Nexconn Web Chat UI 实现群聊 @提及页面

## 参考界面

![群聊@提及](../image/feishu_@.png)

## 界面分析

截图展示了一个群聊"工单 • AI 互通群"，核心特征：
- 群聊消息面板：含 AI 机器人的富文本回复（带列表、链接格式）
- **@提及面板**：输入 `@` 后弹出群成员选择列表
- 左侧会话列表 + 右侧聊天窗口的标准三栏布局

## 实现方案

使用 `@nexconn/chatui` 的 Web Components，ChatUI 内置了完整的 @提及功能：
- 输入 `@` 自动弹出成员选择面板
- 支持 @所有人（`MENTION_ALL` 开关）
- 通过 `reqGroupMembers` Hook 提供群成员数据

## 完整代码

### group-chat.html

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>工单 • AI 互通群 - Nexconn Chat</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }

    body {
      font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', sans-serif;
      height: 100vh;
      overflow: hidden;
    }

    .app-container {
      display: flex;
      height: 100%;
    }

    .sidebar {
      width: 64px;
      background: #1a1a2e;
      display: flex;
      flex-direction: column;
      align-items: center;
      padding: 16px 0;
    }

    .sidebar .avatar {
      width: 36px;
      height: 36px;
      border-radius: 50%;
      background: #3370ff;
      color: #fff;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 14px;
      font-weight: 600;
      margin-bottom: 24px;
    }

    .sidebar .nav-icon {
      width: 40px;
      height: 40px;
      display: flex;
      align-items: center;
      justify-content: center;
      border-radius: 8px;
      color: #8a8a9a;
      margin-bottom: 8px;
      cursor: pointer;
    }

    .sidebar .nav-icon.active {
      background: #2b2b3d;
      color: #fff;
    }

    .chat-main {
      flex: 1;
      display: flex;
      flex-direction: column;
    }

    nc-chatui-app {
      display: block;
      width: 100%;
      height: 100%;
    }
  </style>
</head>
<body>
  <div class="app-container">
    <aside class="sidebar">
      <div class="avatar">U</div>
      <div class="nav-icon active">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
          <path d="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2z"/>
        </svg>
      </div>
      <div class="nav-icon">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
          <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"/>
        </svg>
      </div>
    </aside>
    <main class="chat-main">
      <!-- Nexconn ChatUI 自动渲染会话列表 + 消息面板 + @提及面板 -->
      <nc-chatui-app></nc-chatui-app>
    </main>
  </div>

  <script type="module" src="./group-chat.js"></script>
</body>
</html>
```

### group-chat.js

```javascript
import { NCEngine } from '@nexconn/chat';
import { NCChatUIApplication, ChatUICommand } from '@nexconn/chatui';

const CONFIG = {
  appKey: 'YOUR_APP_KEY',
  token: 'YOUR_USER_TOKEN',
  userId: 'YOUR_USER_ID'
};

async function init() {
  // 1. 初始化引擎并连接
  NCEngine.initialize({ appKey: CONFIG.appKey });
  const result = await NCEngine.connect({ token: CONFIG.token });
  console.log('连接成功:', result.data?.userId);

  // 2. 初始化 ChatUI，关键：reqGroupMembers 提供 @提及的成员数据
  const app = NCChatUIApplication.initialize({
    hooks: {
      reqUserProfiles: async (userIds) => {
        return userIds.map(id => ({
          userId: id,
          name: id,
          portraitUri: ''
        }));
      },
      reqGroupProfiles: async (groupIds) => {
        return groupIds.map(id => ({
          groupId: id,
          name: '工单 • AI 互通群',
          portraitUri: ''
        }));
      },
      reqSystemProfiles: async (targetIds) => {
        return targetIds.map(id => ({
          targetId: id,
          name: `系统 ${id}`,
          portraitUri: ''
        }));
      },
      // 关键 Hook：提供群成员列表，用于 @提及面板
      reqGroupMembers: async (groupId) => {
        // 实际项目中从后端 API 获取群成员
        return [
          { userId: 'ai_bot', nickname: 'AI 助手' },
          { userId: 'user_zhang', nickname: '张三' },
          { userId: 'user_li', nickname: '李四' },
          { userId: 'user_wang', nickname: '王五' },
          { userId: 'user_zhao', nickname: '赵六' }
        ];
      }
    },
    language: 'zh_CN'
  });

  if (!app) {
    console.error('ChatUI 初始化失败');
    return;
  }

  // 3. 启用 @所有人 功能
  app.setCommandSwitch(ChatUICommand.MENTION_ALL, true);
  // 启用消息已读状态
  app.setCommandSwitch(ChatUICommand.SHOW_MESSAGE_STATE, true);

  // 4. 就绪 — 注册所有 Web Components
  app.ready();

  // 5. 打开指定群聊（可选：自动打开目标群）
  // import { GroupChannelIdentifier } from '@nexconn/chat';
  // await app.openChannel(new GroupChannelIdentifier('GROUP_ID'));
}

init();
```

## 关键实现说明

### @提及功能的工作原理

Nexconn ChatUI **内置了完整的 @提及功能**，无需额外开发：

1. **触发方式**：用户在输入框中输入 `@` 字符
2. **成员面板**：ChatUI 自动调用 `reqGroupMembers` Hook 获取群成员列表并弹出选择面板
3. **选择成员**：点击成员后自动插入 `@用户名` 到输入框
4. **@所有人**：通过 `ChatUICommand.MENTION_ALL` 开关控制是否显示"所有人"选项
5. **消息展示**：被 @的内容在消息气泡中高亮显示（蓝色）

### 核心配置

```javascript
// 启用 @所有人
app.setCommandSwitch(ChatUICommand.MENTION_ALL, true);

// reqGroupMembers Hook — @面板的数据来源
reqGroupMembers: async (groupId) => {
  // 返回群成员数组，ChatUI 用此数据渲染 @提及面板
  const response = await fetch(`/api/groups/${groupId}/members`);
  return response.json();
  // 返回格式: [{ userId: string, nickname: string }]
}
```

### ChatUI 自动处理的 @提及相关功能

| 功能 | 说明 |
|------|------|
| @触发检测 | 输入 `@` 自动弹出成员选择面板 |
| 成员搜索 | 面板内支持按昵称搜索过滤 |
| @所有人 | `MENTION_ALL` 开关控制 |
| 消息高亮 | 被 @的文本在消息中蓝色高亮 |
| 会话列表标记 | 被 @的会话显示"[有人@我]"提示 |
| 推送通知 | 被 @时即使免打扰也会收到通知 |

## 使用的 Nexconn 包

| 包名 | 版本 | 用途 |
|------|------|------|
| @nexconn/engine | ^26.2.1 | 底层通信引擎 |
| @nexconn/chat | ^26.2.1 | 聊天 SDK |
| @nexconn/chatui | ^26.2.1 | 预构建 Chat UI（含 @提及面板） |
| lit | ^3.3.3 | Web Components 渲染引擎 |

## 运行方式

```bash
npm install @nexconn/engine @nexconn/chat lit @nexconn/chatui
npm install -D vite

# 启动开发服务器
npx vite
```

## 对接步骤

1. 在 [Nexconn Console](https://console.nexconn.ai) 获取 AppKey
2. 创建群组并添加成员
3. 修改 `CONFIG` 中的 appKey 和 token
4. `reqGroupMembers` Hook 对接真实的群成员 API

## 结论

使用 Nexconn Web Chat UI 实现群聊 @提及页面**无需自行开发 @面板 UI**。`@nexconn/chatui` 的 `<nc-chatui-app>` 组件内置了完整的 @提及交互：

- 输入 `@` 自动弹出成员选择面板
- 通过 `reqGroupMembers` Hook 提供成员数据
- 通过 `ChatUICommand.MENTION_ALL` 控制是否支持 @所有人
- 消息中的 @内容自动高亮显示

开发者只需完成 SDK 初始化和 Hook 对接，即可获得与截图一致的群聊 @提及体验。
