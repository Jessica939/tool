# img2md

截图，按快捷键，直接粘贴。

写笔记时懒得手打 PPT 内容，每次都要开 LLM 网页转换太麻烦了，于是做了这个小工具，把整个流程压缩到三步。

## 功能

- 截图后按 `Ctrl+Alt+X`，自动识别图片内容并转换为 Markdown
- 公式自动转为 LaTeX（`$行内$` / `$$独立$$`）
- 表格、加粗、列表等结构完整保留
- 结果静默写入剪贴板，直接 `Ctrl+V` 粘贴到 Obsidian / Notion / Typora
- 系统托盘常驻，右键可设置开机自启

## 使用

**1. 安装依赖**

```bash
pip install -r requirements.txt
```

**2. 配置 API Key**

前往[阿里云百炼平台](https://bailian.console.aliyun.com/)获取 API Key，设置到环境变量：

```powershell
# Windows（永久生效）
[System.Environment]::SetEnvironmentVariable("DASHSCOPE_API_KEY", "your_key_here", "User")
```

**3. 运行**

```bash
python img2md.py
```

托盘图标出现后即可使用。截图 → `Ctrl+Alt+X` → `Ctrl+V`。

## 技术栈

- 视觉模型：[Qwen3-VL-Flash](https://bailian.console.aliyun.com/)（阿里云百炼）
- `pynput` 全局快捷键 / `pystray` 系统托盘 / `Pillow` 图像处理
