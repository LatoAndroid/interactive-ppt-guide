# 开源排查脚本工具集（Python 3 标准库，零依赖）

本目录下所有脚本均只依赖 Python 3 标准库，独立于具体商业插件，可用于日常排查 PPTX 讲稿盲区、网页嵌入响应头、单页 HTML 离线依赖以及各系统 WPS JS 加载项注册状态。

## 1. 审计 `.pptx` 演讲稿视觉盲区与备注占位符

```bash
python3 scripts/pptx_notes_audit.py /path/to/deck.pptx
python3 scripts/pptx_notes_audit.py /path/to/deck.pptx --format json
python3 scripts/pptx_notes_audit.py /path/to/deck.pptx --format csv
```

快速找出哪些幻灯片正文文字很少但含图表或图片（只读 XML 文本容易失明），并核对每页是否已存在 `notesSlide`。

## 2. 预检网页响应头是否允许嵌进 PPT 页面内操作

```bash
python3 scripts/check_embeddable.py https://example.com
python3 scripts/check_embeddable.py https://example.com --json
```

检查最终跳转地址是否为 HTTPS、是否返回 `X-Frame-Options: DENY / SAMEORIGIN` 或受限的 `Content-Security-Policy: frame-ancestors`。注意：登录墙、JS 跳框脚本与现场防火墙仍需在放映机实放验证。

## 3. 检查单页 HTML 的外部 CDN / 字体 / 远程资源与体积上限

```bash
python3 scripts/html_offline_check.py /path/to/courseware.html
python3 scripts/html_offline_check.py /path/to/courseware.html --max-mib 32 --json
```

列出单页 HTML 引用的外部脚本、样式、字体、远程图音与相对路径资源，并核对单文件体积（默认 32 MiB），提前规避断网教室白屏。

## 4. 列出本机 WPS JS 加载项（Windows / macOS / 统信 UOS / 银河麒麟 / Linux）

```bash
python3 scripts/wps_jsaddon_list.py
python3 scripts/wps_jsaddon_list.py --os linux --json
python3 scripts/wps_jsaddon_list.py --dir ~/.local/share/Kingsoft/wps/jsaddons
```

自动按系统定位 WPS `jsaddons` 目录并解析 `publish.xml` 与 `authaddin.json`，直观核对已安装的 WPS JS 加载项版本、宿主类型与启用状态。
