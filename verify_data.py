import openpyxl
import json

excel_file = r'C:\Users\zhangxy51\AppData\Roaming\mx\hermes-home\zhangxy51\.hermes\attachment\RBT sell-out results till W31-6e6c5f784ea5.xlsx'
wb = openpyxl.load_workbook(excel_file, data_only=True)
ws = wb['data']

# 读取表头
headers = [ws.cell(row=1, column=c).value for c in range(1, ws.max_column+1)]
print('=== 表头 ===')
print(headers)

# 收集所有IHS和API数据
ihs_data = {}  # {week: {product: value}}
api_data = {}  # {week: {product: value}}
sellout_data = {}  # {week: {product: value}}

for row_idx in range(2, ws.max_row + 1):
    year = ws.cell(row=row_idx, column=1).value
    month = ws.cell(row=row_idx, column=2).value
    week = ws.cell(row=row_idx, column=3).value
    bu = ws.cell(row=row_idx, column=4).value
    brand = ws.cell(row=row_idx, column=5).value
    model = ws.cell(row=row_idx, column=6).value
    indicator = ws.cell(row=row_idx, column=7).value
    value = ws.cell(row=row_idx, column=8).value
    
    if not week or not model or not indicator:
        continue
    
    week_str = str(week)
    model_str = str(model)
    
    if indicator == 'IHS_Market_Qty':
        if week_str not in ihs_data:
            ihs_data[week_str] = {}
        ihs_data[week_str][model_str] = float(value) if value else 0
    
    if indicator == 'API':
        if week_str not in api_data:
            api_data[week_str] = {}
        api_data[week_str][model_str] = float(value) if value else 0
    
    if indicator == 'Midea_Sellout_Qty':
        if week_str not in sellout_data:
            sellout_data[week_str] = {}
        sellout_data[week_str][model_str] = float(value) if value else 0

# 分析IHS数据
print('\n=== IHS_Market_Qty 数据分析 ===')
print('IHS是市场份额数据，每个产品有独立的值')
for week in sorted(ihs_data.keys())[:5]:
    products = ihs_data[week]
    values = list(products.values())
    print(f'{week}: {len(products)}个产品')
    for p, v in sorted(products.items()):
        print(f'  {p}: {v:.6f}')
    print(f'  合计(sum): {sum(values):.6f}')
    print(f'  平均(avg): {sum(values)/len(values):.6f}')

# 分析API数据
print('\n=== API 数据分析 ===')
print('API是价格指数，每个产品有独立的值')
for week in sorted(api_data.keys())[:5]:
    products = api_data[week]
    values = list(products.values())
    print(f'{week}: {len(products)}个产品')
    for p, v in sorted(products.items()):
        print(f'  {p}: {v:.2f}')
    print(f'  合计(sum): {sum(values):.2f}')
    print(f'  平均(avg): {sum(values)/len(values):.2f}')
    
    # 计算加权平均API（用销量加权）
    if week in sellout_data:
        weighted_sum = 0
        total_qty = 0
        for p in products:
            qty = sellout_data[week].get(p, 0)
            weighted_sum += products[p] * qty
            total_qty += qty
        if total_qty > 0:
            weighted_avg = weighted_sum / total_qty
            print(f'  加权平均API: {weighted_avg:.2f}')

wb.close()
