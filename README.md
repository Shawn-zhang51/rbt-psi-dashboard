# RBT PSI Dashboard 使用指南

## 📦 文件清单

```
小龙虾/
├── rbt_psi_dashboard.html          # Dashboard主程序 (v3.4)
├── rbt_data_converter.py           # 独立数据转换工具
├── rbt_data_w31.xlsx               # 示例数据文件
└── README.md                        # 本说明文档
```

## 🚀 快速开始

### 方法一：使用独立转换工具（推荐）

**适用场景：** 处理RBT原始Excel报告（复杂格式）

```bash
# 1. 将RBT Excel文件放到小龙虾文件夹
# 2. 运行转换脚本
python rbt_data_converter.py rbt_data_w31.xlsx

# 3. 打开Dashboard查看
start rbt_psi_dashboard.html
```

**优势：**
- ✅ 自动识别复杂Excel格式（合并单元格、多层表头）
- ✅ 智能映射列名
- ✅ 自动提取周次信息
- ✅ 处理时间：3-5秒

### 方法二：Dashboard直接上传

**适用场景：** 标准格式Excel或简单数据

1. 打开 `rbt_psi_dashboard.html`
2. 点击右上角"上传Excel"按钮
3. 选择Excel文件
4. Dashboard会自动检测格式并转换

**支持的格式：**
- ✅ 标准格式（第一行为表头）
- ✅ RBT报告格式（自动检测表头位置）
- ✅ 带合并单元格的复杂格式

## 📊 Excel格式说明

### 标准格式（推荐）

| Year | Month | Week | BU Category | Brand | Model | Sell-out Fact Qty | Closing Stock Qty |
|------|-------|------|-------------|-------|-------|-------------------|-------------------|
| 2026 | 12    | W50  | MDA         | MIDEA | REF   | 515               | 5026              |
| 2026 | 12    | W50  | MDA         | MIDEA | LAD   | 602               | 4908              |

### RBT报告格式（自动识别）

Dashboard和转换工具都能自动识别以下特征：
- 表头不在第一行（自动搜索前20行）
- 包含关键词：SELL-OUT, STOCK, WOI, WEEK
- 子表头：PCS, AMT
- 周次信息：W50, W51等

## 🔄 数据更新流程

### 每周更新步骤

1. **获取新数据**
   - 从RBT获取最新Excel报告
   - 保存到小龙虾文件夹

2. **转换数据**
   ```bash
   python rbt_data_converter.py [新文件名].xlsx
   ```

3. **查看Dashboard**
   - 打开 `rbt_psi_dashboard.html`
   - 按 `Ctrl+F5` 强制刷新（清除缓存）

4. **验证数据**
   - 检查数据更新时间
   - 确认周次正确
   - 查看KPI指标

## 🎯 功能特性

### Dashboard核心功能

- ✅ **多维度筛选**：业务单元、产品品类、品牌、周次
- ✅ **KPI指标**：Sell-in、Sell-out、Amount、Stock、WOI
- ✅ **可视化图表**：月度趋势、柱状图、折线图
- ✅ **数据表格**：详细数据展示、排序
- ✅ **货币切换**：RUB/USD实时转换
- ✅ **动态汇率**：可自定义汇率（默认90）
- ✅ **数据持久化**：localStorage自动保存
- ✅ **版本管理**：追踪最近5次数据更新
- ✅ **智能上传**：自动识别复杂Excel格式

### v3.4 新增功能

- 🆕 **智能Excel解析**：自动识别RBT报告格式
- 🆕 **独立转换工具**：命令行快速处理
- 🆕 **加载状态提示**：上传时显示进度
- 🆕 **筛选器搜索**：品类下拉框支持搜索
- 🆕 **图表交互增强**：双击重置月份筛选
- 🆕 **数据版本管理**：显示更新历史记录

## 🛠️ 故障排查

### 问题1：上传Excel失败

**症状：** 提示"文件格式不支持"

**解决：**
```bash
# 使用独立转换工具处理
python rbt_data_converter.py [文件名].xlsx
```

### 问题2：数据不更新

**症状：** Dashboard显示旧数据

**解决：**
1. 按 `Ctrl+F5` 强制刷新浏览器
2. 检查转换脚本是否成功运行
3. 清除浏览器缓存

### 问题3：Python环境问题

**症状：** `python` 命令无法执行

**解决：**
```bash
# 使用完整路径
C:\Users\zhangxy51\AppData\Roaming\mx\hermes-home\zhangxy51\.hermes\python-envs\default\Scripts\python.exe rbt_data_converter.py [文件名].xlsx
```

### 问题4：openpyxl未安装

**症状：** `ModuleNotFoundError: No module named 'openpyxl'`

**解决：**
```bash
pip install openpyxl
```

## 📈 性能对比

| 方法 | 处理时间 | 适用场景 | 复杂度 |
|------|---------|---------|--------|
| 独立转换工具 | 3-5秒 | RBT原始报告 | 低 |
| Dashboard上传 | 5-10秒 | 标准格式Excel | 低 |
| 手动处理（旧方法） | 10-15分钟 | 复杂格式 | 高 |

## 💡 最佳实践

1. **定期备份**：保留历史Excel文件
2. **命名规范**：使用 `rbt_data_w[周次].xlsx` 格式
3. **验证数据**：上传后检查KPI是否合理
4. **清理缓存**：定期清除浏览器localStorage
5. **更新汇率**：根据实际汇率调整FX_RATE

## 📞 技术支持

如有问题，请检查：
1. Python环境是否正常
2. openpyxl库是否安装
3. Excel文件是否损坏
4. 浏览器是否支持ES6语法

---

**最后更新：** 2026-12-22  
**版本：** v3.4  
**维护者：** 小美-智能终端数字人
