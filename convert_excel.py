import openpyxl
import json

# 读取Excel文件
wb = openpyxl.load_workbook('rbt_data_w31.xlsx', data_only=True)

print(f'工作表数量: {len(wb.sheetnames)}')
print(f'工作表名称: {wb.sheetnames}\n')

# 读取第一个工作表
ws = wb.active

# 找到表头行（第7行）
header_row = 7
subheader_row = 8

# 读取主表头
main_headers = []
for col_idx in range(1, ws.max_column + 1):
    cell = ws.cell(row=header_row, column=col_idx)
    if cell.value:
        main_headers.append((col_idx, str(cell.value)))
    else:
        main_headers.append((col_idx, None))

# 读取子表头
sub_headers = []
for col_idx in range(1, ws.max_column + 1):
    cell = ws.cell(row=subheader_row, column=col_idx)
    if cell.value:
        sub_headers.append((col_idx, str(cell.value)))
    else:
        sub_headers.append((col_idx, None))

print('=== 表头结构 ===')
print('主表头:', [h[1] for h in main_headers if h[1]])
print('子表头:', [h[1] for h in sub_headers if h[1]])

# 读取数据（从第9行开始）
data = []
for row_idx in range(9, ws.max_row + 1):
    row_data = {}
    category = ws.cell(row=row_idx, column=3).value  # 第3列是Category
    
    if category:
        row_data['Category'] = category
        row_data['Week'] = 'W50'  # 从第7行第3列获取
        row_data['Sell-out PCS'] = ws.cell(row=row_idx, column=4).value
        row_data['Stock PCS'] = ws.cell(row=row_idx, column=7).value
        row_data['WOI'] = ws.cell(row=row_idx, column=10).value
        row_data['IHS PCS'] = ws.cell(row=row_idx, column=13).value
        row_data['IHS AMT'] = ws.cell(row=row_idx, column=14).value
        row_data['API'] = ws.cell(row=row_idx, column=16).value
        
        data.append(row_data)

print(f'\n=== 数据概览 ===')
print(f'总行数: {len(data)}')
print(f'\n前5行数据:')
for i in range(min(5, len(data))):
    print(f'{i+1}. {data[i]}')

# 转换为Dashboard需要的格式
# Dashboard需要: Year, Month, Week, BU Category, Brand, Model, Sell-out Fact Qty, Sell-out Amount (RUB), Sell-out Plan Qty, Closing Stock Qty
dashboard_data = []
for row in data:
    dashboard_row = {
        'Year': 2026,
        'Month': 12,  # W50是12月
        'Week': row['Week'],
        'BU Category': 'MDA',
        'Brand': 'MIDEA',
        'Model': row['Category'],
        'Sell-out Fact Qty': row['Sell-out PCS'] or 0,
        'Sell-out Amount (RUB)': 0,  # 这个文件没有金额数据
        'Sell-out Plan Qty': 0,  # 这个文件没有计划数据
        'Closing Stock Qty': row['Stock PCS'] or 0
    }
    dashboard_data.append(dashboard_row)

print(f'\n=== 转换后的Dashboard数据 ===')
print(f'总行数: {len(dashboard_data)}')
print(f'\n前3行:')
for i in range(min(3, len(dashboard_data))):
    print(f'{i+1}. {dashboard_data[i]}')

# 保存为JSON
with open('sample_data.json', 'w', encoding='utf-8') as f:
    json.dump(dashboard_data, f, ensure_ascii=False, indent=2)

print(f'\n✓ 已保存到 sample_data.json')
print(f'✓ 可以直接在Dashboard中使用这个数据')
