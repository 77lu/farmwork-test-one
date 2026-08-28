# -*- coding: utf-8 -*-
"""
通用工具函数（基于 pywinauto）
包含进程管理、窗口等待、菜单操作等
"""
import subprocess
import time
import re
from pywinauto import Application, Desktop

def kill_process(process_name: str):
    """强制结束指定进程"""
    subprocess.call(
        ["taskkill", "/F", "/IM", process_name],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    time.sleep(1)

def launch_app(exe_path: str) -> Application:
    """启动被测应用，返回 Application 对象"""
    app = Application(backend="uia").start(exe_path)
    return app

def wait_for_window(class_name: str = None, title_re: str = None, timeout: int = 20):
    """
    轮询等待窗口出现
    :param class_name: 窗口类名，如 ViewerWindow
    :param title_re:   窗口标题正则（模糊匹配）
    :param timeout:    超时秒数
    :return: WindowSpecification
    """
    deadline = time.monotonic() + timeout
    desktop = Desktop(backend="uia")
    while time.monotonic() < deadline:
        try:
            windows = desktop.windows()
            for win in windows:
                if class_name and win.class_name() == class_name:
                    return win
                if title_re and re.search(title_re, win.window_text()):
                    return win
        except Exception:
            pass
        time.sleep(0.5)
    raise TimeoutError(f"窗口未在 {timeout}s 内出现: class_name={class_name}, title_re={title_re}")

def wait_for_menu(menu_class_name: str = "QMenu", timeout: int = 5):
    """等待菜单窗口出现并返回"""
    return wait_for_window(class_name=menu_class_name, timeout=timeout)

def get_menu_item(menu_window, item_name: str):
    """在菜单窗口中查找指定名称的菜单项（MenuItem）"""
    # 优先尝试 control_type=MenuItem，若失败则尝试用 title 和 class_name 定位
    item = menu_window.child_window(title=item_name, control_type="MenuItem")
    if not item.exists():
        # 部分 Qt 菜单项可能是 Button 或 Edit，兼容处理
        item = menu_window.child_window(title=item_name, class_name="QAction")
    return item

def is_new_window_appeared(existing_windows, new_class_names, timeout=5):
    """
    检查是否出现了新窗口，并且类名符合预期（如浏览器、文件管理器）
    :param existing_windows: 操作前已存在的窗口标题集合
    :param new_class_names: 允许的窗口类名（如 Chrome_WidgetWin_1, CabinetWClass 等）
    :param timeout: 等待秒数
    :return: 找到的新窗口对象，或 None
    """
    deadline = time.monotonic() + timeout
    desktop = Desktop(backend="uia")
    while time.monotonic() < deadline:
        try:
            current_windows = desktop.windows()
            for win in current_windows:
                title = win.window_text()
                if title and title not in existing_windows and win.class_name() in new_class_names:
                    return win
        except Exception:
            pass
        time.sleep(0.5)
    return None