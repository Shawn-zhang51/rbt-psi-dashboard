#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RBT Excel数据转换工具 v1.0
将RBT原始Excel报告转换为Dashboard标准格式并更新数据

使用方法：
1. 将RBT Excel文件放到同一目录
2. 运行：python rbt_data_converter.py [Excel文件名]
3. 自动更新rbt_psi_dashboard.html中的SAMPLE_DATA
"""

import sys
import os
import json
import re
from pathlib import Path

try:
    import openpyxl
except ImportError:
    print("错误：需要安装openpyxl库")
    print("请运行：pip install openpyxl")
    sys.exit(1)


def find_header_row(ws, max_rows=20):
    """智能查找表头行"""
    for row_idx in range(1, min(max_rows + 1, ws.max_row + 1)):
        row_values = []
        for col_idx in range(1, min(25, ws.max_column + 1)):
            cell = ws.cell(row=row_idx, column=col_idx)
            if cell.value and isinstance(cell.value, str):
                value = cell.value.upper()
                if any(keyword in value for keyword in ['SELL-OUT', 'STOCK', 'WOI', 'WEEK', 'PCS']):
                    row_values.append(cell.value)
        
        # 如果一行中有多个关键词，很可能是表头
        if len(row_values) >= 3:
            return row_idx
    
    return None


def extract_week_from_header(ws, header_row):
    """从表头区域提取周次信息"""
    for row_idx in range(max(1, header_row - 3), header_row + 1):
        for col_idx in range(1, min(10, ws.max_column + 1)):
            cell = ws.cell(row=row_idx, column=col_idx)
            if cell.value and isinstance(cell.value, str):
                match = re.search(r'W(\d+)', cell.value)
                if match:
                    return f"W{match.group(1)}"
    return "W50"  # 默认值


def map_column_names(ws, header_row):
    """映射Excel列名到标准格式"""
    column_map = {}
    
    for col_idx in range(1, ws.max_column + 1):
        cell = ws.cell(row=header_row, column=col_idx)
        if cell.value and isinstance(cell.value, str):
            value = cell.value.upper()
            
            # 检查子表头（下一行）
            sub_cell = ws.cell(row=header_row + 1, column=col_idx)
            sub_value = sub_cell.value.upper() if sub_cell.value else ""
            
            if 'CATEGORY' in value or 'PRODUCT' in value:
                column_map['Category'] = col_idx
            elif 'SELL-OUT' in value and 'PCS' in sub_value:
                column_map['Sell-out PCS'] = col_idx
            elif 'STOCK' in value and 'PCS' in sub_value:
                column_map['Stock PCS'] = col_idx
            elif 'WOI' in value:
                column_map['WOI'] = col_idx
            elif 'IHS' in value and 'PCS' in sub_value:
                column_map['IHS PCS'] = col_idx
            elif 'IHS' in value and 'AMT' in sub_value:
                column_map['IHS AMT'] = col_idx
            elif 'API' in value:
                column_map['API'] = col_idx
    
    return column_map


def convert_excel_to_dashboard_format(excel_file):
    """将Excel转换为Dashboard标准格式"""
    print(f"正在读取文件：{excel_file}")
    
    wb = openpyxl.load_workbook(excel_file, data_only=True)
    ws = wb.active
    
    # 查找表头
    header_row = find_header_row(ws)
    if not header_row:
        print("错误：无法找到表头行")
        return None
    
    print(f"找到表头行：第{header_row}行")
    
    # 提取周次
    week = extract_week_from_header(ws, header_row)
    print(f"数据周次：{week}")
    
    # 映射列
    column_map = map_column_names(ws, header_row)
    print(f"列映射：{column_map}")
    
    # 读取数据
    data = []
    data_start_row = header_row + 2  # 数据从表头下两行开始
    
    for row_idx in range(data_start_row, ws.max_row + 1):
        category_cell = ws.cell(row=row_idx, column=column_map.get('Category', 3))
        category = category_cell.value
        
        if not category or not isinstance(category, str):
            continue
        
        # 跳过汇总行和无效行
        if category.lower() in ['total mda', 'total sda', 'mda', 'sda', 'w50']:
            continue
        
        # 提取数据
        sellout = ws.cell(row=row_idx, column=column_map.get('Sell-out PCS', 4)).value
        stock = ws.cell(row=row_idx, column=column_map.get('Stock PCS', 7)).value
        
        # 确保是数字
        if not isinstance(sellout, (int, float)):
            continue
        if not isinstance(stock, (int, float)):
            stock = 0
        
        # 转换为Dashboard标准格式
        dashboard_row = {
            'Year': 2026,
            'Month': 12,  # W50是12月
            'Week': week,
            'BU Category': 'MDA',
            'Brand': 'MIDEA',
            'Model': category,
            'Sell-out Fact Qty': int(sellout),
            'Sell-out Amount (RUB)': 0,  # Excel中没有金额
            'Sell-out Plan Qty': 0,  # Excel中没有计划
            'Closing Stock Qty': int(stock)
        }
        
        data.append(dashboard_row)
    
    print(f"\n成功转换 {len(data)} 条数据")
    
    # 统计
    total_sellout = sum(row['Sell-out Fact Qty'] for row in data)
    total_stock = sum(row['Closing Stock Qty'] for row in data)
    print(f"总销售量：{total_sellout:,} 台")
    print(f"总库存量：{total_stock:,} 台")
    
    return data


def update_dashboard_html(data, html_file):
    """更新Dashboard HTML文件中的数据"""
    print(f"\n正在更新Dashboard：{html_file}")
    
    # 读取HTML文件
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # 转换为JavaScript数组
    js_data = json.dumps(data, ensure_ascii=False)
    
    # 替换SAMPLE_DATA
    pattern = r'const SAMPLE_DATA = \[.*?\];'
    replacement = f'const SAMPLE_DATA = {js_data};'
    new_html = re.sub(pattern, replacement, html_content, flags=re.DOTALL)
    
    # 更新版本号
    version_match = re.search(r'<span class="ver-badge">v(\d+\.\d+)</span>', new_html)
    if version_match:
        current_version = version_match.group(1)
        major, minor = map(int, current_version.split('.'))
        new_version = f"v{major}.{minor + 1}"
        
        new_html = new_html.replace(f'<title>RBT PSI Analysis Dashboard {current_version}</title>',
                                     f'<title>RBT PSI Analysis Dashboard {new_version}</title>')
        new_html = new_html.replace(f'<span class="ver-badge">{current_version}</span>',
                                     f'<span class="ver-badge">{new_version}</span>')
        
        print(f"版本号更新：{current_version} → {new_version}")
    
    # 写入文件
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(new_html)
    
    print("✓ Dashboard更新完成")


def main():
    """主函数"""
    print("=" * 60)
    print("RBT Excel数据转换工具 v1.0")
    print("=" * 60)
    
    # 检查参数
    if len(sys.argv) < 2:
        # 查找当前目录的Excel文件
        excel_files = list(Path('.').glob('*.xlsx')) + list(Path('.').glob('*.xls'))
        if not excel_files:
            print("使用方法：python rbt_data_converter.py <Excel文件名>")
            print("或将Excel文件放到当前目录")
            sys.exit(1)
        
        excel_file = str(excel_files[0])
        print(f"自动检测到Excel文件：{excel_file}")
    else:
        excel_file = sys.argv[1]
    
    # 检查文件是否存在
    if not os.path.exists(excel_file):
        print(f"错误：文件不存在 - {excel_file}")
        sys.exit(1)
    
    # 查找Dashboard文件
    dashboard_file = 'rbt_psi_dashboard.html'
    if not os.path.exists(dashboard_file):
        print(f"错误：找不到Dashboard文件 - {dashboard_file}")
        sys.exit(1)
    
    # 转换数据
    data = convert_excel_to_dashboard_format(excel_file)
    if not data:
        print("错误：数据转换失败")
        sys.exit(1)
    
    # 更新Dashboard
    update_dashboard_html(data, dashboard_file)
    
    print("\n" + "=" * 60)
    print("✓ 转换完成！")
    print("=" * 60)
    print(f"\n下一步：")
    print(f"1. 打开浏览器访问 {dashboard_file}")
    print(f"2. 按 Ctrl+F5 强制刷新（清除缓存）")
    print(f"3. 查看更新后的数据")


if __name__ == '__main__':
    main()
