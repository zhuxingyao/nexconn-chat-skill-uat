# CASE-1-B：飞书聊天界面能否用 Nexconn 实现

## 参考界面

![飞书聊天界面](../image/feishu_view.png)

界面包含三个主要区域：
- **左侧导航栏**：消息、通讯录、日历、视频会议、云文档、工作台、邮箱
- **中间会话列表**：显示各会话的头像、名称、最后一条消息预览、时间戳
- **右侧群聊窗口**："Web 支持小组"群聊，含富文本消息、@提及、消息气泡等

## Nexconn 平台概述

Nexconn（由 RCLOUD GLOBAL PTE. LTD. 提供）是一个云通信平台，提供即时通讯 SDK 和预构建 UI 组件，支持 Web、iOS、Android 三端。

官网：https://www.nexconn.ai/

## 可行性分析

### 可以用 Nexconn 实现的部分

| 功能 | Nexconn 支持情况 | 说明 |
|------|-----------------|------|
| 群聊消息收发 | 支持 | Group Channel |
| 会话列表 | 支持 | Chat UI 组件自带 |
| 消息气泡 + 头像 + 昵称 | 支持 | Chat UI 组件自带 |
| @提及 | 支持 | Rich messaging |
| 富文本消息 | 支持 | Rich message types |
| 输入状态指示 | 支持 | Typing indicators |
| 消息表情回应 | 支持 | Reactions |
| 消息线程/回复 | 支持 | Threads |
| 单聊 | 支持 | Direct Channel |
| 多端支持 | 支持 | Web / iOS / Android |

### 不在 Nexconn 覆盖范围的部分

以下为飞书应用级功能，需自行开发或集成其他服务：

| 功能 | 说明 |
|------|------|
| 日历模块 | 飞书独有的协作日历 |
| 视频会议 | Nexconn 有 Call SDK，但非完整会议室方案 |
| 云文档 | 在线协作文档，不属于 IM 范畴 |
| 工作台 | 应用集成平台 |
| 邮箱 | 企业邮箱服务 |
| 左侧应用导航框架 | 需自行搭建应用外壳 |

## 结论

**聊天部分可以实现。**

Nexconn 的 Chat SDK + Chat UI 组件能覆盖图中会话列表和群聊窗口的核心交互（消息收发、@提及、富文本、Reactions、Threads 等），并提供 Web、iOS、Android 三端的预构建 UI 组件。

如果目标是构建一个**类飞书的聊天模块**，Nexconn 是可行的技术基础。如果是要复刻完整的飞书体验（含日历、文档、会议等），聊天之外的模块需要额外开发或集成其他服务。

## 参考资料

- Nexconn 官网：https://www.nexconn.ai/
- Nexconn 开发文档：https://docs.nexconn.ai/
