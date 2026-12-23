import openpyxl

excel_file = r'C:\Users\zhangxy51\AppData\Roaming\mx\hermes-home\zhangxy51\.hermes\attachment\RBT sell-out results till W31-6e6c5f784ea5.xlsx'
wb = openpyxl.load_workbook(excel_file, data_only=True)

print('=== Sheet列表 ===')
print(wb.sheetnames)

ws = wb['data']
print(f'\n=== 工作表维度 ===')
print(f'max_row: {ws.max_row}, max_column: {ws.max_column}')

print('\n=== 前10行数据 ===')
for row_idx in range(1, min(11, ws.max_row + 1)):
    row_data = []
    for col_idx in range(1, min(10, ws.max_column + 1)):
        cell = ws.cell(row=row_idx, column=col_idx)
        if cell.value is not None:
            row_data.append(f'[{col_idx}]{cell.value}')
    print(f'Row {row_idx}: {row_data}')

print('\n=== 检查Indicator列(第7列)的唯一值 ===')
indicators = set()
for row_idx in range(2, min(50, ws.max_row + 1)):
    val = ws.cell(row=row_idx, column=7).value
    if val:
        indicators.add(str(val))
print(f'Indicators: {sorted(indicators)}')

wb.close()
