import json

# 读取原始数据
with open('sample_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# 清理数据：删除无效行
invalid_models = ['SDA', 'W50', 'total MDA', 'total SDA']
cleaned_data = []

for row in data:
    model = row.get('Model', '')
    # 跳过无效行和汇总行
    if model in invalid_models:
        continue
    # 跳过Sell-out Fact Qty为字符串的行（表头误读）
    if isinstance(row.get('Sell-out Fact Qty'), str):
        continue
    cleaned_data.append(row)

print(f'原始数据行数: {len(data)}')
print(f'清理后数据行数: {len(cleaned_data)}')
print(f'\n清理后的产品类别:')
for row in cleaned_data:
    print(f"  - {row['Model']}: {row['Sell-out Fact Qty']} units")

# 保存清理后的数据
with open('sample_data_cleaned.json', 'w', encoding='utf-8') as f:
    json.dump(cleaned_data, f, ensure_ascii=False, indent=2)

print(f'\n✓ 已保存到 sample_data_cleaned.json')
