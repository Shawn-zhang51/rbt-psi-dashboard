import openpyxl
import json

# 读取Excel文件
excel_file = r'C:\Users\zhangxy51\AppData\Roaming\mx\hermes-home\zhangxy51\.hermes\attachment\RBT sell-out results till W31-aff148214e1d.xlsx'
wb = openpyxl.load_workbook(excel_file, data_only=True)
ws = wb['data']  # 使用data工作表

print('=== 提取W31-W50数据 ===\n')

# 获取周次列表（第2行）
weeks = []
for col_idx in range(3, ws.max_column + 1):
    week_cell = ws.cell(row=2, column=col_idx)
    if week_cell.value:
        weeks.append((col_idx, str(week_cell.value)))

print(f'找到 {len(weeks)} 个周次: {[w[1] for w in weeks]}\n')

# 产品类别列表
products = ['REF', 'LAD', 'FS Cooker', 'DWS', 'OVEN', 'BI MWO', 'Electric Hob', 
            'Gas Hob', 'Cooker Hood', 'FS MWO', 'VC all', 'Air Fryer', 
            'Multicooker', 'Kettle', 'Induction Cooker', 'Multi Cooker (Rice Cooker)', 
            'Pressure Cooker']

# 提取数据
dashboard_data = []

for col_idx, week in weeks:
    # 确定月份
    week_num = int(week.replace('W', ''))
    if week_num <= 13:
        month = 1
    elif week_num <= 26:
        month = 4
    elif week_num <= 39:
        month = 7
    else:
        month = 10
    
    # 遍历每个产品
    for row_idx in range(3, ws.max_row + 1):
        product_cell = ws.cell(row=row_idx, column=1)
        metric_cell = ws.cell(row=row_idx, column=2)
        
        if not product_cell.value or not metric_cell.value:
            continue
        
        product = str(product_cell.value).strip()
        metric = str(metric_cell.value).strip()
        
        # 只提取Midea相关数据
        if product not in products:
            continue
        
        # 提取销量
        if metric == 'Midea, pcs':
            sellout = ws.cell(row=row_idx, column=col_idx).value
            if sellout is None:
                continue
            
            # 查找对应的金额和库存
            amount = 0
            stock = 0
            
            # 向下查找金额和库存
            for offset in range(1, 10):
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

print(f'成功提取 {len(dashboard_data)} 条数据\n')

# 统计
weeks_in_data = set(d['Week'] for d in dashboard_data)
products_in_data = set(d['Model'] for d in dashboard_data)
total_sellout = sum(d['Sell-out Fact Qty'] for d in dashboard_data)
total_amount = sum(d['Sell-out Amount (RUB)'] for d in dashboard_data)

print(f'周次范围: {sorted(weeks_in_data)}')
print(f'产品类别数: {len(products_in_data)}')
print(f'总销售量: {total_sellout:,} 台')
print(f'总金额: {total_amount:,} RUB')

# 保存为JSON
with open('sample_data_full.json', 'w', encoding='utf-8') as f:
    json.dump(dashboard_data, f, ensure_ascii=False, indent=2)

print(f'\n✓ 已保存到 sample_data_full.json')
