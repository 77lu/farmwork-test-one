import sys
import os
import time
import subprocess
import pytest
from datetime import datetime

from _ctypes import COMError
from pytest_html import extras
import base64
import uiautomation as auto

from page_objects.top_toolbar import TopToolbarWindow

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.settings import Config
from utils.screenshot import take_screenshot

# 功能：强制杀死进程
def kill_revo():
    subprocess.call(
        ["taskkill", "/F", "/IM", Config.PROCESS_NAME],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    time.sleep(2)

# 功能：轮询方式等待窗口拉起
# def wait_for_window(class_name: str, timeout: int = 20):
#     print(f">>> 轮询等待: ClassName='{class_name}', timeout={timeout}s")
#     deadline = time.time() + timeout
#     while time.time() < deadline:
#         desktop = auto.GetRootControl()
#         for child in desktop.GetChildren():
#             if child.ClassName == class_name:
#                 print(f">>> ✅ 找到窗口: Name='{child.Name}' "
#                       f"ClassName='{child.ClassName}'")
#                 return child
#         time.sleep(0.5)
#
#     raise TimeoutError(
#         f"窗口 ClassName='{class_name}' 未在 {timeout}s 内出现"
#     )
def wait_for_window(class_name: str, timeout: int = 20):
    print(f">>> 轮询等待: ClassName='{class_name}', timeout={timeout}s")
    deadline = time.monotonic() + timeout
    last_error = None
    while time.monotonic() < deadline:
        try:
            desktop = auto.GetRootControl()
            children = desktop.GetChildren()
        except COMError as e:
            # 获取桌面根节点或子窗口列表失败，等待重试
            last_error = e
            time.sleep(0.5)
            continue
        for child in children:
            try:
                child_class = child.ClassName
            except COMError as e:
                # 该窗口 UIA Provider 异常（如窗口刚销毁），跳过
                last_error = e
                continue
            except Exception as e:
                last_error = e
                continue
            if child_class == class_name:
                try:
                    child_name = child.Name
                except COMError:
                    child_name = "<无法获取>"
                print(f">>> ✅ 找到窗口: Name='{child_name}' "
                      f"ClassName='{child_class}'")
                return child
        time.sleep(0.5)
    raise TimeoutError(
        f"窗口 ClassName='{class_name}' 未在 {timeout}s 内出现"
        + (f"，最后一次异常: {last_error!r}" if last_error else "")
    )

# 功能：每个用例前启动软件，结束后杀死软件
@pytest.fixture(scope="function", autouse=True)
def setup_teardown():
    kill_revo()

    proc = subprocess.Popen(Config.APP_PATH)
    print(f"\n>>> 软件已启动，PID: {proc.pid}")

    yield proc

    kill_revo()

# return：返回开始页窗口控件
@pytest.fixture(scope="function")
def start_page_top(setup_teardown):
    win = wait_for_window("ViewerWindow", Config.LAUNCH_TIMEOUT)
    return TopToolbarWindow(win)

# 返回切换语言页窗口控件
class LanguagePopupManager:
    def __init__(self, search_name: str = "QMenu", timeout: int = None):
        self.name = search_name
        self.timeout = timeout or Config.LAUNCH_TIMEOUT

    def get_window(self) -> TopToolbarWindow:
        # 仅在调用时才进入轮询等待阶段
        win = wait_for_window(self.name, self.timeout)
        return TopToolbarWindow(win)

# return：返回测量页窗口控件
# @pytest.fixture(scope="function")
# def measure_window(setup_teardown):
#     start_win = wait_for_window("ViewerWindow", Config.LAUNCH_TIMEOUT)
#     start = StartPage(start_win)
#     start.click_new_measurement()
#     measure_win = wait_for_window("MainWindow", Config.LAUNCH_TIMEOUT)
#     return ManualMeasureWindow(measure_win)

# 功能：自动截图
@pytest.fixture(scope="function", autouse=True)
def auto_screenshot(request):
    if not hasattr(request.node, '_screenshots'):
        request.node._screenshots = []

    def add_screenshot(screenshot_path, description=""):
        if os.path.exists(screenshot_path):
            request.node._screenshots.append({
                'path': screenshot_path,
                'description': description,
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })

    request.node.add_screenshot = add_screenshot
    yield

# 功能：截图添加至报告
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when == 'call':
        extra = getattr(report, 'extras', [])
        screenshots = getattr(item, '_screenshots', [])

        if screenshots and not getattr(item, '_screenshots_processed', False):
            extra.append(extras.html('<h3>测试截图</h3>'))
            for idx, screenshot_info in enumerate(screenshots, 1):
                try:
                    screenshot_path = screenshot_info['path']
                    with open(screenshot_path, 'rb') as f:
                        screenshot_data = f.read()
                    screenshot_base64 = base64.b64encode(screenshot_data).decode('utf-8')
                    if screenshot_info['description']:
                        desc = f"<p><strong>截图 {idx}: {screenshot_info['description']}</strong></p>"
                        extra.append(extras.html(desc))
                    extra.append(extras.png(screenshot_base64))
                    extra.append(extras.text(f"时间: {screenshot_info['timestamp']}"))

                except Exception as e:
                    print(f">>> ❌ 添加截图失败: {e}")
                    extra.append(extras.text(f"添加截图失败: {e}"))

            item._screenshots_processed = True

        elif getattr(item, '_screenshots_processed', False):
            print(">>> ⚠️ 截图已处理过，跳过重复添加")

        if report.failed:
            print(f">>> 🔴 测试失败，正在截取失败瞬间截图...")

            # 生成失败截图名称
            test_name = item.nodeid.replace("::", "_").replace("/", "_")
            failure_screenshot_name = f"FAILURE_{test_name}"

            # 调用截图方法
            failure_screenshot_path = take_screenshot(failure_screenshot_name)

            # 读取并编码截图
            with open(failure_screenshot_path, 'rb') as f:
                screenshot_data = f.read()
            screenshot_base64 = base64.b64encode(screenshot_data).decode('utf-8')

            # 添加到报告
            extra.append(extras.html('<h3 style="color:red;">❌ 失败瞬间截图</h3>'))
            extra.append(extras.png(screenshot_base64))
            extra.append(extras.text(f"⏰ 截图时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"))
            extra.append(extras.text(f"📁 截图路径: {failure_screenshot_path}"))

            print(f">>> ✅ 失败截图已保存并添加到报告: {failure_screenshot_path}")
        report.extras = extra

# 功能：设置报告标题
@pytest.hookimpl(optionalhook=True)
def pytest_html_report_title(report):
    report.title = "自动化测试报告"

# 功能：设置报告摘要
@pytest.hookimpl(optionalhook=True)
def pytest_html_results_summary(prefix, summary, postfix):
    prefix.extend([
        '<p>项目: Revo Measure 自动化测试</p>',
        f'<p>测试时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>'
    ])
