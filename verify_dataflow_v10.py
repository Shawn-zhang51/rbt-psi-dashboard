#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整数据流验证脚本
模拟Dashboard的完整数据处理流程
"""

import json
import re
from collections import defaultdict

# 读取Dashboard的SAMPLE_DATA
print('=== 读取Dashboard数据 ===\n')
with open('rbt_psi_dashboard_v10.0.html', 'r', encoding='utf-8') as f:
    html = f.read()

match = re.search(r'const SAMPLE_DATA = (\[.*?\]);', html, re.DOTALL)
if not match:
    print('❌ 无法找到SAMPLE_DATA')
    exit(1)

raw_data = json.loads(match.group(1))
print(f'原始数据行数: {len(raw_data)}')
print(f'数据格式: 长格式(Indicator/Value)')
print(f'示例数据: {raw_data[0]}\n')

# 模拟normalizeData函数
def normalize_data(raw_data):
    """将长格式转换为宽格式"""
    if not raw_data:
        return []
    
    first_row = raw_data[0]
    is_new_format = 'Indicator' in first_row and 'Value' in first_row
    
    if not is_new_format:
        return raw_data
    
    # 按Year/Month/Week/BU/Brand/Model分组
    grouped = {}
    
    for row in raw_data:
        key = f"{row['Year']}-{row['Month']}-{row['Week']}-{row['BU Category']}-{row['Brand']}-{row['Model']}"
        
        if key not in grouped:
            grouped[key] = {
                'Year': row['Year'],
                'Month': row['Month'],
                'Week': row['Week'],
                'BU Category': row['BU Category'],
                'Brand': row['Brand'],
                'Model': row['Model'],
                'Sell-out Fact Qty': 0,
                'Sell-out Amount (RUB)': 0,
                'Sell-out Plan Qty': 0,
                'Closing Stock Qty': 0,
                'RBT_Total_Qty': 0,
                'RBT_Total_Amount': 0,
                'IHS_Market_Qty': 0,
                'IHS_Market_Amount': 0,
                'Display': 0,
                'WOI': 0,
                'API': 0
            }
        
        indicator = row['Indicator']
        value = float(row['Value']) if row['Value'] else 0
        
        if indicator == 'Midea_Sellout_Qty':
            grouped[key]['Sell-out Fact Qty'] = value
        elif indicator == 'Midea_Sellout_Amount':
            grouped[key]['Sell-out Amount (RUB)'] = value
        elif indicator == 'Midea_Stock':
            grouped[key]['Closing Stock Qty'] = value
        elif indicator == 'RBT_Total_Qty':
            grouped[key]['RBT_Total_Qty'] = value
        elif indicator == 'RBT_Total_Amount':
            grouped[key]['RBT_Total_Amount'] = value
        elif indicator == 'IHS_Market_Qty':
            grouped[key]['IHS_Market_Qty'] = value
        elif indicator == 'IHS_Market_Amount':
            grouped[key]['IHS_Market_Amount'] = value
        elif indicator == 'Display':
            grouped[key]['Display'] = value
        elif indicator == 'WOI':
            grouped[key]['WOI'] = value
        elif indicator == 'API':
            grouped[key]['API'] = value
    
    return list(grouped.values())

# 执行normalize
normalized_data = normalize_data(raw_data)
print(f'标准化后数据行数: {len(normalized_data)}')
print(f'数据格式: 宽格式(每个指标一个字段)')
print(f'示例数据: {normalized_data[0]}\n')

# 检查标准化后的数据
api_count = sum(1 for row in normalized_data if row.get('API', 0) > 0)
ihs_qty_count = sum(1 for row in normalized_data if row.get('IHS_Market_Qty', 0) > 0)
ihs_amt_count = sum(1 for row in normalized_data if row.get('IHS_Market_Amount', 0) > 0)
woi_count = sum(1 for row in normalized_data if row.get('WOI', 0) > 0)

print(f'标准化后数据统计:')
print(f'  包含API数据的行: {api_count}')
print(f'  包含IHS_Market_Qty数据的行: {ihs_qty_count}')
print(f'  包含IHS_Market_Amount数据的行: {ihs_amt_count}')
print(f'  包含WOI数据的行: {woi_count}\n')

# 模拟aggregateByMonth函数
def aggregate_by_month(data):
    """月度聚合，使用加权平均"""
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

# 执行月度聚合
monthly_results = aggregate_by_month(normalized_data)

print('=== 月度聚合结果 ===\n')
for item in monthly_results:
    month = item['month']
    print(f'{month}月:')
    print(f'  Sell-out Fact Qty: {item["Sell-out Fact Qty"]:,.0f}')
    print(f'  Sell-out Amount: {item["Sell-out Amount (RUB)"]:,.2f} RUB')
    print(f'  API: {item["API"]:.2f}')
    print(f'  IHS_Market_Qty: {item["IHS_Market_Qty"]:,.6f}')
    print(f'  IHS_Market_Amount: {item["IHS_Market_Amount"]:,.6f}')
    print(f'  WOI: {item["WOI"]:.2f}')
    print()

# 详细检查API和IHS数据
print('=== 详细数据检查 ===\n')
for month in [8, 9, 10, 11, 12]:
    month_data = [row for row in normalized_data if row['Month'] == month]
    
    api_values = [(row['Brand'], row['Model'], row['API'], row['Sell-out Fact Qty']) 
                  for row in month_data if row.get('API', 0) > 0]
    ihs_qty_values = [(row['Brand'], row['Model'], row['IHS_Market_Qty'], row['Sell-out Fact Qty']) 
                      for row in month_data if row.get('IHS_Market_Qty', 0) > 0]
    
    print(f'{month}月详细数据:')
    print(f'  API数据 ({len(api_values)}条):')
    for brand, model, api, qty in api_values[:5]:  # 只显示前5条
        print(f'    {brand} {model}: API={api:.2f}, Qty={qty:,.0f}')
    if len(api_values) > 5:
        print(f'    ... 还有{len(api_values)-5}条')
    
    print(f'  IHS_Market_Qty数据 ({len(ihs_qty_values)}条):')
    for brand, model, ihs, qty in ihs_qty_values[:5]:  # 只显示前5条
        print(f'    {brand} {model}: IHS={ihs:.6f}, Qty={qty:,.0f}')
    if len(ihs_qty_values) > 5:
        print(f'    ... 还有{len(ihs_qty_values)-5}条')
    print()

print('=== 验证完成 ===')
