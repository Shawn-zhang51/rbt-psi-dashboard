import openpyxl

# 读取Excel文件
excel_file = r'C:\Users\zhangxy51\AppData\Roaming\mx\hermes-home\zhangxy51\.hermes\attachment\RBT sell-out results till W31-aff148214e1d.xlsx'
wb = openpyxl.load_workbook(excel_file, data_only=True)
ws = wb['data']

print('=== 检查所有产品类别 ===\n')

# 收集所有产品类别
products = set()
for row_idx in range(3, ws.max_row + 1):
    product_cell = ws.cell(row=row_idx, column=1)
    if product_cell.value:
        products.add(str(product_cell.value).strip())

print(f'找到 {len(products)} 个产品类别:')
for p in sorted(products):
    print(f'  - {p}')

# 检查REF(BI)相关数据
print('\n=== 检查REF(BI)数据 ===\n')
for row_idx in range(3, ws.max_row + 1):
    product_cell = ws.cell(row=row_idx, column=1)
    metric_cell = ws.cell(row=row_idx, column=2)
    
    if product_cell.value and 'REF' in str(product_cell.value).upper():
        product = str(product_cell.value).strip()
        metric = str(metric_cell.value).strip() if metric_cell.value else ''
        
        if 'BI' in product.upper() or metric == 'Midea, pcs':
            # 显示前3周的数据
            w31 = ws.cell(row=row_idx, column=3).value
            w32 = ws.cell(row=row_idx, column=4).value
            w33 = ws.cell(row=row_idx, column=5).value
            
            print(f'{product} | {metric}: W31={w31}, W32={w32}, W33={w33}')
