---
layout: home

hero:
  name: DCC Buddy for Maya
  text: 通过 MCP 绑定角色与制作动画
  tagline: 查询关节、编辑动画曲线、检查姿势。独立服务进程处理 MCP 请求，Maya 在主线程执行场景操作。
  image:
    light: /dcc-buddy-rig-light.svg
    dark: /dcc-buddy-rig-dark.svg
    alt: 纸鹤翅膀上的关节链与控制环
  actions:
    - theme: brand
      text: 快速开始
      link: /zh/guide/getting-started
    - theme: alt
      text: 在 GitHub 查看
      link: https://github.com/dcc-mcp/dcc-mcp-maya

features:
  - icon: 🤖
    title: 原生 MCP 协议
    details: 实现 2025-03-26 版 MCP Streamable HTTP 规范，兼容 Claude Desktop、Cursor、OpenClaw 及任意 MCP 宿主。
  - icon: 🎬
    title: 170+ Typed Maya 工具
    details: 内置 24 个 Maya Skill 包，覆盖场景管理、几何体、材质、动画、灯光绑定、渲染、绑定、UV、交换、管线工作流与实时开发诊断。
  - icon: 📸
    title: 视口截图
    details: 一次 MCP 调用即可将任意 Maya 视口捕获为 base64 编码的 PNG 图像，完美支持 AI 视觉反馈循环。
  - icon: 🔌
    title: 默认 Sidecar Gateway
    details: 插件部署默认启动 dcc-mcp-server sidecar 作为标准运行时，将 HTTP 与 gateway 工作放在 Maya 进程外，再安全调度回 Maya 执行场景操作。
  - icon: ⚡
    title: 渐进式 Skill 架构
    details: 启动时保持精简工具面，通过 dcc_capability_manifest 发现未加载能力，再按需加载领域 Skill。
  - icon: 🐍
    title: Maya 2020+ / Python 3.7+
    details: 支持 Maya 内嵌 Python 3.7+ 运行时，模块包覆盖 Maya 2022 至 2026。
---
