import openpyxl
import json
from datetime import datetime

filepath = r'C:\Users\zhangxy51\AppData\Roaming\mx\hermes-home\zhangxy51\.hermes\attachment\RBT sell-out results till W31-fb75a8d8b7db.xlsx'
wb = openpyxl.load_workbook(filepath, data_only=True)

# Parse 'data' sheet
ws = wb['data']
rows = []
for row in ws.iter_rows(values_only=True):
    rows.append(list(row))

# Extract weeks from row 2 (index 1)
week_row = rows[1]
weeks = []
for i in range(2, len(week_row)):
    if week_row[i] and str(week_row[i]).startswith('W'):
        weeks.append(str(week_row[i]))

# Map weeks to months (FY2026 starts April 2025)
# W31-W52 = 2025, W1-W30 = 2026
week_to_month = {}
for w in weeks:
    wnum = int(w[1:])
    if wnum >= 31:
        # 2025 weeks: W31=Aug, W32=Aug, W33=Aug, W34=Sep, W35=Sep, W36=Sep, W37=Oct, W38=Oct, W39=Oct, W40=Nov, W41=Nov, W42=Nov, W43=Dec, W44=Dec, W45=Dec, W46=Jan, W47=Jan, W48=Jan, W49=Feb, W50=Feb, W51=Mar, W52=Mar
        if wnum in [31, 32, 33]: month = 8
        elif wnum in [34, 35, 36]: month = 9
        elif wnum in [37, 38, 39]: month = 10
        elif wnum in [40, 41, 42]: month = 11
        elif wnum in [43, 44, 45]: month = 12
        elif wnum in [46, 47, 48]: month = 1
        elif wnum in [49, 50]: month = 2
        elif wnum in [51, 52]: month = 3
        year = 2025 if month >= 8 else 2026
    else:
        # 2026 weeks
        if wnum <= 4: month = 4
        elif wnum <= 8: month = 5
        elif wnum <= 13: month = 6
        elif wnum <= 17: month = 7
        elif wnum <= 21: month = 8
        elif wnum <= 26: month = 9
        elif wnum <= 30: month = 10
        year = 2026
    week_to_month[w] = {'year': year, 'month': month}

# Parse categories
ROWS_PER_CAT = 14
flat_data = []
row_idx = 2

# BU mapping
bu_map = {
    'REF': 'MDA',
    'REF (BI)': 'MDA',
    'LAD': 'MDA',
    'WM': 'MDA',
    'Dryer': 'MDA',
    'FS Cooker': 'MDA',
    'DWS': 'MDA',
    'OVEN': 'MDA',
    'BI MWO': 'MDA',
    'Electric Hob': 'MDA',
    'Gas Hob': 'MDA',
    'Cooker Hood': 'MDA',
    'FS MWO': 'SDA',
    'VC all': 'SDA',
    'Air Fryer': 'SDA',
    'Multicooker': 'SDA',
    'Kettle': 'SDA',
    'Induction Cooker': 'SDA'
}

while row_idx < len(rows):
    cat_name = rows[row_idx][0] if rows[row_idx] else ''
    if not cat_name or cat_name == '':
        row_idx += 1
        continue
    
    metric_label = rows[row_idx][1] if rows[row_idx] else ''
    if metric_label != 'IHS, pcs':
        row_idx += 1
        continue
    
    bu = bu_map.get(str(cat_name), 'Other')
    
    for w_idx, week in enumerate(weeks):
        col = w_idx + 2
        if col >= len(rows[row_idx]):
            break
        
        def safe_num(v):
            if v is None or v == '':
                return 0
            try:
                n = float(v)
                return n if not (n != n) else 0
            except:
                return 0
        
        ihs_share = safe_num(rows[row_idx][col])
        midea_pcs = safe_num(rows[row_idx + 1][col]) if row_idx + 1 < len(rows) else 0
        rbt_total_pcs = safe_num(rows[row_idx + 2][col]) if row_idx + 2 < len(rows) else 0
        api = safe_num(rows[row_idx + 6][col]) if row_idx + 6 < len(rows) else 0
        midea_amt = safe_num(rows[row_idx + 7][col]) if row_idx + 7 < len(rows) else 0
        midea_stock = safe_num(rows[row_idx + 11][col]) if row_idx + 11 < len(rows) else 0
        
        wm = week_to_month.get(week, {'year': 2026, 'month': 1})
        
        # Generate sample data for missing fields
        # Sell-in: assume it's 1.1x sell-out (sample)
        sell_in = int(midea_pcs * 1.1) if midea_pcs > 0 else 0
        # Plan: assume it's close to actual (sample)
        sell_out_plan = int(midea_pcs * 1.02) if midea_pcs > 0 else 0
        
        flat_data.append({
            'Year': wm['year'],
            'Month': wm['month'],
            'Week': week,
            'BU Category': bu,
            'Brand': 'Midea',
            'Model': str(cat_name),
            'Sell-in Qty': sell_in,
            'Sell-out Fact Qty': int(midea_pcs),
            'Sell-out Amount (RUB)': int(midea_amt),
            'Sell-out Plan Qty': sell_out_plan,
            'Closing Stock Qty': int(midea_stock)
        })
    
    row_idx += ROWS_PER_CAT + 1

# Output as JSON
output = {
    'data': flat_data,
    'meta': {
        'total_rows': len(flat_data),
        'brands': list(set(d['Brand'] for d in flat_data)),
        'bu_categories': list(set(d['BU Category'] for d in flat_data)),
        'models': list(set(d['Model'] for d in flat_data)),
        'weeks': weeks,
        'generated_at': datetime.now().isoformat()
    }
}

with open(r'C:\Users\zhangxy51\Desktop\小龙虾\sample_data.json', 'w', encoding='utf-8') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"Generated {len(flat_data)} rows")
print(f"Brands: {output['meta']['brands']}")
print(f"BU Categories: {output['meta']['bu_categories']}")
print(f"Models: {output['meta']['models']}")
print(f"Weeks: {len(weeks)}")
