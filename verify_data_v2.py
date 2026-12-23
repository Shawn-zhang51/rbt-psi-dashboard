import openpyxl

excel_file = r'C:\Users\zhangxy51\AppData\Roaming\mx\hermes-home\zhangxy51\.hermes\attachment\RBT sell-out results till W31-6e6c5f784ea5.xlsx'
wb = openpyxl.load_workbook(excel_file, data_only=True)
ws = wb['data']

# 读取周次
weeks = []
for col_idx in range(3, ws.max_column + 1):
    week = ws.cell(row=2, column=col_idx).value
    if week:
        weeks.append((col_idx, str(week)))

print(f'=== 周次列表 ===')
print(f'共{len(weeks)}周: {[w[1] for w in weeks[:10]]}...')

# 收集所有产品的IHS和API数据
ihs_by_product = {}  # {product: {week: value}}
api_by_product = {}  # {product: {week: value}}
midea_sellout_by_product = {}  # {product: {week: value}}

for row_idx in range(3, ws.max_row + 1):
    product = ws.cell(row=row_idx, column=1).value
    metric = ws.cell(row=row_idx, column=2).value
    
    if not product or not metric:
        continue
    
    product = str(product).strip()
    metric = str(metric).strip()
    
    for col_idx, week in weeks:
        value = ws.cell(row=row_idx, column=col_idx).value
        if value is None:
            continue
        
        # 处理Excel错误值
        try:
            float_val = float(value)
        except (ValueError, TypeError):
            continue
        
        if metric == 'IHS, pcs':
            if product not in ihs_by_product:
                ihs_by_product[product] = {}
            ihs_by_product[product][week] = float_val
        
        elif metric == 'API':
            if product not in api_by_product:
                api_by_product[product] = {}
            api_by_product[product][week] = float_val
        
        elif metric == 'Midea, pcs':
            if product not in midea_sellout_by_product:
                midea_sellout_by_product[product] = {}
            midea_sellout_by_product[product][week] = float_val

print(f'\n=== 产品列表 ===')
print(f'共{len(ihs_by_product)}个产品有IHS数据')
print(f'共{len(api_by_product)}个产品有API数据')

# 分析IHS数据
print(f'\n=== IHS数据核实 ===')
print('IHS是每个产品独立的市场份额数据')
for product in sorted(ihs_by_product.keys())[:5]:
    weeks_data = ihs_by_product[product]
    print(f'\n{product}:')
    for week in sorted(weeks_data.keys())[:5]:
        print(f'  {week}: {weeks_data[week]:.6f}')

# 分析API数据
print(f'\n=== API数据核实 ===')
print('API是每个产品独立的价格指数')
for product in sorted(api_by_product.keys())[:5]:
    weeks_data = api_by_product[product]
    print(f'\n{product}:')
    for week in sorted(weeks_data.keys())[:5]:
        print(f'  {week}: {weeks_data[week]:.2f}')

# 计算加权平均API
print(f'\n=== 加权平均API计算 ===')
print('用Midea销量加权计算平均API')
for week in ['W31', 'W32', 'W33', 'W34', 'W35']:
    weighted_sum = 0
    total_qty = 0
    for product in api_by_product:
        if week in api_by_product[product] and week in midea_sellout_by_product.get(product, {}):
            api_val = api_by_product[product][week]
            qty_val = midea_sellout_by_product[product][week]
            weighted_sum += api_val * qty_val
            total_qty += qty_val
    
    if total_qty > 0:
        weighted_avg = weighted_sum / total_qty
        print(f'{week}: 加权平均API = {weighted_avg:.2f} (总销量={total_qty:.0f})')

wb.close()
