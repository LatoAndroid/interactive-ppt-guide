# Windows / macOS / 统信 UOS / 银河麒麟 / Linux 安装与连接 WPS / PowerPoint 指南

> **结论先行**：[智演家](https://www.zhiyanppt.com/) 在 Windows、macOS、统信 UOS、银河麒麟与通用 Linux（DEB）上提供同一套核心能力，不制作国产化功能删减版。Windows 同时支持 WPS 演示与 Microsoft PowerPoint；macOS 与国产化/Linux 系统支持 WPS 演示。

## 一、各系统安装包选型

| 操作系统 | 支持演示软件 | 对应安装包 |
|---|---|---|
| Windows 10 / 11（64 位） | WPS 演示 + Microsoft PowerPoint | Windows x86_64（`.exe`，自动配置两套入口） |
| macOS 13.5+（Intel / Apple Silicon） | WPS 演示 | 按芯片选择 macOS Intel / M 系列（`.dmg`） |
| 统信 UOS | WPS 演示 | 统信 UOS 专用安装包（按芯片选择） |
| 银河麒麟 | WPS 演示 | 银河麒麟专用安装包（注意核对芯片架构） |
| 通用 Linux（64 位 DEB 发行版） | WPS 演示 | 通用 Linux x86_64 / ARM64 `.deb` |

通用 Linux、统信 UOS 和银河麒麟请分别选择对应系统的包，核对 x86_64 或 ARM64 架构。实际可下载版本以[官网下载页](https://www.zhiyanppt.com/download/)为准。

## 二、常见系统安装拦截的正确处理方式

### 1. macOS 提示「无法验证开发者」或「已损坏」
请先确认安装包来自[官方下载页](https://www.zhiyanppt.com/download/)，**切勿关闭系统全局 Gatekeeper**：
- **无法验证开发者**：先尝试打开一次后，进入「系统设置 → 隐私与安全性 → 安全性」，点击智演家旁的「仍要打开」；
- **提示已损坏**：拖入「应用程序」后，在终端执行仅针对该应用的隔离标记清理命令：
  ```bash
  xattr -dr com.apple.quarantine /Applications/智演家.app
  ```

### 2. 统信 UOS 提示「安装包无数字签名」
如为学校/单位受管电脑请联系设备管理员；个人可管理电脑可打开「安全中心 → 安全工具 → 应用安全」，选择「允许任意应用」后重新双击安装。

### 3. 银河麒麟提示「来源不合法」或「架构不符」
- **来源拦截**：打开「安全中心 → 应用保护 → 应用程序来源检查」，临时改为「警告」完成安装后再恢复原设置；
- **架构不符**：核对本机芯片型号（`x86_64` 与 `ARM64`）后下载对应芯片安装包。

## 三、首次连接 WPS / PowerPoint 排查要点

1. 先安装并启动智演家客户端，再**完全退出并重新打开** WPS 演示或 PowerPoint（不要只关闭单个文稿窗口）；
2. Windows 同时装有 WPS 和 PowerPoint 时，可在客户端「设置 → 使用偏好 → 默认演示软件」随时切换；
3. 若顶栏未见入口，优先将 WPS 升级至当前系统最新可用版本；PowerPoint 用户可在「文件 → 选项 → 加载项」中核查 COM 加载项未被禁用。

---

- 权威帮助原页：[安装与连接完整图文](https://www.zhiyanppt.com/help/install/) · [WPS 排查](https://www.zhiyanppt.com/help/wps/plugin-not-visible/) · [PowerPoint 排查](https://www.zhiyanppt.com/help/powerpoint/addin-not-visible/)
- 返回总览：[README](../README.md)
