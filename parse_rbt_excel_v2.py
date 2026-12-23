import pandas as pd
import json
import sys

def parse_rbt_excel(file_path):
    """
    正确解析RBT Excel的行式结构
    每行代表一个品类的一个指标（如：REF Midea, pcs / REF RBT Total, pcs）
    """
    
    # 读取data sheet
    df = pd.read_excel(file_path, sheet_name='data', header=None)
    
    # 提取周次信息（第1行）
    weeks = df.iloc[1, 2:].tolist()  # 从第2列开始是周次
    weeks = [str(w).strip() for w in weeks if pd.notna(w)]
    
    # 提取年份信息（第0行）
    years = df.iloc[0, 2:].tolist()
    years = [int(y) if pd.notna(y) else 2026 for y in years]
    
    print(f"检测到 {len(weeks)} 周数据: {weeks[:5]}...")
    
    # 解析每一行数据
    records = []
    
    # 按品类分组处理
    current_category = None
    current_model = None
    
    for idx in range(2, len(df)):
        row = df.iloc[idx]
        
        # 第0列：品类/型号名称
        col0 = row[0]
        # 第1列：指标类型
        col1 = row[1]
        
        if pd.notna(col0):
            # 新的品类或型号
            current_model = str(col0).strip()
            # 判断是品类还是型号
            if current_model in ['REF', 'LAD', 'WM', 'SDA', 'MDA', 'FS Cooker', 'DWS', 'OVEN', 'BI MWO', 'Electric Hob', 'Gas Hob', 'Cooker Hood']:
                current_category = current_model
            else:
                # 是型号，保持当前品类
                pass
        
        if pd.isna(col1) or pd.isna(col0):
            continue
        
        indicator = str(col1).strip()
        
        # 解析不同指标
        if indicator == 'Midea, pcs':
            # 美的销量
            values = row[2:].tolist()
            for i, val in enumerate(values):
                if i < len(weeks) and pd.notna(val):
                    records.append({
                        'Year': years[i] if i < len(years) else 2026,
                        'Month': 1,  # 需要计算
                        'Week': weeks[i],
                        'BU Category': current_category if current_category else 'MDA',
                        'Brand': 'Midea',
                        'Model': current_model if current_model else current_category,
                        'Indicator': 'Midea_Sellout_Qty',
                        'Value': float(val)
                    })
        
        elif indicator == 'RBT Total, pcs':
            # RBT渠道总销量
            values = row[2:].tolist()
            for i, val in enumerate(values):
                if i < len(weeks) and pd.notna(val):
                    records.append({
                        'Year': years[i] if i < len(years) else 2026,
                        'Month': 1,
                        'Week': weeks[i],
                        'BU Category': current_category if current_category else 'MDA',
                        'Brand': 'RBT Total',
                        'Model': current_model if current_model else current_category,
                        'Indicator': 'RBT_Total_Qty',
                        'Value': float(val)
                    })
        
        elif indicator == 'Midea, ₽':
            # 美的销售额
            values = row[2:].tolist()
            for i, val in enumerate(values):
                if i < len(weeks) and pd.notna(val):
                    records.append({
                        'Year': years[i] if i < len(years) else 2026,
                        'Month': 1,
                        'Week': weeks[i],
                        'BU Category': current_category if current_category else 'MDA',
                        'Brand': 'Midea',
                        'Model': current_model if current_model else current_category,
                        'Indicator': 'Midea_Sellout_Amount',
                        'Value': float(val)
                    })
        
        elif indicator == 'RBT Total, ₽':
            # RBT渠道总销售额
            values = row[2:].tolist()
            for i, val in enumerate(values):
                if i < len(weeks) and pd.notna(val):
                    records.append({
                        'Year': years[i] if i < len(years) else 2026,
                        'Month': 1,
                        'Week': weeks[i],
                        'BU Category': current_category if current_category else 'MDA',
                        'Brand': 'RBT Total',
                        'Model': current_model if current_model else current_category,
                        'Indicator': 'RBT_Total_Amount',
                        'Value': float(val)
                    })
        
        elif indicator == 'IHS, pcs':
            # IHS市场销量
            values = row[2:].tolist()
            for i, val in enumerate(values):
                if i < len(weeks) and pd.notna(val):
                    records.append({
                        'Year': years[i] if i < len(years) else 2026,
                        'Month': 1,
                        'Week': weeks[i],
                        'BU Category': current_category if current_category else 'MDA',
                        'Brand': 'IHS Market',
                        'Model': current_model if current_model else current_category,
                        'Indicator': 'IHS_Market_Qty',
                        'Value': float(val)
                    })
        
        elif indicator == 'IHS, ₽':
            # IHS市场销售额
            values = row[2:].tolist()
            for i, val in enumerate(values):
                if i < len(weeks) and pd.notna(val):
                    records.append({
                        'Year': years[i] if i < len(years) else 2026,
                        'Month': 1,
                        'Week': weeks[i],
                        'BU Category': current_category if current_category else 'MDA',
                        'Brand': 'IHS Market',
                        'Model': current_model if current_model else current_category,
                        'Indicator': 'IHS_Market_Amount',
                        'Value': float(val)
                    })
        
        elif indicator == 'Midea Stock, pcs':
            # 美的库存
            values = row[2:].tolist()
            for i, val in enumerate(values):
                if i < len(weeks) and pd.notna(val):
                    records.append({
                        'Year': years[i] if i < len(years) else 2026,
                        'Month': 1,
                        'Week': weeks[i],
                        'BU Category': current_category if current_category else 'MDA',
                        'Brand': 'Midea',
                        'Model': current_model if current_model else current_category,
                        'Indicator': 'Midea_Stock_Qty',
                        'Value': float(val)
                    })
        
        elif indicator == 'API':
            # API价格指数
            values = row[2:].tolist()
            for i, val in enumerate(values):
                if i < len(weeks) and pd.notna(val):
                    records.append({
                        'Year': years[i] if i < len(years) else 2026,
                        'Month': 1,
                        'Week': weeks[i],
                        'BU Category': current_category if current_category else 'MDA',
                        'Brand': 'Midea',
                        'Model': current_model if current_model else current_category,
                        'Indicator': 'API',
                        'Value': float(val)
                    })
    
    print(f"解析完成，共 {len(records)} 条记录")
    
    # 转换为Dashboard需要的格式
    # 按周次、品类、型号分组
    grouped = {}
    for rec in records:
        key = (rec['Year'], rec['Week'], rec['BU Category'], rec['Model'])
        if key not in grouped:
            grouped[key] = {
                'Year': rec['Year'],
                'Month': rec['Month'],
                'Week': rec['Week'],
                'BU Category': rec['BU Category'],
                'Brand': rec['Brand'],
                'Model': rec['Model'],
                'Sell-out Fact Qty': 0,
                'Sell-out Amount (RUB)': 0,
                'RBT_Total_Qty': 0,
                'RBT_Total_Amount': 0,
                'IHS_Market_Qty': 0,
                'IHS_Market_Amount': 0,
                'Closing Stock Qty': 0,
                'API': 0
            }
        
        indicator = rec['Indicator']
        value = rec['Value']
        
        if indicator == 'Midea_Sellout_Qty':
            grouped[key]['Sell-out Fact Qty'] = value
        elif indicator == 'Midea_Sellout_Amount':
            grouped[key]['Sell-out Amount (RUB)'] = value
        elif indicator == 'RBT_Total_Qty':
            grouped[key]['RBT_Total_Qty'] = value
        elif indicator == 'RBT_Total_Amount':
            grouped[key]['RBT_Total_Amount'] = value
        elif indicator == 'IHS_Market_Qty':
            grouped[key]['IHS_Market_Qty'] = value
        elif indicator == 'IHS_Market_Amount':
            grouped[key]['IHS_Market_Amount'] = value
        elif indicator == 'Midea_Stock_Qty':
            grouped[key]['Closing Stock Qty'] = value
        elif indicator == 'API':
            grouped[key]['API'] = value
    
    result = list(grouped.values())
    
    # 计算月份（根据周次估算）
    for rec in result:
        week_str = rec['Week']
        if week_str.startswith('W'):
            week_num = int(week_str[1:])
            # 简单估算：每4周为一个月
            rec['Month'] = min(12, max(1, (week_num - 1) // 4 + 1))
    
    print(f"转换完成，共 {len(result)} 条记录")
    
    # 打印示例数据
    if result:
        print("\n示例数据（前3条）:")
        for i, rec in enumerate(result[:3]):
            print(f"{i+1}. {rec['Week']} - {rec['Model']}")
            print(f"   美的销量: {rec['Sell-out Fact Qty']:.0f}")
            print(f"   RBT销量: {rec['RBT_Total_Qty']:.0f}")
            print(f"   美的金额: {rec['Sell-out Amount (RUB)']:.0f}")
            print(f"   RBT金额: {rec['RBT_Total_Amount']:.0f}")
            print(f"   美的库存: {rec['Closing Stock Qty']:.0f}")
            print()
    
    return result

if __name__ == '__main__':
    file_path = 'rbt_data_w31.xlsx'
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    
    result = parse_rbt_excel(file_path)
    
    # 保存为JSON
    output_file = file_path.replace('.xlsx', '_parsed.json')
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    print(f"已保存到: {output_file}")
