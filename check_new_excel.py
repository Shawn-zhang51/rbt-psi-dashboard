import openpyxl

# 读取新Excel文件
excel_file = r'C:\Users\zhangxy51\AppData\Roaming\mx\hermes-home\zhangxy51\.hermes\attachment\RBT sell-out results till W31-6e6c5f784ea5.xlsx'
wb = openpyxl.load_workbook(excel_file, data_only=True)

print(f'工作表数量: {len(wb.sheetnames)}')
print(f'工作表名称: {wb.sheetnames}\n')

# 检查data工作表
ws = wb['data']
print(f'=== data工作表 ===')
print(f'行数: {ws.max_row}, 列数: {ws.max_column}\n')

# 检查周次
print('=== 周次信息 ===')
weeks = []
for col_idx in range(3, min(30, ws.max_column + 1)):
    week_cell = ws.cell(row=2, column=col_idx)
    if week_cell.value:
        weeks.append((col_idx, str(week_cell.value)))
        print(f'列{col_idx}: {week_cell.value}')

print(f'\n总计: {len(weeks)} 个周次\n')

# 检查产品类别
print('=== 产品类别 ===')
products = set()
for row_idx in range(3, ws.max_row + 1):
    product_cell = ws.cell(row=row_idx, column=1)
    if product_cell.value:
        products.add(str(product_cell.value).strip())

for p in sorted(products):
    print(f'  - {p}')

print(f'\n总计: {len(products)} 个产品类别\n')

# 检查某个产品的完整数据
print('=== REF产品数据示例 ===')
for row_idx in range(3, min(20, ws.max_row + 1)):
    product_cell = ws.cell(row=row_idx, column=1)
    metric_cell = ws.cell(row=row_idx, column=2)
    
    if product_cell.value and str(product_cell.value).strip() == 'REF':
        product = str(product_cell.value).strip()
        metric = str(metric_cell.value).strip() if metric_cell.value else ''
        
        # 显示前5周的数据
        week_data = []
        for col_idx, week in weeks[:5]:
            value = ws.cell(row=row_idx, column=col_idx).value
            week_data.append(f'{week}={value}')
        
        print(f'{metric}: {", ".join(week_data)}')
