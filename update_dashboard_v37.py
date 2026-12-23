import openpyxl
import json
import re

# 读取Excel文件
excel_file = r'C:\Users\zhangxy51\AppData\Roaming\mx\hermes-home\zhangxy51\.hermes\attachment\RBT sell-out results till W31-6e6c5f784ea5.xlsx'
wb = openpyxl.load_workbook(excel_file, data_only=True)
ws = wb['data']

print('=== 提取完整数据（修正月份映射）===\n')

# 动态检测所有产品类别
products = set()
for row_idx in range(3, ws.max_row + 1):
    product_cell = ws.cell(row=row_idx, column=1)
    if product_cell.value:
        products.add(str(product_cell.value).strip())

products = sorted(products)
print(f'检测到 {len(products)} 个产品类别\n')

# 获取周次列表
weeks = []
for col_idx in range(3, ws.max_column + 1):
    week_cell = ws.cell(row=2, column=col_idx)
    if week_cell.value:
        weeks.append((col_idx, str(week_cell.value)))

print(f'检测到 {len(weeks)} 个周次: {[w[1] for w in weeks]}\n')

# 修正月份映射逻辑
def get_month_from_week(week_str):
    """根据周次返回月份"""
    week_num = int(week_str.replace('W', ''))
    
    # 2026年周次与月份对应关系（估算）
    # W1-W4: 1月, W5-W8: 2月, ..., W49-W52: 12月
    # 更精确的映射：
    if week_num <= 4:
        return 1
    elif week_num <= 8:
        return 2
    elif week_num <= 13:
        return 3
    elif week_num <= 17:
        return 4
    elif week_num <= 21:
        return 5
    elif week_num <= 26:
        return 6
    elif week_num <= 30:
        return 7
    elif week_num <= 35:
        return 8
    elif week_num <= 39:
        return 9
    elif week_num <= 43:
        return 10
    elif week_num <= 48:
        return 11
    else:
        return 12

# 提取数据
dashboard_data = []
stock_data = {}  # 存储每个产品的库存数据

for col_idx, week in weeks:
    month = get_month_from_week(week)
    
    for row_idx in range(3, ws.max_row + 1):
        product_cell = ws.cell(row=row_idx, column=1)
        metric_cell = ws.cell(row=row_idx, column=2)
        
        if not product_cell.value or not metric_cell.value:
            continue
        
        product = str(product_cell.value).strip()
        metric = str(metric_cell.value).strip()
        
        # 提取销售数据
        if metric == 'Midea, pcs':
            sellout = ws.cell(row=row_idx, column=col_idx).value
            if sellout is None:
                continue
            
            amount = 0
            stock = 0
            
            # 查找对应的金额和库存
            for offset in range(1, 15):
                check_row = row_idx + offset
                if check_row > ws.max_row:
                    break
                
                check_metric = ws.cell(row=check_row, column=2).value
                if check_metric == 'Midea, ₽':
                    amount = ws.cell(row=check_row, column=col_idx).value or 0
                elif check_metric == 'Midea Stock, pcs':
                    stock = ws.cell(row=check_row, column=col_idx).value or 0
                    break
            
            dashboard_data.append({
                'Year': 2026,
                'Month': month,
                'Week': week,
                'BU Category': 'MDA',
                'Brand': 'MIDEA',
                'Model': product,
                'Sell-out Fact Qty': int(sellout),
                'Sell-out Amount (RUB)': int(amount),
                'Sell-out Plan Qty': 0,
                'Closing Stock Qty': int(stock)
            })

print(f'✓ 提取 {len(dashboard_data)} 条数据')
print(f'✓ 产品类别: {len(set(d["Model"] for d in dashboard_data))} 个')
print(f'✓ 总销售量: {sum(d["Sell-out Fact Qty"] for d in dashboard_data):,} 台')
print(f'✓ 总金额: {sum(d["Sell-out Amount (RUB)"] for d in dashboard_data):,} RUB')
print(f'✓ 总库存: {sum(d["Closing Stock Qty"] for d in dashboard_data):,} 台\n')

# 统计各月份数据
month_stats = {}
for d in dashboard_data:
    month = d['Month']
    if month not in month_stats:
        month_stats[month] = {'count': 0, 'sellout': 0, 'stock': 0}
    month_stats[month]['count'] += 1
    month_stats[month]['sellout'] += d['Sell-out Fact Qty']
    month_stats[month]['stock'] += d['Closing Stock Qty']

print('=== 各月份数据统计 ===')
for month in sorted(month_stats.keys()):
    stats = month_stats[month]
    print(f'{month}月: {stats["count"]}条, 销量{stats["sellout"]:,}台, 库存{stats["stock"]:,}台')

# 更新HTML文件
html_file = r'C:\Users\zhangxy51\Desktop\小龙虾\rbt_psi_dashboard.html'
with open(html_file, 'r', encoding='utf-8') as f:
    html_content = f.read()

# 替换SAMPLE_DATA
pattern = r'const SAMPLE_DATA = \[.*?\];'
js_data = json.dumps(dashboard_data, ensure_ascii=False)
replacement = f'const SAMPLE_DATA = {js_data};'
new_html = re.sub(pattern, replacement, html_content, flags=re.DOTALL)

# 升级版本号 v3.6 -> v3.7
new_html = new_html.replace('v3.6', 'v3.7')

# 写入文件
with open(html_file, 'w', encoding='utf-8') as f:
    f.write(new_html)

print('\n✓ Dashboard已更新')
print('✓ 版本号升级到 v3.7')
