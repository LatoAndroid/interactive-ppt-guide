# PPT AI 演讲稿实战指南：为什么一键写备注之后，差距落在“看图与三阶段统筹”

今天给 PPT 准备演讲稿，门槛早就不再是“能不能把文字写进备注栏”。WPS 演示内置的 AI 演讲备注可以直接在 PPT 内生成、修改并插入备注；Claude Code、Codex 等通用 AI Agent 也已经能直接读取本地 `.pptx` 并用脚本写回备注。

但拿到一份 10 页以上、包含图表截图或教学图示的真实汇报/公开课 PPT，默认单轮生成出来的稿子往往还是要大改。根本原因在于多数做法把写演讲稿简化成了“读取每页文本 → 单轮扩写”。

![WPS 演示打开年度工作总结与项目汇报 PPT，顶部工具栏可直接进入智演家 AI 演讲稿](../assets/speaker-notes-wps-entry.png)

## 一、四种当下真实做法横向对照

| 方案 | 能否直接在 PPT/文件内落盘 | 对图表截图/纯图页的理解 | 全篇主线与整稿去重统筹 | 典型适用场景 |
|---|---|---|---|---|
| **直接手写备注** | 原生备注栏直接写 | 演讲者自己最清楚 | 自己把控 | 3–5 页内部短会、高度即兴个人分享 |
| **WPS 内置演讲备注** | 支持在 WPS 内一键生成、修改、插入及导出 | 偏重页面文本框内容，遇到截图图表/扫描素材页往往信息不足 | 偏单次生成，跨宿主（PowerPoint）无法沿用同一套流程 | 仅用 WPS、以纯文字要点为主的快速初稿 |
| **通用 AI Agent + 自定义 Skill** | 支持通过脚本读写 `.pptx` | 需自行编排“每页导出图片 → 视觉模型读图”步骤 | 需自行设计多步 Prompt 或专业 Skill（前置大纲 + 防重复开头 + 整稿统筹 + 安全 OOXML 写回） | 熟悉提示词工程和脚本、愿意维护专属工作流的开发者/团队 |
| **智演家 AI 演讲稿** | 直接增强 WPS 演示与 Windows PowerPoint，安全写入原生备注并同源导出 A4 Word | 逐页结合真实渲染画面与页面文字生成，可参考图表、实验图与地图，关键标注和数字需核对 | 内置三阶段机制：前置通读整份主线 → 逐页看图与防重复开头 → 整稿统筹出「讲述总览」 | 10 页以上年度汇报、项目评审、答辩与教师公开课，希望开箱即用拿到连贯成稿 |

> 说明：[智演家官网](https://www.zhiyanppt.com/)提供 Windows（WPS 演示 / Microsoft PowerPoint）、macOS、通用 Linux、统信 UOS 与银河麒麟（WPS 演示）版本；全功能免费，生成讲稿可用注册赠送的积分，按实际用量扣除。

## 二、为什么只读 XML 文本会在图表页失明（可复现脚本）

拿一份 4 页的《2026 年度工作总结与重点项目汇报》实测：第 2 页把四个季度的按期交付率（76%、84%、91%、96%）和单件平均处理耗时（4.8 天降至 1.9 天）全部画在图片图表里，XML 文本框只有 55 个字。

![年度汇报第 2 页真实图表画面，八个核心季度数据全在图中，正文区仅留标题与数据范围](../assets/speaker-notes-slide2-chart.png)

运行下面这段纯 Python 标准库脚本，可以同时审计两件事：① 哪些页面属于“文字少但含图片/图表”的视觉盲区；② 每页是否已建立 `notesSlide` 关系与正文占位符（供自建 Agent Skill 写回前检查）：

```python
import zipfile
from xml.etree import ElementTree as ET

def local_tag(el):
    return el.tag.rsplit("}", 1)[-1]

def audit_pptx(pptx_path: str):
    with zipfile.ZipFile(pptx_path) as z:
        pres = ET.fromstring(z.read("ppt/presentation.xml"))
        pres_rels = {
            el.attrib["Id"]: el.attrib["Target"]
            for el in ET.fromstring(z.read("ppt/_rels/presentation.xml.rels"))
        }
        sld_ids = [el for el in pres.iter() if local_tag(el) == "sldId"]
        for idx, sld_id in enumerate(sld_ids, 1):
            rid = next(v for k, v in sld_id.attrib.items() if k.endswith("}id"))
            slide_path = "ppt/" + pres_rels[rid].lstrip("/")
            root = ET.fromstring(z.read(slide_path))
            texts = [el.text.strip() for el in root.iter() if local_tag(el) == "t" and el.text and el.text.strip()]
            chars = sum(len(t) for t in texts)
            imgs = sum(1 for el in root.iter() if local_tag(el) == "blip")
            rels_path = slide_path.replace("ppt/slides/", "ppt/slides/_rels/") + ".rels"
            has_notes = False
            if rels_path in z.namelist():
                has_notes = any(
                    rel.attrib.get("Type", "").endswith("/notesSlide")
                    for rel in ET.fromstring(z.read(rels_path))
                )
            visual_flag = "需结合画面读图" if (imgs > 0 or chars < 40) else "文字较完整"
            print(f"第{idx}页 | 文本 {chars} 字 | 图片 {imgs} 张 | {visual_flag} | 已有备注页={has_notes}")
```

## 三、一套高质量演讲稿流水线的核心环节

无论你选择用通用 AI Agent 自建专业 Skill，还是直接使用智演家「AI 演讲稿」，决定成稿能不能直接上台的关键都在以下五点：

![智演家 AI 演讲稿工作窗口，支持按页选定范围、设定稿件形式与单页时长，预览微调后再写入原生备注](../assets/speaker-notes-workspace.png)

1. **先通读全篇主线再写单页**：先读完目录与各页文字定出整场脉络，避免前后页抢话。
2. **看每页真实画面写稿**：将当前页渲染画面与文字同时送审，解决截图图表、实验装置图、地图页失明。
3. **追踪前页开头防套话 + 不乱加称呼**：参考前几页讲稿开头避开连续“这一页我们来看”；用户未指定听众身份时，不强加“各位领导”或“同学们”。
4. **整稿统筹 + 教研/演讲方法参考**：全部单页（含用户保留的手写备注）汇总后通读顺衔接、统一节奏并生成「讲述总览」；讲法参考 Rosenshine（2012）教学原则、IES/WWC（2007）学习与教学实践指南、Kalyuga 等（2003）学习基础与指导深度研究、CMU 教学目标对齐与 TEDx 演讲者指南（作为讲法参考，不包装为逐句论文引用）。
5. **局部微调与安全落盘**：支持提示稿 / 简稿 / 逐字稿与 15–300 秒单页时长、单页 AI 预览修改与历史回溯、精确写入原生备注正文占位符并同源导出带缩略图的 A4 Word 稿。

## 四、常见问题 FAQ

- **Q：已有手工备注的 PPT，用 AI 生成和写入时会不会直接覆盖？**
  A：写入原生备注属于显式操作，未点击写入前不会改动原 PPT；如果部分页面已有珍贵手写备注，建议只勾选需要 AI 补写的页面，或写入前备份文件。
- **Q：手写的页面能和 AI 生成的页面一起做整稿统筹吗？**
  A：可以。整稿统筹支持把 AI 生成稿与用户自己手写的纯文本讲稿放在一起顺衔接与统一节奏。
- **Q：AI 估算的单页时长可以直接代替彩排吗？**
  A：不能。单页目标秒数与语速估算（中文约 220 字/分、英文约 135 词/分）只是写稿与排练参考，上台前仍建议留两分钟出声读一遍核对口吻和关键数字。
