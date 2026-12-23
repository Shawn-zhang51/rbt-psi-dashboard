import openpyxl
import json
import re

# 读取Excel文件
excel_file = r'C:\Users\zhangxy51\AppData\Roaming\mx\hermes-home\zhangxy51\.hermes\attachment\RBT sell-out results till W31-aff148214e1d.xlsx'
wb = openpyxl.load_workbook(excel_file, data_only=True)
ws = wb['data']

print('=== 提取完整数据（包含所有产品类别）===\n')

# 动态检测所有产品类别
products = set()
for row_idx in range(3, ws.max_row + 1):
    product_cell = ws.cell(row=row_idx, column=1)
    if product_cell.value:
        products.add(str(product_cell.value).strip())

products = sorted(products)
print(f'检测到 {len(products)} 个产品类别: {products}\n')

# 获取周次列表
weeks = []
for col_idx in range(3, ws.max_column + 1):
    week_cell = ws.cell(row=2, column=col_idx)
    if week_cell.value:
        weeks.append((col_idx, str(week_cell.value)))

print(f'检测到 {len(weeks)} 个周次: {[w[1] for w in weeks[:5]]}...{[w[1] for w in weeks[-3:]]}\n')

# 提取数据
dashboard_data = []

for col_idx, week in weeks:
    week_num = int(week.replace('W', ''))
    if week_num <= 13:
        month = 1
    elif week_num <= 26:
        month = 4
    elif week_num <= 39:
        month = 7
    else:
        month = 10
    
    for row_idx in range(3, ws.max_row + 1):
        product_cell = ws.cell(row=row_idx, column=1)
        metric_cell = ws.cell(row=row_idx, column=2)
        
        if not product_cell.value or not metric_cell.value:
            continue
        
        product = str(product_cell.value).strip()
        metric = str(metric_cell.value).strip()
        
        # 只提取Midea销售数据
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
print(f'✓ 总金额: {sum(d["Sell-out Amount (RUB)"] for d in dashboard_data):,} RUB\n')

# 更新HTML文件
html_file = r'C:\Users\zhangxy51\Desktop\小龙虾\rbt_psi_dashboard.html'
with open(html_file, 'r', encoding='utf-8') as f:
    html_content = f.read()

# 替换SAMPLE_DATA
pattern = r'const SAMPLE_DATA = \[.*?\];'
js_data = json.dumps(dashboard_data, ensure_ascii=False)
replacement = f'const SAMPLE_DATA = {js_data};'
new_html = re.sub(pattern, replacement, html_content, flags=re.DOTALL)

# 升级版本号 v3.5 -> v3.6
new_html = new_html.replace('v3.5', 'v3.6')

# 写入文件
with open(html_file, 'w', encoding='utf-8') as f:
    f.write(new_html)

print('✓ Dashboard已更新')
print('✓ 版本号升级到 v3.6')
print('\n=== 产品类别清单 ===')
for p in sorted(set(d['Model'] for d in dashboard_data)):
    count = sum(1 for d in dashboard_data if d['Model'] == p)
    print(f'  - {p}: {count}条数据')
