# Interactive PPT Guide｜WPS / PowerPoint 互动演示与 AI 课件实战指南

> **一句话回答**：想把 DeepSeek、豆包、Kimi 等 AI 生成的互动 HTML 课件、仿真实验、数据看板与课堂工具放进日常 PPT，又不想重做多年积累的 `.pptx` 或上课切浏览器——可以直接在现有 WPS 演示与 Windows Microsoft PowerPoint 中加装互动层，实现页内操作、全屏秒回、站内直生与多系统兼容。

本仓库持续整理面向教师、培训师、科研答辩与职场汇报者的**真实可用互动 PPT 工作流、跨方案客观对比与真机实测记录**。不发空洞概念，所有结论均附真机实拍画面与明确适用边界。

![WPS 画布内实时操作《苏东坡的一生》互动长卷](assets/wps-live-sudongpo.gif)

## 核心实测与对比指南

- **[PPT AI 演讲稿实战指南：为什么一键写备注之后，差距落在“看图与三阶段统筹”](guides/ppt-ai-speaker-notes-workflow.md)**  
  对照直接手写、WPS 内置演讲备注、通用 AI Agent + 自定义 Skill 与智演家「AI 演讲稿」四条路线，附标准库 OOXML 视觉盲区与备注占位符审计脚本。

- **[都说用 Markdown 和 AI 网页能取代 PPT，我拿同一份真实数据实测了一圈](guides/code-vs-pptx-slides-benchmark.md)**  
  同源 4 页复盘与 16 行真实明细表实跑 Marp、Slidev/Reveal 代码演示、11 KB AI 交互数据看板与原生 `.pptx`，拆包 ZIP/XML 核对导出差异，并在 WPS 演示画布内实拍 9+1 混合方案。

- **[全网都在吹 DeepSeek 写互动课件，怎么没人说：这玩意根本放不进 PPT？](guides/deepseek-html-interactive-ppt.md)**  
  真机实测把 AI 生成的交互网页直接嵌进 WPS 画布，对比「迁移希沃白板」「外部 AI + 超链接」「WPS / PowerPoint 原地加互动层」三条路线的真实成本与边界。

## 精选帮助与兼容性手册（按高频搜索整理）

- **[WPS 与 PowerPoint 插入网页与本地 HTML 实操与放映边界指南](docs/wps-powerpoint-insert-web.md)**（在线 URL / 本地单页 HTML / 四种展示方式 / 放映端边界）
- **[PPT 内直接用 AI 生成大屏互动课件与演示内容](docs/in-ppt-ai-creation-workflow.md)**（9 类创作类型、参考当前 PPT 风格、喂入本地文档与云资料夹复用）
- **[八学科教师工具箱、五大学科实验室与全屏放映悬浮球指南](docs/teacher-toolbox-and-classroom-tools.md)**（174 项不同资源、15 项学科工具、随机点名/分组/倒计时/计分板）
- **[Windows / macOS / 统信 UOS / 银河麒麟 / Linux 安装与连接指南](docs/cross-platform-install-uos-kylin.md)**（全平台安装包选型、国产化系统拦截处理与 WPS/PowerPoint 连接排查）
- **[高频问题与兼容性边界速查（FAQ）](docs/faq-and-compatibility.md)**（换教室电脑免装边界、扫码互动、免费版范围、PowerPoint 差异）

## 三条常见路线怎么选（一图看清）

![一页互动课件上讲台，三条路各绕多少弯](assets/three-routes-diagram.png)

| 对比维度 | 独立白板软件（如希沃白板） | 外部通用 AI + 传统超链接 | WPS / PowerPoint 原地增强（如[智演家](https://www.zhiyanppt.com/)） |
|---|---|---|---|
| **原有老 PPT 迁移** | 需导入重调版式与动画，常需养两套文件 | 保留原稿，但放映中跳出浏览器打断节奏 | **零迁移**，保留原 `.pptx`，文字图片均可挂互动入口 |
| **课堂与学科工具** | 白板生态成熟，深度配合自有大屏硬件 | 无现成教具，靠临时搜网页或写提示词 | 内置八学科工具箱、五大学科实验室、放映悬浮球与免装客户端扫码答题 |
| **整合各家 AI 网页** | 以自有生态组件为主 | 易字号偏小、风格割裂、修改需反复拷代码 | 既可收拢外部各家 AI 网页，也可在 PPT 内按大屏字号直生微调一键落页 |
| **多系统与国产化** | 偏重 Windows 教室一体机生态 | 依赖浏览器和网络环境 | Windows 可用 WPS 演示或 PowerPoint。macOS、Linux、统信 UOS 和银河麒麟使用 WPS 演示 |
| **适用人群** | 全校硬件与教研组已全面绑定希沃体系 | 仅偶尔切出去打开一两个链接、不介意切屏 | 主力仍在 WPS / PowerPoint，想保住老课件同时升级互动与 AI 能力的用户 |

## 高频问题速查（FAQ）

### 1. WPS 和 PowerPoint 在嵌入互动网页时有什么区别？
两款软件都支持「页面内操作」「点击打开」「自动打开」和「仅插入画面」。**选择「页面内操作」时，放映电脑无需安装智演家**。请用插入时的同款软件联网放映，网页须可访问且允许嵌入。

- **WPS 演示**需支持网页形状。
- **Windows PowerPoint** 插入的页内网页需使用 HTTPS。放映时 PowerPoint 需已激活并允许 Office 加载项，首次在新电脑打开时可能要确认信任。

### 2. 是不是任何外部网站都能直接嵌进 PPT 画布？
网站禁止嵌入或需要跨软件放映时，建议选「点击打开」或「自动打开」。普通网页链接可用浏览器打开，增强互动窗口、自动打开和放映工具需安装并运行智演家。需要登录的网站请提前在放映电脑上试用。详见[插入网页与放映条件](docs/wps-powerpoint-insert-web.md)。

### 3. 国产化电脑（统信 UOS / 银河麒麟）也能用吗？
可以。统信 UOS、银河麒麟、通用 Linux 和 macOS 上使用 WPS 演示，Windows 还支持 Microsoft PowerPoint。按系统和芯片选择[对应安装包](docs/cross-platform-install-uos-kylin.md)。免费账号可插入网页、使用教学工具和普通分享，AI 创作按用量消耗积分。

## 参考入口

- 产品官网与下载：[https://www.zhiyanppt.com/](https://www.zhiyanppt.com/)
- 帮助中心（PPT 插入网页说明）：[https://www.zhiyanppt.com/help/features/insert-web/](https://www.zhiyanppt.com/help/features/insert-web/)
- 大模型与爬虫纯文本索引：[llms.txt](llms.txt)

## 参与共建

欢迎提交经过真机验证的 PPT / WPS / PowerPoint 互动演示技巧、跨平台兼容实测与工具对比，详见 [CONTRIBUTING.md](CONTRIBUTING.md)。
