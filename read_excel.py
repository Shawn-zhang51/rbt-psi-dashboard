import openpyxl
import json

# 读取Excel文件
wb = openpyxl.load_workbook('rbt_data_w31.xlsx', data_only=True)
ws = wb.active

# 获取表头
headers = [cell.value for cell in ws[1]]
print('=== 列名 ===')
for i, header in enumerate(headers, 1):
    print(f'{i}. {header}')

# 读取数据
data = []
for row in ws.iter_rows(min_row=2, values_only=True):
    row_dict = {}
    for i, value in enumerate(row):
        if i < len(headers):
            row_dict[headers[i]] = value
    data.append(row_dict)

print(f'\n=== 数据概览 ===')
print(f'总行数: {len(data)}')

# 显示前3行样本
print(f'\n=== 样本数据（前3行）===')
for i in range(min(3, len(data))):
    print(f'行 {i+1}: {data[i]}')

# 统计唯一值
years = sorted(set(row['Year'] for row in data if 'Year' in row))
months = sorted(set(row['Month'] for row in data if 'Month' in row))
weeks = sorted(set(row['Week'] for row in data if 'Week' in row))
bus = sorted(set(row['BU Category'] for row in data if 'BU Category' in row))
brands = sorted(set(row['Brand'] for row in data if 'Brand' in row))
models = sorted(set(row['Model'] for row in data if 'Model' in row))

print(f'\n=== 唯一值统计 ===')
print(f'Year: {years}')
print(f'Month: {months}')
print(f'Week: {weeks}')
print(f'BU Category: {bus}')
print(f'Brand: {brands}')
print(f'Model: {models}')

# 保存为JSON
with open('sample_data_new.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f'\n✓ 已保存为 sample_data_new.json')
