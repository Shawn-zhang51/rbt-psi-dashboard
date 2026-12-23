import json

# 读取清理后的数据
with open('sample_data_cleaned.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# 转换为JavaScript数组格式（单行）
js_data = json.dumps(data, ensure_ascii=False)

# 读取HTML文件
with open('rbt_psi_dashboard.html', 'r', encoding='utf-8') as f:
    html_content = f.read()

# 替换SAMPLE_DATA
import re
pattern = r'const SAMPLE_DATA = \[.*?\];'
replacement = f'const SAMPLE_DATA = {js_data};'
new_html = re.sub(pattern, replacement, html_content, flags=re.DOTALL)

# 更新版本号
new_html = new_html.replace('<title>RBT PSI Analysis Dashboard v3.2</title>', 
                            '<title>RBT PSI Analysis Dashboard v3.3</title>')
new_html = new_html.replace('<span class="ver-badge">v3.2</span>', 
                            '<span class="ver-badge">v3.3</span>')

# 写入新文件
with open('rbt_psi_dashboard.html', 'w', encoding='utf-8') as f:
    f.write(new_html)

print(f'✓ 已更新 {len(data)} 条数据到Dashboard')
print(f'✓ 版本号已更新为 v3.3')
print(f'\n数据摘要:')
total_qty = sum(item['Sell-out Fact Qty'] for item in data)
total_stock = sum(item['Closing Stock Qty'] for item in data)
print(f'  - 产品类别数: {len(data)}')
print(f'  - 总销售量: {total_qty:,} 台')
print(f'  - 总库存量: {total_stock:,} 台')
