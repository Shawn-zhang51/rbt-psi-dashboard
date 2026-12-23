#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
v10.0数据核实脚本
对比Excel真实数据与Dashboard处理结果
"""

import openpyxl
import json
import re
from collections import defaultdict

# 读取Excel数据
print('=== 读取Excel数据 ===\n')
wb = openpyxl.load_workbook('rbt_data_w31.xlsx')
ws = wb.active

# 解析Excel数据
excel_data = []
headers = None
for row_idx, row in enumerate(ws.iter_rows(values_only=True), 1):
    if row_idx == 1:
        headers = list(row)
        continue
    
    row_dict = {}
    for col_idx, value in enumerate(row):
        if col_idx < len(headers):
            row_dict[headers[col_idx]] = value
    excel_data.append(row_dict)

print(f'Excel数据行数: {len(excel_data)}')

# 按月份分组统计
monthly_stats = defaultdict(lambda: {
    'api_values': [],
    'ihs_qty_values': [],
    'ihs_amt_values': [],
    'sellout_qty_values': [],
    'sellout_amt_values': [],
    'woi_values': []
})

for row in excel_data:
    # 提取月份 (从Week字段)
    week = str(row.get('Week', ''))
    if not week:
        continue
    
    # 提取月份数字
    month_match = re.search(r'W(\d+)', week)
    if not month_match:
        continue
    
    week_num = int(month_match.group(1))
    # 根据周数推断月份 (简化逻辑)
    if week_num <= 4:
        month = 1
    elif week_num <= 8:
        month = 2
    elif week_num <= 13:
        month = 3
    elif week_num <= 17:
        month = 4
    elif week_num <= 22:
        month = 5
    elif week_num <= 26:
        month = 6
    elif week_num <= 30:
        month = 7
    elif week_num <= 35:
        month = 8
    elif week_num <= 39:
        month = 9
    elif week_num <= 43:
        month = 10
    elif week_num <= 48:
        month = 11
    else:
        month = 12
    
    # 收集各指标数据
    api = row.get('API')
    ihs_qty = row.get('IHS_Market_Qty')
    ihs_amt = row.get('IHS_Market_Amount')
    sellout_qty = row.get('Sell-out Fact Qty')
    sellout_amt = row.get('Sell-out Amount (RUB)')
    woi = row.get('WOI')
    
    if api and api > 0:
        monthly_stats[month]['api_values'].append({
            'value': api,
            'weight': sellout_qty if sellout_qty else 0
        })
    
    if ihs_qty and ihs_qty > 0:
        monthly_stats[month]['ihs_qty_values'].append({
            'value': ihs_qty,
            'weight': sellout_qty if sellout_qty else 0
        })
    
    if ihs_amt and ihs_amt > 0:
        monthly_stats[month]['ihs_amt_values'].append({
            'value': ihs_amt,
            'weight': sellout_amt if sellout_amt else 0
        })
    
    if woi and woi > 0:
        monthly_stats[month]['woi_values'].append(woi)

# 计算Excel中的加权平均值
print('\n=== Excel数据计算结果 ===\n')
excel_results = {}
for month in sorted(monthly_stats.keys()):
    stats = monthly_stats[month]
    
    # API加权平均
    api_weighted_sum = sum(item['value'] * item['weight'] for item in stats['api_values'])
    api_weight = sum(item['weight'] for item in stats['api_values'])
    api_avg = api_weighted_sum / api_weight if api_weight > 0 else 0
    
    # IHS_Qty加权平均
    ihs_qty_weighted_sum = sum(item['value'] * item['weight'] for item in stats['ihs_qty_values'])
    ihs_qty_weight = sum(item['weight'] for item in stats['ihs_qty_values'])
    ihs_qty_avg = ihs_qty_weighted_sum / ihs_qty_weight if ihs_qty_weight > 0 else 0
    
    # IHS_Amt加权平均
    ihs_amt_weighted_sum = sum(item['value'] * item['weight'] for item in stats['ihs_amt_values'])
    ihs_amt_weight = sum(item['weight'] for item in stats['ihs_amt_values'])
    ihs_amt_avg = ihs_amt_weighted_sum / ihs_amt_weight if ihs_amt_weight > 0 else 0
    
    # WOI简单平均
    woi_avg = sum(stats['woi_values']) / len(stats['woi_values']) if stats['woi_values'] else 0
    
    excel_results[month] = {
        'API': api_avg,
        'IHS_Market_Qty': ihs_qty_avg,
        'IHS_Market_Amount': ihs_amt_avg,
        'WOI': woi_avg,
        'api_samples': len(stats['api_values']),
        'ihs_qty_samples': len(stats['ihs_qty_values']),
        'ihs_amt_samples': len(stats['ihs_amt_values']),
        'woi_samples': len(stats['woi_values'])
    }
    
    print(f'{month}月:')
    print(f'  API: {api_avg:.2f} (样本数: {len(stats["api_values"])})')
    print(f'  IHS_Market_Qty: {ihs_qty_avg:.6f} (样本数: {len(stats["ihs_qty_values"])})')
    print(f'  IHS_Market_Amount: {ihs_amt_avg:.6f} (样本数: {len(stats["ihs_amt_values"])})')
    print(f'  WOI: {woi_avg:.2f} (样本数: {len(stats["woi_values"])})')
    print()

# 读取v10.0 HTML文件
print('=== 读取Dashboard v10.0 ===\n')
with open('rbt_psi_dashboard_v10.0.html', 'r', encoding='utf-8') as f:
    html_content = f.read()

# 提取SAMPLE_DATA
sample_data_match = re.search(r'const SAMPLE_DATA = (\[.*?\]);', html_content, re.DOTALL)
if not sample_data_match:
    print('❌ 无法找到SAMPLE_DATA')
    exit(1)

sample_data_json = sample_data_match.group(1)
sample_data = json.loads(sample_data_json)

print(f'SAMPLE_DATA行数: {len(sample_data)}')

# 模拟Dashboard的aggregateByMonth逻辑
print('\n=== 模拟Dashboard数据处理 ===\n')

def aggregate_by_month(data):
    """模拟v10.0的aggregateByMonth函数"""
    monthly_map = {}
    
    for item in data:
        year = item.get('Year')
        month = item.get('Month')
        if not year or not month:
            continue
        
        key = f'{year}-{str(month).zfill(2)}'
        
        if key not in monthly_map:
            monthly_map[key] = {
                'year': year,
                'month': month,
                'sellout': 0,
                'amount': 0,
                'Sell-out Fact Qty': 0,
                'Sell-out Amount (RUB)': 0,
                'RBT_Total_Qty': 0,
                'RBT_Total_Amount': 0,
                'IHS_Market_Qty': 0,
                'IHS_Market_Amount': 0,
                'Closing Stock Qty': 0,
                'Display': 0,
                'WOI': 0,
                'API': 0,
                '_WOI_count': 0,
                '_API_weighted_sum': 0,
                '_API_weight': 0,
                '_IHS_Qty_weighted_sum': 0,
                '_IHS_Qty_weight': 0,
                '_IHS_Amt_weighted_sum': 0,
                '_IHS_Amt_weight': 0
            }
        
        m = monthly_map[key]
        sellout_qty = item.get('Sell-out Fact Qty', 0) or 0
        sellout_amt = item.get('Sell-out Amount (RUB)', 0) or 0
        
        m['sellout'] += sellout_qty
        m['amount'] += sellout_amt
        m['Sell-out Fact Qty'] += sellout_qty
        m['Sell-out Amount (RUB)'] += sellout_amt
        m['RBT_Total_Qty'] += item.get('RBT_Total_Qty', 0) or 0
        m['RBT_Total_Amount'] += item.get('RBT_Total_Amount', 0) or 0
        m['Closing Stock Qty'] += item.get('Closing Stock Qty', 0) or 0
        m['Display'] += item.get('Display', 0) or 0
        
        # WOI简单平均
        woi = item.get('WOI', 0)
        if woi and woi > 0:
            m['WOI'] += woi
            m['_WOI_count'] += 1
        
        # API加权平均
        api = item.get('API', 0)
        if api and api > 0 and sellout_qty > 0:
            m['_API_weighted_sum'] += api * sellout_qty
            m['_API_weight'] += sellout_qty
        
        # IHS_Market_Qty加权平均
        ihs_qty = item.get('IHS_Market_Qty', 0)
        if ihs_qty and ihs_qty > 0 and sellout_qty > 0:
            m['_IHS_Qty_weighted_sum'] += ihs_qty * sellout_qty
            m['_IHS_Qty_weight'] += sellout_qty
        
        # IHS_Market_Amount加权平均
        ihs_amt = item.get('IHS_Market_Amount', 0)
        if ihs_amt and ihs_amt > 0 and sellout_amt > 0:
            m['_IHS_Amt_weighted_sum'] += ihs_amt * sellout_amt
            m['_IHS_Amt_weight'] += sellout_amt
    
    # 计算加权平均值
    result = []
    for key, m in monthly_map.items():
        if m['_WOI_count'] > 0:
            m['WOI'] = m['WOI'] / m['_WOI_count']
        if m['_API_weight'] > 0:
            m['API'] = m['_API_weighted_sum'] / m['_API_weight']
        if m['_IHS_Qty_weight'] > 0:
            m['IHS_Market_Qty'] = m['_IHS_Qty_weighted_sum'] / m['_IHS_Qty_weight']
        if m['_IHS_Amt_weight'] > 0:
            m['IHS_Market_Amount'] = m['_IHS_Amt_weighted_sum'] / m['_IHS_Amt_weight']
        
        # 删除临时字段
        for temp_key in ['_WOI_count', '_API_weighted_sum', '_API_weight', 
                         '_IHS_Qty_weighted_sum', '_IHS_Qty_weight',
                         '_IHS_Amt_weighted_sum', '_IHS_Amt_weight']:
            del m[temp_key]
        
        result.append(m)
    
    result.sort(key=lambda x: (x['year'], x['month']))
    return result

dashboard_results = aggregate_by_month(sample_data)

print('Dashboard处理结果:\n')
for item in dashboard_results:
    month = item['month']
    print(f'{month}月:')
    print(f'  API: {item["API"]:.2f}')
    print(f'  IHS_Market_Qty: {item["IHS_Market_Qty"]:.6f}')
    print(f'  IHS_Market_Amount: {item["IHS_Market_Amount"]:.6f}')
    print(f'  WOI: {item["WOI"]:.2f}')
    print()

# 对比结果
print('=== 数据对比 ===\n')
print(f'{"月份":<6} {"指标":<20} {"Excel":<15} {"Dashboard":<15} {"差异":<10} {"状态"}')
print('-' * 80)

all_match = True
for month in sorted(excel_results.keys()):
    if month not in [item['month'] for item in dashboard_results]:
        continue
    
    dashboard_item = next(item for item in dashboard_results if item['month'] == month)
    excel_item = excel_results[month]
    
    # 对比API
    api_diff = abs(excel_item['API'] - dashboard_item['API'])
    api_match = api_diff < 0.01
    if not api_match:
        all_match = False
    print(f'{month}月   {"API":<20} {excel_item["API"]:<15.2f} {dashboard_item["API"]:<15.2f} {api_diff:<10.2f} {"✅" if api_match else "❌"}')
    
    # 对比IHS_Market_Qty
    ihs_qty_diff = abs(excel_item['IHS_Market_Qty'] - dashboard_item['IHS_Market_Qty'])
    ihs_qty_match = ihs_qty_diff < 0.000001
    if not ihs_qty_match:
        all_match = False
    print(f'{"":<6} {"IHS_Market_Qty":<20} {excel_item["IHS_Market_Qty"]:<15.6f} {dashboard_item["IHS_Market_Qty"]:<15.6f} {ihs_qty_diff:<10.6f} {"✅" if ihs_qty_match else "❌"}')
    
    # 对比IHS_Market_Amount
    ihs_amt_diff = abs(excel_item['IHS_Market_Amount'] - dashboard_item['IHS_Market_Amount'])
    ihs_amt_match = ihs_amt_diff < 0.000001
    if not ihs_amt_match:
        all_match = False
    print(f'{"":<6} {"IHS_Market_Amount":<20} {excel_item["IHS_Market_Amount"]:<15.6f} {dashboard_item["IHS_Market_Amount"]:<15.6f} {ihs_amt_diff:<10.6f} {"✅" if ihs_amt_match else "❌"}')
    
    # 对比WOI
    woi_diff = abs(excel_item['WOI'] - dashboard_item['WOI'])
    woi_match = woi_diff < 0.01
    if not woi_match:
        all_match = False
    print(f'{"":<6} {"WOI":<20} {excel_item["WOI"]:<15.2f} {dashboard_item["WOI"]:<15.2f} {woi_diff:<10.2f} {"✅" if woi_match else "❌"}')
    print()

print('=' * 80)
if all_match:
    print('✅ 所有数据核实通过！v10.0数据处理逻辑正确。')
else:
    print('❌ 发现数据差异，需要进一步检查。')
print('=' * 80)

wb.close()
