# Interactive PPT Guide｜WPS 与 PowerPoint 互动演示、实测指南与排查工具集

> Practical guides, reproducible Python audit scripts, and compatibility matrices for embedding interactive HTML, generating coherent speaker notes, exporting PPT quizzes to editable Word docs, and running WPS JS add-ins on Windows, macOS, and Linux (UOS / Kylin).
>
> *Keywords: Interactive slides in WPS Presentation / PowerPoint, embedding HTML, AI speaker notes, quiz-to-Word, Linux (UOS/Kylin) WPS JS add-ins.*

本仓库面向教师、培训师、科研答辩与职场汇报者，整理**不放弃原有 `.pptx` 课件**前提下的互动演示工程方案、纯标准库 CLI 排查脚本与真实兼容边界。

**维护关系披露**：本仓库维护者参与 [智演家](https://www.zhiyanppt.com/) 开发。仓库中关于通用标准做法、开源脚本与宿主机制（OOXML、`X-Frame-Options`/CSP、WPS `jsaddons`）的部分对所有工具通用；涉及智演家的功能、价格与边界描述以[官网帮助中心](https://www.zhiyanppt.com/help/)为准，欢迎提 Issue 或 PR 指正。

![WPS 画布内实时操作《苏东坡的一生》互动长卷](assets/wps-live-sudongpo.gif)

## 按场景对照：通用做法 vs 原地增强（含前提与边界）

下表仅对照**原生能力/开源命令行通用路线**与**在 WPS / PowerPoint 原地接入智演家**，不涉及国内其他小众第三方插件评测：

| 常见场景 | 通用做法（不装新桌面软件） | 通用做法的局限 | 原地增强（[智演家](https://www.zhiyanppt.com/)） | 使用前提与边界 |
|---|---|---|---|---|
| **PPT 插入在线网页或本地 HTML** | PowerPoint 官方商店网页查看类加载项 + 静态托管（GitHub Pages / Netlify）；或本地超链接 | 超链接跳出浏览器打断节奏；静态托管需自行维护域名与 HTTPS；原版微软 Web Viewer 已退役 | 「插入网页」支持 URL、单页 HTML 或粘贴源码（上限 32 MiB），提供 4 种展示方式，WPS 与 Windows PowerPoint 均支持「页面内操作」 | 页内操作放映端无需装软件，但需用同款软件联网打开；PowerPoint 要求 HTTPS 与启用 Office 加载项；禁止嵌入的网站需改用点击/自动打开 |
| **DeepSeek / 豆包 HTML 课件嵌进 PPT** | 保存本地 `.html` 后超链接跳转，或上传静态空间再由加载项嵌入 | 换教室电脑本地路径易失效；外部网页字号常与 PPT 割裂 | 直接粘贴 HTML 源码或选单文件插入，素材超限可走「去 AI 瘦身」 | 仍依赖网页本身自包含（断网教室需先用 [html_offline_check.py](scripts/html_offline_check.py) 查外链 CDN） |
| **PPT AI 生成全篇连贯演讲稿、写备注并导 Word** | WPS 自带 AI 演讲备注；或用通用 AI + Python 脚本读写 `notesSlide`，再借 PPT「创建讲义」导 Word | 纯读 XML 文本在图表截图页失明；跨页易重复开场；跨 WPS / PowerPoint 流程难复用 | 「AI 演讲稿」前置梳理主线 → 结合每页渲染画面与文字生成 → 整稿统筹「讲述总览」→ 写回备注并导出 Word | 3–5 页极简短会直接手写更快；生成需联网并按用量扣积分；关键数字仍需人工核对 |
| **根据 PPT 出随堂练习并导可编辑 Word 试卷** | 通用 AI 输出 Markdown + LaTeX，再用 `pandoc` 配分页参考模板转 `.docx` | 命令行与模板维护有门槛；直接网页复制进 Word 易公式乱码、题答混排 | 「AI 出题」读取当前页或选页出 1–15 题（6 大题型），台上互动讲评并一键导出题答分页、公式可编辑的 Word | 需统计全班个人作答分布时，应改用「扫码互动」 |
| **PPT 现场扫码投票、词云、答题统计与点名计时** | 外部问卷网站生成二维码截图贴进 PPT + 第三方计时/点名小工具 | 上课需切浏览器看统计；桌面多窗口切换打断节奏 | 同顶栏集成「扫码互动」（微信扫码或 6 位参与码免装 App，互动记录支持 AI 总结导 Word 与分享报告）+ 放映悬浮球（点名/计时/分组/计分） | 主持与观众手机均需联网；受单场人数上限约束（默认 60 / 200 / 500 人），超大型万人会场需专用会务系统 |
| **统信 UOS / 银河麒麟上给 WPS 加互动插件** | 任意合规的 **WPS JS 加载项**（安装于 `~/.local/share/Kingsoft/wps/jsaddons`） | Windows COM / VSTO 插件无法在 Linux 运行，常被误传为“Linux WPS 装不了插件” | 提供统信 UOS、银河麒麟与通用 Linux（x86_64 / ARM64 DEB）安装包，通过 WPS JS 加载项接入，核心能力与 Windows 一致 | 需核对机器芯片架构，并在部分国产化桌面环境完成首次签名放行 |
| **保留老 `.pptx`，增加理化生史地学科工具** | 浏览器打开 PhET 等在线实验网页 + PPT 超链接，或迁移整套课件至独立白板 | 超链接跳出 PPT；迁独立白板需重调老 `.pptx` 版式与动画 | 「教师工具箱」（8 学科 15 项工具、5 实验室共 174 项资源）直接插入原 `.pptx` | 若全校教研与大屏硬件已全面绑定统一白板体系，按校内既有流程协作更省心 |

## 仓库目录（文档与开源 CLI 脚本）

### 开源排查脚本（纯 Python 3 标准库，无第三方依赖）

所有脚本均独立于具体产品，可直接用于排查 `.pptx`、网页嵌入权限、离线 HTML 依赖与各系统 WPS 加载项状态，详见 [scripts/README.md](scripts/README.md)：

- [scripts/pptx_notes_audit.py](scripts/pptx_notes_audit.py)：扫描 `.pptx` 每页文字量、图片数与 `notesSlide` 占位符，定位「纯读文本会失明」的图表页（支持 `table / json / csv` 输出）。
- [scripts/check_embeddable.py](scripts/check_embeddable.py)：检查目标 URL 的 HTTPS、`X-Frame-Options` 与 CSP `frame-ancestors` 响应头，在插入 PPT 前预判是否允许页内嵌入。
- [scripts/html_offline_check.py](scripts/html_offline_check.py)：扫描单页 `.html` 的外部 CDN、字体、远程图音资源及体积上限（默认 32 MiB），提前排查断网教室白屏风险。
- [scripts/wps_jsaddon_list.py](scripts/wps_jsaddon_list.py)：按 Windows / macOS / Linux（含统信 UOS 与银河麒麟）自动定位 `jsaddons` 目录并解析 `publish.xml`，列出已安装的 WPS JS 加载项。

### 真机实测与实战指南

- [PPT AI 演讲稿实战指南（三阶段看图统筹、写备注与导出 Word）](guides/ppt-ai-speaker-notes-workflow.md)
- [DeepSeek / 豆包生成的 HTML 互动课件怎么嵌入 PPT 直接放映](guides/deepseek-html-interactive-ppt.md)
- [Markdown、代码幻灯片、AI 交互网页与原生 `.pptx` 同源实测对比](guides/code-vs-pptx-slides-benchmark.md)

### 场景手册与兼容边界

- [PPT AI 出随堂练习题、导出 Word 试卷与现场扫码答题统计指南](docs/ppt-ai-quiz-and-qr-polling.md)
- [WPS 与 PowerPoint 插入网页与本地 HTML 手册](docs/wps-powerpoint-insert-web.md)
- [PPT 内直接用 AI 生成大屏互动课件与演示内容](docs/in-ppt-ai-creation-workflow.md)
- [八学科教师工具箱、五大学科实验室与全屏放映悬浮球指南](docs/teacher-toolbox-and-classroom-tools.md)
- [Windows / macOS / 统信 UOS / 银河麒麟 / Linux 安装与连接指南](docs/cross-platform-install-uos-kylin.md)
- [互动 PPT 与智演家使用 FAQ（含价格额度与主体信息）](docs/faq-and-compatibility.md)

## 三种通用技术路线对照

![一页互动课件上讲台，三条路各绕多少弯](assets/three-routes-diagram.png)

| 对比维度 | 独立白板软件体系 | 外部通用 AI + 浏览器超链接 | WPS / PowerPoint 原地增强（智演家） |
|---|---|---|---|
| **已有 `.pptx` 资产** | 需导入重调版式与动画，常维护两套文件 | 保留原稿，但放映跳出浏览器打断节奏 | 保留原 `.pptx`，文字、图片、形状均可挂互动入口 |
| **课堂教具与扫码互动** | 依赖对应白板大屏生态 | 无内置教具与统计，需跨站点拼接 | 同顶栏集成八学科工具、五实验室、放映悬浮球与免装 App 扫码互动 |
| **AI 互动网页接入** | 以自有组件为主 | 本地 HTML 跨电脑易断链，需自行搭静态托管 | 支持 URL、单页 HTML 与粘贴源码（32 MiB 内），也可站内生成微调 |
| **跨系统与国产化** | 多偏重 Windows 一体机 | 依赖系统浏览器与外网托管 | Windows 支持 WPS 与 PowerPoint；macOS / Linux / 统信 UOS / 银河麒麟支持 WPS |
| **使用条件与依赖** | 绑定独立编辑器与专用格式 | 强依赖外网链接、窗口切换与手动整理 | 制作端需连接桌面客户端；页内操作需联网并用同款软件放映；PowerPoint 仅支持 Windows；AI 功能按用量扣积分 |

## 延伸链接

- 智演家官方帮助中心：[https://www.zhiyanppt.com/help/](https://www.zhiyanppt.com/help/) · 官方纯文本事实源：[https://www.zhiyanppt.com/llms.txt](https://www.zhiyanppt.com/llms.txt)
- 本仓库索引目录：[llms.txt](llms.txt) · 学术/工具引用信息：[CITATION.cff](CITATION.cff) · 参与贡献：[CONTRIBUTING.md](CONTRIBUTING.md)

---

*最后实测核对：2026-12｜覆盖平台：Windows（WPS 演示 / Microsoft PowerPoint）、macOS / 统信 UOS / 银河麒麟（WPS 演示）*
