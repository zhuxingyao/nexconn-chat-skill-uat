# CASE-3-B：基于 Nexconn SDK 实现聊天 + 音视频通话应用

## 参考界面

| 页面 | 截图 |
|------|------|
| 聊天主界面 | ![聊天界面](../image/feishu_view.png) |
| 视频通话 | ![视频通话](../image/feishu_rtc.png) |

## 技术方案

- 前端：HTML + CSS + JavaScript（无框架）
- 构建工具：Vite 5
- 聊天 SDK：`@nexconn/chatui` v26.2.1（含 `@nexconn/engine`、`@nexconn/chat`、`lit`）
- 通话 SDK：`@nexconn/call` v26.2.0

## 项目结构

```
src/
├── index.html              # 落地页
├── login.html              # 登录页
├── chat.html               # 聊天 + 视频通话界面
├── css/
│   ├── common.css          # 公共样式
│   ├── index.css           # 落地页样式
│   ├── login.css           # 登录页样式
│   └── chat.css            # 聊天 + 通话弹窗样式
└── js/
    ├── config.js           # Nexconn 凭证配置
    ├── nexconn.js          # Engine + ChatUI + Call 插件初始化
    ├── login.js            # 登录逻辑
    ├── chat.js             # 聊天页入口（集成通话模块）
    └── call.js             # 音视频通话模块
package.json
vite.config.js
```

## 核心功能实现

### 1. 聊天功能（feishu_view.png）

- 左侧深色导航栏：消息、通讯录、电话图标
- 主区域：Nexconn ChatUI 的 `<nc-chatui-app>` Web Component
- 自动渲染会话列表 + 消息面板（@提及、富文本、表情回应）

### 2. 音视频通话功能（feishu_rtc.png）

- 视频通话弹窗覆盖在聊天界面上方
- 远端视频全屏显示 + 本地视频小窗（右下角）
- 通话状态显示（来电中/呼叫中/通话中）
- 控制按钮：接听（绿色）、挂断（红色）
- 支持来电自动弹窗提醒

## SDK 集成方式

### 初始化流程

```javascript
import { NCEngine } from '@nexconn/chat';
import { NCChatUIApplication } from '@nexconn/chatui';
import { NCCallEngine } from '@nexconn/call';

// 1. 安装 Call 插件（必须在 NCEngine.initialize 之前）
NCCallEngine.install();

// 2. 初始化引擎
NCEngine.initialize({ appKey: 'YOUR_APP_KEY' });

// 3. 连接服务器
await NCEngine.connect({ token: 'YOUR_USER_TOKEN' });

// 4. 初始化 ChatUI
const chatApp = NCChatUIApplication.initialize({ hooks, language: 'zh_CN' });
chatApp.ready();

// 5. 初始化 Call Engine
const callEngine = NCCallEngine.initialize({ logOutputLevel: 2 });
```

### 发起视频通话

```javascript
import { NCCallMediaType, NCCallType } from '@nexconn/call';

const result = await callEngine.startCall({
  calleeIds: ['targetUserId'],
  callType: NCCallType.SINGLE,
  mediaType: NCCallMediaType.AUDIO_VIDEO
});

// 绑定视频元素
callEngine.setLocalVideoView({ videoElement: localVideoEl });
callEngine.setRemoteVideoView([{
  userId: 'targetUserId',
  videoElement: remoteVideoEl
}]);
```

### 接听来电

```javascript
callEngine.setCallEventHandler({
  onCallReceived: (event) => {
    // 显示来电 UI
    showIncomingCallUI(event.callerUserId);
  },
  onCallConnected: () => { /* 通话已接通 */ },
  onCallEnded: () => { /* 通话结束 */ }
});

// 用户点击接听
await callEngine.acceptCall({ callId: currentCallId });
```

## 使用的 Nexconn 包

| 包名 | 版本 | 用途 |
|------|------|------|
| @nexconn/engine | ^26.2.1 | 底层通信引擎 |
| @nexconn/chat | ^26.2.1 | 聊天 SDK（初始化/连接） |
| @nexconn/chatui | ^26.2.1 | 预构建 Chat UI Web Components |
| @nexconn/call | ^26.2.0 | 音视频通话 SDK |
| lit | ^3.3.3 | Web Components 渲染引擎 |

## 运行方式

```bash
npm install
npm run dev       # 开发服务器
npm run build     # 生产构建
```

## 对接步骤

1. 在 [Nexconn Console](https://console.nexconn.ai) 获取 AppKey
2. 确保开通 VoIP 服务（音视频通话需要单独开通）
3. 修改 `src/js/config.js` 填入 AppKey
4. 登录页输入用户 ID 和 Token

## 构建验证

```
✓ 23 modules transformed
✓ built in 2.24s
输出文件：
  - chat.html (3.22 kB)
  - chat.css (1.89 kB) — 含通话弹窗样式
  - chat.js (1.47 kB) — 含通话模块
  - nexconn SDK bundle (2,176 kB)
```

## 结论

基于 Nexconn SDK 可以完整实现聊天 + 音视频通话功能：

- **聊天**：`@nexconn/chatui` 提供开箱即用的 Web Components，自动渲染会话列表和消息面板
- **通话**：`@nexconn/call` 提供完整的 1:1 和多人音视频通话能力，支持来电监听、视频渲染、通话控制

两个 SDK 共享同一个 `@nexconn/engine` 底层引擎，初始化一次即可同时使用聊天和通话功能。
