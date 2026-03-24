"""
img2md.py - 图片转 Markdown 工具 v2.0
系统托盘运行，Ctrl+Alt+M 触发识别，右键托盘图标退出
"""

import base64
import io
import re
import threading
import winreg
from PIL import Image, ImageDraw, ImageGrab
import pyperclip
from openai import OpenAI
from pynput import keyboard
from plyer import notification
import pystray

# ── 配置区 ──────────────────────────────────────────────
import os
API_KEY   = os.environ.get("DASHSCOPE_API_KEY", "")  # 从环境变量读取
MODEL     = "qwen3-vl-flash"
BASE_URL  = "https://dashscope.aliyuncs.com/compatible-mode/v1"
HOTKEY    = "<ctrl>+<alt>+x"
APP_NAME  = "img2md"
# ────────────────────────────────────────────────────────

PROMPT = """你是一个专业的排版引擎。请将图片中的所有内容转换为规范的 Markdown 格式。

规则：
- 行内公式用 $…$，独立公式用 $$…$$
- 使用图片原语言
- 保留表格、加粗、斜体、列表等原有结构
- 直接输出 Markdown 内容，不要有任何解释、寒暄或代码块包裹（不要输出 ```markdown）
- 识别不确定的字符用 [?] 标注"""

_processing = False
_lock = threading.Lock()


# ── 托盘图标（动态生成，无需外部图片文件）──────────────────
def make_icon() -> Image.Image:
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([4, 4, 60, 60], fill="#4A90D9")
    d.text((18, 18), "M", fill="white")
    return img


# ── 开机自启（写入/删除注册表）─────────────────────────────
def _reg_key():
    return winreg.OpenKey(
        winreg.HKEY_CURRENT_USER,
        r"Software\Microsoft\Windows\CurrentVersion\Run",
        0, winreg.KEY_SET_VALUE | winreg.KEY_QUERY_VALUE,
    )

def is_autostart() -> bool:
    try:
        with _reg_key() as k:
            winreg.QueryValueEx(k, APP_NAME)
            return True
    except FileNotFoundError:
        return False

def set_autostart(enable: bool, exe_path: str = ""):
    with _reg_key() as k:
        if enable:
            winreg.SetValueEx(k, APP_NAME, 0, winreg.REG_SZ, exe_path)
        else:
            try:
                winreg.DeleteValue(k, APP_NAME)
            except FileNotFoundError:
                pass


# ── 核心逻辑 ───────────────────────────────────────────────
def notify(title: str, message: str):
    notification.notify(app_name=APP_NAME, title=title, message=message, timeout=4)


def get_image_from_clipboard() -> bytes:
    img = ImageGrab.grabclipboard()
    if img is None:
        raise ValueError("剪贴板中没有图片，请先截图。")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def call_qwen(image_bytes: bytes) -> str:
    b64 = base64.b64encode(image_bytes).decode()
    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[{
            "role": "user",
            "content": [
                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
                {"type": "text", "text": PROMPT},
            ],
        }],
        timeout=30,
    )
    return resp.choices[0].message.content


def clean(text: str) -> str:
    text = re.sub(r"^```(?:markdown)?\s*\n?", "", text.strip())
    text = re.sub(r"\n?```$", "", text.strip())
    return text.strip()


def process():
    global _processing
    with _lock:
        if _processing:
            return
        _processing = True
    try:
        notify(APP_NAME, "正在识别中...")
        image_bytes = get_image_from_clipboard()
        raw = call_qwen(image_bytes)
        pyperclip.copy(clean(raw))
        notify(APP_NAME, "转换成功，已复制到剪贴板")
    except ValueError as e:
        notify(f"{APP_NAME} 错误", str(e))
    except Exception as e:
        notify(f"{APP_NAME} 错误", "发生错误，请检查网络或 API Key")
        print(f"错误详情：{e}")
    finally:
        with _lock:
            _processing = False


def on_hotkey():
    threading.Thread(target=process, daemon=True).start()


# ── 托盘菜单 ───────────────────────────────────────────────
def build_menu(icon: pystray.Icon):
    def toggle_autostart(_item):
        import sys
        exe = sys.executable if not getattr(sys, "frozen", False) else sys.executable
        set_autostart(not is_autostart(), exe)
        icon.menu = build_menu(icon)

    def quit_app(_item):
        icon.stop()

    return pystray.Menu(
        pystray.MenuItem("img2md  |  Ctrl+Alt+X", None, enabled=False),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem(
            "开机自启",
            toggle_autostart,
            checked=lambda _item: is_autostart(),
        ),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("退出", quit_app),
    )


def main():
    # 在后台线程启动快捷键监听
    hotkey_listener = keyboard.GlobalHotKeys({HOTKEY: on_hotkey})
    hotkey_listener.start()

    # 主线程运行托盘图标（阻塞直到退出）
    icon = pystray.Icon(APP_NAME, make_icon(), APP_NAME)
    icon.menu = build_menu(icon)
    icon.run()

    # 托盘退出后停止快捷键监听
    hotkey_listener.stop()


if __name__ == "__main__":
    main()
