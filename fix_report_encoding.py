#!/usr/bin/env python3
"""
修复报告文件中的编码问题
将 Latin-1 误解码的 UTF-8 字符串转换回正确的 UTF-8
"""
import json
import sys
from pathlib import Path

def fix_string_encoding(text):
    """
    修复被 Latin-1 误解码的 UTF-8 字符串

    例如: "æè§£" -> "拆解"
    """
    if not text:
        return text

    try:
        # 如果字符串被错误地以 Latin-1 解码了 UTF-8 字节
        # 我们需要先编码回 Latin-1 字节，然后用 UTF-8 解码
        return text.encode('latin-1').decode('utf-8')
    except (UnicodeDecodeError, UnicodeEncodeError):
        # 如果转换失败，说明不是编码问题，返回原文本
        return text

def fix_dict_encoding(obj):
    """递归修复字典中的所有字符串编码"""
    if isinstance(obj, str):
        return fix_string_encoding(obj)
    elif isinstance(obj, dict):
        return {k: fix_dict_encoding(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [fix_dict_encoding(item) for item in obj]
    else:
        return obj

def fix_report_file(report_path: Path):
    """修复单个报告文件"""
    print(f"\n处理: {report_path.name}")

    try:
        # 读取报告文件
        with open(report_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # 修复编码
        fixed_data = fix_dict_encoding(data)

        # 创建备份
        backup_path = report_path.with_suffix('.json.bak')
        if not backup_path.exists():
            print(f"  创建备份: {backup_path.name}")
            with open(backup_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

        # 保存修复后的文件
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(fixed_data, f, indent=2, ensure_ascii=False)

        print(f"  ✅ 修复完成")
        return True

    except Exception as e:
        print(f"  ❌ 修复失败: {e}")
        return False

def main():
    """主函数"""
    reports_dir = Path("reports")

    if not reports_dir.exists():
        print(f"❌ 报告目录不存在: {reports_dir}")
        sys.exit(1)

    # 查找所有测试报告文件
    report_files = list(reports_dir.glob("test_report_*.json"))

    if not report_files:
        print("❌ 未找到测试报告文件")
        sys.exit(1)

    print(f"📁 找到 {len(report_files)} 个报告文件")
    print("="*60)

    success_count = 0
    for report_file in report_files:
        if fix_report_file(report_file):
            success_count += 1

    print("="*60)
    print(f"\n✅ 成功修复 {success_count}/{len(report_files)} 个报告文件")

    if success_count < len(report_files):
        print("⚠️  部分文件修复失败，请检查日志")
        sys.exit(1)

if __name__ == "__main__":
    main()
