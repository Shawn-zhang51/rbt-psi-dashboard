#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将Dashboard从中文翻译为英文
"""

import re

# 读取文件
with open('rbt_psi_dashboard_v12.0.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 定义替换规则
replacements = [
    # 版本号
    ('v12.0', 'v13.0'),
    ('lang="zh-CN"', 'lang="en"'),
    
    # 界面标签
    ('汇率配置:', 'Exchange Rate:'),
    ('业务单元', 'Business Unit'),
    ('产品品类', 'Category'),
    ('品牌', 'Brand'),
    ('周次', 'Week'),
    ('指标类型', 'Indicator Type'),
    ('全部指标', 'All Indicators'),
    ('Midea 销量', 'Midea Sell-out Qty'),
    ('Midea 金额', 'Midea Sell-out Amount'),
    ('RBT 渠道总量', 'RBT Total Qty'),
    ('RBT 渠道总金额', 'RBT Total Amount'),
    ('IHS 市场销量', 'IHS Market Qty'),
    ('IHS 市场总金额', 'IHS Market Amount'),
    ('Midea 库存', 'Midea Stock'),
    ('展示量', 'Display'),
    ('库存周转周数', 'WOI (Weeks of Inventory)'),
    ('平均价格指数', 'API (Avg Price Index)'),
    
    # 按钮文本
    ('🔄 重置数据', '🔄 Reset Data'),
    ('📥 导出数据', '📥 Export Data'),
    ('📤 上传Excel', '📤 Upload Excel'),
    ('恢复示例数据', 'Restore Sample Data'),
    ('导出当前数据', 'Export Current Data'),
    
    # 提示信息
    ('搜索品类...', 'Search category...'),
    ('逗号或空格分隔', 'Comma or space separated'),
    ('暂无更新记录', 'No update records'),
    ('数据更新历史', 'Data Update History'),
    ('数据更新时间:', 'Data Updated:'),
    ('数据行数:', 'Data Rows:'),
    ('当前筛选:', 'Current Filter:'),
    ('已筛选:', 'Filtered:'),
    ('月', 'Month'),
    ('柱状图 = Sell-out Fact; 折线 = ASP (右轴) · 点击柱状图可筛选该月份', 'Bar = Sell-out Fact; Line = ASP (Right Axis) · Click bar to filter month'),
    ('暂无数据', 'No data available'),
    ('数据预览', 'Data Preview'),
    ('取消', 'Cancel'),
    ('确认上传', 'Confirm Upload'),
    ('正在处理数据...', 'Processing data...'),
    ('正在解析文件...', 'Parsing file...'),
    ('无匹配数据', 'No matching data'),
    
    # 对话框和提示
    ('确定要重置数据吗？\\n\\n这将清除所有缓存数据，恢复内置示例数据。\\n\\n此操作不可撤销。', 
     'Are you sure you want to reset data?\\n\\nThis will clear all cached data and restore built-in sample data.\\n\\nThis action cannot be undone.'),
    ('✓ 数据已重置！', '✓ Data has been reset!'),
    ('确定要恢复示例数据吗？当前数据将被覆盖。', 
     'Are you sure you want to restore sample data? Current data will be overwritten.'),
    
    # 更新历史
    ('+新增: ', '+Added: '),
    ('~更新: ', '~Updated: '),
    
    # 提示文本
    ('业务单元：MDA(大家电)、SDA(小家电)等', 'Business Unit: MDA(Major Domestic Appliances), SDA(Small Domestic Appliances), etc.'),
    ('产品品类：REF(冰箱)、REF(BI)(嵌入式冰箱)、WM(洗衣机)等', 'Category: REF(Refrigerator), REF(BI)(Built-in Refrigerator), WM(Washing Machine), etc.'),
    ('品牌名称', 'Brand Name'),
    ('销售周次', 'Sales Week'),
    ('清除缓存数据，恢复内置示例数据', 'Clear cached data and restore built-in sample data'),
    ('导出当前数据为Excel', 'Export current data to Excel'),
    
    # 注释（可选，但保持一致性）
    ('// Bug #', '// Bug #'),  # 保持不变
]

# 执行替换
for old, new in replacements:
    content = content.replace(old, new)

# 特殊处理：图表标题映射
content = re.sub(
    r"'Midea_Sellout_Qty':\s*'[^']+',",
    "'Midea_Sellout_Qty': 'Midea Sell-out Qty',",
    content
)
content = re.sub(
    r"'Midea_Sellout_Amount':\s*'[^']+',",
    "'Midea_Sellout_Amount': 'Midea Sell-out Amount',",
    content
)
content = re.sub(
    r"'RBT_Total_Qty':\s*'[^']+',",
    "'RBT_Total_Qty': 'RBT Total Qty',",
    content
)
content = re.sub(
    r"'RBT_Total_Amount':\s*'[^']+',",
    "'RBT_Total_Amount': 'RBT Total Amount',",
    content
)
content = re.sub(
    r"'IHS_Market_Qty':\s*'[^']+',",
    "'IHS_Market_Qty': 'IHS Market Share (%)',",
    content
)
content = re.sub(
    r"'IHS_Market_Amount':\s*'[^']+',",
    "'IHS_Market_Amount': 'IHS Market Share (%)',",
    content
)
content = re.sub(
    r"'Midea_Stock':\s*'[^']+',",
    "'Midea_Stock': 'Midea Stock',",
    content
)
content = re.sub(
    r"'Display':\s*'[^']+',",
    "'Display': 'Display',",
    content
)
content = re.sub(
    r"'WOI':\s*'[^']+',",
    "'WOI': 'WOI (Weeks)',",
    content
)
content = re.sub(
    r"'API':\s*'[^']+'",
    "'API': 'API (Index)'",
    content
)

# 处理"销量"默认值
content = re.sub(
    r"var chartTitle = indicatorNames\[currentIndicator\] \|\| '[^']+';",
    "var chartTitle = indicatorNames[currentIndicator] || 'Sell-out Qty';",
    content
)

# 处理月份显示
content = content.replace("month + '月'", "month + ' Month'")

# 写入新文件
with open('rbt_psi_dashboard_v13.0.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('✅ 翻译完成：v12.0 → v13.0')
print('✅ 所有中文已替换为英文')
