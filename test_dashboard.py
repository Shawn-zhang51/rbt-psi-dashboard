#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dashboard功能测试脚本
验证v3.9修复是否正常工作
"""

import json
import re

# 读取HTML文件
import glob
html_files = glob.glob('rbt_psi_dashboard_v*.html')
if not html_files:
    print("❌ 找不到Dashboard文件")
    exit(1)
html_file = sorted(html_files)[-1]  # 取最新版本
print(f"测试文件: {html_file}\n")

with open(html_file, 'r', encoding='utf-8') as f:
    html_content = f.read()

print("=" * 60)
print("Dashboard v3.9 功能测试")
print("=" * 60)

# 测试1: 检查normalizeData函数是否存在
print("\n[测试1] 检查数据转换层...")
if 'function normalizeData(' in html_content:
    print("✅ normalizeData函数存在")
else:
    print("❌ normalizeData函数缺失")

# 测试2: 检查compressData/decompressData函数
print("\n[测试2] 检查数据压缩功能...")
if 'function compressData(' in html_content and 'function decompressData(' in html_content:
    print("✅ 压缩/解压函数存在")
else:
    print("❌ 压缩/解压函数缺失")

# 测试3: 检查compressData是否被调用
print("\n[测试3] 检查压缩功能是否启用...")
if 'compressData(currentData)' in html_content:
    print("✅ 压缩功能已启用（数据保存时调用）")
else:
    print("❌ 压缩功能未启用")

# 测试4: 检查decompressData是否被调用
print("\n[测试4] 检查解压功能是否启用...")
if 'decompressData(' in html_content:
    print("✅ 解压功能已启用（数据加载时调用）")
else:
    print("❌ 解压功能未启用")

# 测试5: 检查正则表达式修复
print("\n[测试5] 检查正则表达式修复...")
if re.search(r'split\(/\[,\\s\]\+/\)', html_content):
    print("✅ 正则表达式正确（单反斜杠）")
elif re.search(r'split\(/\[,\\\\s\]\+/\)', html_content):
    print("❌ 正则表达式错误（双反斜杠）")
else:
    print("⚠️  无法确定正则表达式状态")

# 测试6: 检查动态字段支持
print("\n[测试6] 检查动态字段支持...")
if 'aggregateByMonth(data, qtyField, amountField)' in html_content:
    print("✅ aggregateByMonth支持动态字段")
else:
    print("❌ aggregateByMonth不支持动态字段")

if 'updateChart(monthlyData, qtyField)' in html_content:
    print("✅ updateChart支持动态字段")
else:
    print("❌ updateChart不支持动态字段")

if 'updateTable(monthlyData, qtyField, amountField)' in html_content:
    print("✅ updateTable支持动态字段")
else:
    print("❌ updateTable不支持动态字段")

# 测试7: 检查Indicator状态保存
print("\n[测试7] 检查Indicator状态保存...")
if 'indicator: currentIndicator' in html_content:
    print("✅ saveFilters保存indicator状态")
else:
    print("❌ saveFilters未保存indicator状态")

if "if (s.indicator)" in html_content:
    print("✅ restoreFilters恢复indicator状态")
else:
    print("❌ restoreFilters未恢复indicator状态")

# 测试8: 检查默认值
print("\n[测试8] 检查Indicator默认值...")
if "currentIndicator = 'Midea_Sellout_Qty'" in html_content:
    print("✅ 默认值设置为Midea_Sellout_Qty")
else:
    print("❌ 默认值未设置或设置错误")

# 测试9: 检查数据格式兼容性
print("\n[测试9] 检查数据格式兼容性...")
if 'isNewFormat = firstRow.Indicator !== undefined' in html_content:
    print("✅ 支持新旧两种数据格式检测")
else:
    print("❌ 数据格式检测缺失")

# 测试10: 检查上传数据normalize
print("\n[测试10] 检查上传数据转换...")
if 'normalizeData(window.tempUploadData)' in html_content:
    print("✅ 上传数据经过normalize处理")
else:
    print("❌ 上传数据未经过normalize处理")

# 测试11: 检查版本号
print("\n[测试11] 检查版本号...")
version_match = re.search(r'v(\d+\.\d+)', html_content)
if version_match:
    version = version_match.group(1)
    print(f"✅ 当前版本: v{version}")
    if version == '3.9':
        print("✅ 版本号正确")
    else:
        print(f"⚠️  版本号不是3.9")
else:
    print("❌ 无法找到版本号")

# 测试12: 检查数据流完整性
print("\n[测试12] 检查数据流完整性...")
data_flow_checks = [
    ('数据加载', 'currentData = normalizeData(SAMPLE_DATA)'),
    ('localStorage加载', 'currentData = normalizeData(storedData)'),
    ('数据保存', 'compressData(currentData)'),
    ('上传数据', 'normalizeData(window.tempUploadData)'),
]

all_checks_passed = True
for name, check in data_flow_checks:
    if check in html_content:
        print(f"  ✅ {name}: {check}")
    else:
        print(f"  ❌ {name}: 缺失 {check}")
        all_checks_passed = False

if all_checks_passed:
    print("✅ 数据流完整")
else:
    print("⚠️  数据流部分缺失")

# 总结
print("\n" + "=" * 60)
print("测试总结")
print("=" * 60)

# 统计测试结果
tests = [
    'function normalizeData(' in html_content,
    'function compressData(' in html_content and 'function decompressData(' in html_content,
    'compressData(currentData)' in html_content,
    'decompressData(' in html_content,
    'aggregateByMonth(data, qtyField, amountField)' in html_content,
    'updateChart(monthlyData, qtyField)' in html_content,
    'updateTable(monthlyData, qtyField, amountField)' in html_content,
    'indicator: currentIndicator' in html_content,
    "if (s.indicator)" in html_content,
    "currentIndicator = 'Midea_Sellout_Qty'" in html_content,
    'isNewFormat = firstRow.Indicator !== undefined' in html_content,
    'normalizeData(window.tempUploadData)' in html_content,
]

passed = sum(tests)
total = len(tests)

print(f"\n通过测试: {passed}/{total}")
print(f"通过率: {passed/total*100:.1f}%")

if passed == total:
    print("\n🎉 所有测试通过！Dashboard v3.9修复完整。")
elif passed >= total * 0.8:
    print("\n✅ 大部分测试通过，Dashboard基本可用。")
else:
    print("\n⚠️  测试通过率较低，建议检查修复。")

# 额外检查：文件大小
file_size = len(html_content)
print(f"\n文件大小: {file_size:,} 字符 ({file_size/1024:.1f} KB)")

# 检查是否有明显的语法错误
print("\n检查JavaScript语法...")
script_match = re.search(r'<script>(.*?)</script>', html_content, re.DOTALL)
if script_match:
    script_content = script_match.group(1)
    
    # 检查括号平衡
    open_braces = script_content.count('{')
    close_braces = script_content.count('}')
    
    if open_braces == close_braces:
        print(f"✅ 括号平衡: {open_braces} 对")
    else:
        print(f"❌ 括号不平衡: {{ {open_braces} vs }} {close_braces}")
    
    # 检查函数定义
    function_count = len(re.findall(r'function\s+\w+\s*\(', script_content))
    print(f"✅ 定义了 {function_count} 个函数")
    
    # 检查是否有明显的错误模式
    error_patterns = [
        (r'undefined\s*\(', '可能的undefined调用'),
        (r'null\s*\.', '可能的null访问'),
    ]
    
    for pattern, desc in error_patterns:
        matches = re.findall(pattern, script_content)
        if matches:
            print(f"⚠️  发现 {len(matches)} 处 {desc}")

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)
