# 顶部工具栏帮助模块自动化测试

## 一、环境准备

```bash
pip install pywinauto pytest pytest-html pillow
```

如需使用截图功能，请确保已安装 `pillow`。

## 二、目录结构说明

- `test_config.json`：被测应用配置（路径、窗口标题、启动方式等）
- `page_objects/top_toolbar/page_locators.py`：帮助菜单相关控件定位字典
- `page_objects/top_toolbar/top_toolbar_help.py`：帮助菜单页面对象，封装点击帮助及菜单项的方法
- `test_cases/test_top_toolbar_help.py`：本次新增的帮助菜单测试用例
- `utils/utils.py`：通用工具函数（如等待外部窗口）
- `conftest.py`：Pytest 全局 fixtures（启动/关闭应用、截图、报告等）
- `config/settings.py`：全局配置参数（已存在）

## 三、如何运行

在项目根目录执行：

```bash
pytest test_cases/test_top_toolbar_help.py -v --html=reports/report.html
```

如需运行全部测试，去掉文件路径即可。

## 四、常见问题

1. **找不到控件**  
   检查字段清单中的 `uiName` 和 `className` 是否正确，若控件有 `automationId` 可补充到 `page_locators.py` 中。

2. **浏览器窗口断言超时**  
   首次打开浏览器可能较慢，可调整 `utils.wait_for_window_by_title_re` 的 `timeout` 参数（默认10秒）。

3. **弹窗类名不一致**  
   若 `QMessageBox` 类名不同，请在 `page_locators.py` 中修改 `ABOUT_DIALOG` 定义，并在测试中调整查询类名。

## 五、本次生成说明

- 参考了用户提供的框架代码（`base_page.py`、`top_toolbar_base.py`、`conftest.py` 等），复用了 `TopToolbarBase` 中的 `click_element`、`is_element_visible` 等方法。
- 新增了 `Top_Toolbar_Help` 页面对象，封装帮助菜单操作。
- 新增了 `utils.py` 中的 `wait_for_window_by_title_re` 函数，用于等待外部窗口（浏览器、文件管理器）。
- 全局前置/后置逻辑沿用已有 `setup_teardown` fixture（启动/关闭应用），未重复定义冲突 fixture。
- 所有用例均包含具体的断言，验证预期结果中的每个可验证点。