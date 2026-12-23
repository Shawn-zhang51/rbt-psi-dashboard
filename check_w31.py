import openpyxl
import json
import sys

# 读取Excel文件
excel_file = r'C:\Users\zhangxy51\AppData\Roaming\mx\hermes-home\zhangxy51\.hermes\attachment\RBT sell-out results till W31-aff148214e1d.xlsx'
wb = openpyxl.load_workbook(excel_file, data_only=True)

print(f'工作表数量: {len(wb.sheetnames)}')
print(f'工作表名称: {wb.sheetnames}\n')

# 检查每个工作表
for sheet_name in wb.sheetnames[:5]:  # 只检查前5个
    ws = wb[sheet_name]
    print(f'=== {sheet_name} ===')
    print(f'行数: {ws.max_row}, 列数: {ws.max_column}')
    
    # 查找表头
    for row_idx in range(1, min(15, ws.max_row + 1)):
        row_values = []
        for col_idx in range(1, min(10, ws.max_column + 1)):
            cell = ws.cell(row=row_idx, column=col_idx)
            if cell.value:
                row_values.append(f'[{col_idx}]{cell.value}')
        if row_values:
            print(f'  行{row_idx}: {" | ".join(row_values[:5])}')
    print()
