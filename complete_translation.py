#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Complete translation of remaining Chinese text to English
"""

import re

# Read file
with open('rbt_psi_dashboard_v13.0.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Comprehensive replacement rules
replacements = [
    # HTML option values
    ('>全部</option>', '>All</option>'),
    
    # Title attributes
    ('title="Business Unit：MDA(大家电)、SDA(小家电)等"', 'title="Business Unit: MDA(Major Appliances), SDA(Small Appliances), etc."'),
    ('title="Category：REF(冰箱)、REF(BI)(嵌入式冰箱)、WM(洗衣机)等"', 'title="Category: REF(Refrigerator), REF(BI)(Built-in Refrigerator), WM(Washing Machine), etc."'),
    ('title="Brand名称"', 'title="Brand Name"'),
    ('title="销售Week"', 'title="Sales Week"'),
    ('title="Export Current Data为Excel"', 'title="Export Current Data to Excel"'),
    
    # Chart hint
    ('柱状图 = Sell-out Fact; 折线 = ASP (右轴) · 点击柱状图可筛选该Month份', 
     'Bar Chart = Sell-out Fact; Line = ASP (Right Axis) · Click bar to filter month'),
    
    # Console messages
    ("console.log('数据加载完成:', currentData.length, '条记录');", 
     "console.log('Data loaded:', currentData.length, 'records');"),
    ("console.log('数据Week:', currentData[0] ? currentData[0].Week : '无');", 
     "console.log('Data Week:', currentData[0] ? currentData[0].Week : 'None');"),
    ("console.log('数据格式:', currentData[0] && currentData[0].Indicator ? '新格式(Indicator/Value)' : '旧格式(标准字段)');", 
     "console.log('Data format:', currentData[0] && currentData[0].Indicator ? 'New format(Indicator/Value)' : 'Old format(Standard fields)');"),
    ("console.error('localStorage数据解析失败，使用内置数据', e);", 
     "console.error('localStorage data parsing failed, using built-in data', e);"),
    
    # User messages
    ("filtered.length + ' / ' + currentData.length + ' 条'", 
     "filtered.length + ' / ' + currentData.length + ' records'"),
    ("' (数据不足4周，WOI可能不准确)'", 
     "' (Insufficient data: less than 4 weeks, WOI may be inaccurate)'"),
    ("confirm('确定要Restore Sample Data吗？当前数据将被覆盖。')", 
     "confirm('Are you sure you want to restore sample data? Current data will be overwritten.')"),
    
    # JavaScript comments - translate all Chinese comments
    ('// Bug #7修复：设置合理默认值', '// Bug #7 fix: Set reasonable default value'),
    ('// 版本号自动递增逻辑', '// Version number auto-increment logic'),
    ('// 初始版本', '// Initial version'),
    ('// 主版本号+1，小数部分重置为0', '// Major version +1, reset minor version to 0'),
    ('// Bug #1, #3, #4, #8修复：添加数据转换层，支持新旧两种格式', '// Bug #1, #3, #4, #8 fix: Add data transformation layer, support both old and new formats'),
    ('// 检测数据格式', '// Detect data format'),
    ('// 旧格式，直接返回', '// Old format, return directly'),
    ('// 新格式转换为旧格式', '// Convert new format to old format'),
    ('// 按Year/Month/Week/BU/Brand/Model分组', '// Group by Year/Month/Week/BU/Brand/Model'),
    ('// 根据Indicator类型填充对应字段', '// Fill corresponding fields based on Indicator type'),
    ('// 转换为数组', '// Convert to array'),
    ('// Load data - 优先使用SAMPLE_DATA（内置数据）', '// Load data - prioritize SAMPLE_DATA (built-in data)'),
    ('// 如果localStorage有数据，询问用户是否使用', '// If localStorage has data, ask user whether to use it'),
    ('// 检查是否是压缩格式', '// Check if it is compressed format'),
    ('// 压缩格式，需要解压', '// Compressed format, need to decompress'),
    ('// 旧格式，直接normalize', '// Old format, normalize directly'),
    ('// 初始化时显示版本号', '// Display version number on initialization'),
    ('// 显示数据来源', '// Display data source'),
    ('// Bug #5修复：Indicator选择器单独处理，更新currentIndicator', '// Bug #5 fix: Handle Indicator selector separately, update currentIndicator'),
    ('// 版本号自动递增', '// Version number auto-increment'),
    ('// Bug #7修复：重置为合理默认值', '// Bug #7 fix: Reset to reasonable default value'),
    ('// Bug #5修复：保存indicator状态', '// Bug #5 fix: Save indicator state'),
    ('// Bug #5修复：恢复indicator状态', '// Bug #5 fix: Restore indicator state'),
    ('// Indicator filter - Bug #1修复：不再过滤行，而是记录当前指标用于后续展示', '// Indicator filter - Bug #1 fix: No longer filter rows, but record current indicator for subsequent display'),
    ('// 数据已normalize为宽表格式，不再按Indicator过滤行', '// Data has been normalized to wide table format, no longer filter rows by Indicator'),
    ('// currentIndicator 在 updateDashboard 中用于选择展示哪个字段', '// currentIndicator is used in updateDashboard to select which field to display'),
    ('// Model search (multi-keyword) - Bug #2修复：修正正则表达式', '// Model search (multi-keyword) - Bug #2 fix: Fix regular expression'),
    ('// Bug #1, #3修复：根据currentIndicator动态计算KPI', '// Bug #1, #3 fix: Dynamically calculate KPI based on currentIndicator'),
    ('// 根据Indicator Type选择数据源', '// Select data source based on Indicator Type'),
    ('// 计算KPI', '// Calculate KPI'),
    ('// Stock from last week - Bug #1修复：根据Indicator Type选择库存字段', '// Stock from last week - Bug #1 fix: Select inventory field based on Indicator Type'),
    ('// RBT没有库存数据，用销量代替', '// RBT has no inventory data, use sales volume instead'),
    ('// IHS没有库存数据，用销量代替', '// IHS has no inventory data, use sales volume instead'),
    ('// WOI: stock / avg weekly sellout (last 4 weeks) - Bug #1修复', '// WOI: stock / avg weekly sellout (last 4 weeks) - Bug #1 fix'),
    ('// Aggregate by month - Bug #3修复：传递Indicator Type', '// Aggregate by month - Bug #3 fix: Pass Indicator Type'),
    ('// Bug #3修复：支持动态字段', '// Bug #3 fix: Support dynamic fields'),
    ('// 保存所有指标数据', '// Save all indicator data'),
    ('// 加权平均计算所需字段', '// Fields required for weighted average calculation'),
    ('// 产品级别指标：累加', '// Product-level indicators: accumulate'),
    ('// WOI: 简单平均', '// WOI: simple average'),
    ('// API: 加权平均 (用销量加权)', '// API: weighted average (weighted by sales volume)'),
    ('// IHS_Market_Qty: 加权平均 (用销量加权)', '// IHS_Market_Qty: weighted average (weighted by sales volume)'),
    ('// IHS_Market_Amount: 加权平均 (用金额加权)', '// IHS_Market_Amount: weighted average (weighted by amount)'),
    ('// 计算加权平均值', '// Calculate weighted average'),
    ('// WOI简单平均', '// WOI simple average'),
    ('// API加权平均', '// API weighted average'),
    ('// IHS_Market_Qty加权平均', '// IHS_Market_Qty weighted average'),
    ('// IHS_Market_Amount加权平均', '// IHS_Market_Amount weighted average'),
    ('// 删除计数字段', '// Delete counter fields'),
    ('// Bug #3修复：支持动态字段', '// Bug #3 fix: Support dynamic fields'),
    ('// 根据currentIndicator选择显示的数据', '// Select data to display based on currentIndicator'),
    ('// 使用对应指标的数据', '// Use data from corresponding indicator'),
    ('// ASP只在显示销量或金额时计算，API/WOI/Stock等指标不显示ASP', '// ASP is only calculated when displaying sales volume or amount, ASP is not displayed for API/WOI/Stock and other indicators'),
    ('// 使用null而不是0，这样折线图不会显示', '// Use null instead of 0, so line chart will not display'),
    ('// 根据Indicator Type决定显示方式', '// Determine display method based on Indicator Type'),
    ('// 动态生成图表标题', '// Dynamically generate chart title'),
    ('// IHS是市场份额，显示百分比', '// IHS is market share, display as percentage'),
    ('// API是价格指数，不显示单位', '// API is price index, do not display unit'),
    ('// WOI显示周数', '// WOI displays weeks'),
    ('// 跳过null值（不显示ASP的情况）', '// Skip null values (when ASP is not displayed)'),
    ('// IHS显示为百分比', '// IHS displayed as percentage'),
    ('// 处理0值和边界情况', '// Handle 0 values and boundary cases'),
    ('// 根据Indicator Type选择格式化方式', '// Select formatting method based on Indicator Type'),
    ('// IHS显示为百分比', '// IHS displayed as percentage'),
    ('// 金额类指标使用货币格式', '// Amount indicators use currency format'),
    ('// 数量类指标使用数字格式', '// Quantity indicators use number format'),
    ('// Bug #4修复：支持动态字段', '// Bug #4 fix: Support dynamic fields'),
    ('// Bug #8修复：上传数据也要normalize', '// Bug #8 fix: Uploaded data also needs to be normalized'),
    ('// 版本号自动递增', '// Version number auto-increment'),
    ('// Bug #6修复：添加数据压缩功能，减少localStorage存储大小', '// Bug #6 fix: Add data compression function to reduce localStorage storage size'),
    ('// 移除冗余字段，只保留必要字段', '// Remove redundant fields, keep only necessary fields'),
    ('// 恢复完整字段名', '// Restore complete field names'),
]

# Apply all replacements
for old, new in replacements:
    content = content.replace(old, new)

# Write back
with open('rbt_psi_dashboard_v13.0.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('✅ Complete translation finished')
