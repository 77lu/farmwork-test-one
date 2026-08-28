# run.py
import pytest
import sys
import os
from datetime import datetime
import uiautomation as auto

auto.Logger.SetLogFile('')

if __name__ == "__main__":
    os.makedirs("reports", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = f"reports/report_{timestamp}.html"

    # 执行整个测试目录（默认）
    # test_target = "test_cases/"
    # 执行特定类
    # test_target = "test_cases/test_createmeasure.py::TestNewMeasurement"
    # 执行特定函数
    test_target = "test_cases/test_gdt.py::TestGDT::test_flatness"

    # 只执行名称包含 "xxx" 的测试
    keyword_filter = None
    # 只执行标记为 xxx 的测试
    # marker_filter = "critical"
    marker_filter = None

    pytest_args  = [
        test_target,
        "-v",
        "-s",
        "--tb=short",
        f"--html={report_path}",
        "--self-contained-html",
    ]

    # 添加标签过滤
    if marker_filter:
        pytest_args.extend(["-m", marker_filter])

    # 添加关键字过滤
    if keyword_filter:
        pytest_args.extend(["-k", keyword_filter])

    exit_code = pytest.main(pytest_args)

    sys.exit(exit_code)
