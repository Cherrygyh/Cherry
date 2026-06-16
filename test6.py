# -*- coding: utf-8 -*-
import sys
import pandas as pd
import matplotlib.pyplot as plt

# ==========================================
# 解决Windows终端GBK编码导致的中文乱码问题
# ==========================================
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# ==========================================
# 1. 读取CSV数据集
# ==========================================
try:
    df = pd.read_csv('sp500.csv')
except FileNotFoundError:
    print("错误：未找到sp500.csv文件，请确认该文件与当前脚本在同一目录下。")
    sys.exit(1)
except Exception as e:
    print(f"读取CSV文件时发生错误：{e}")
    sys.exit(1)

# 检查必需的列是否存在
required_columns = {'Date', 'Close'}
if not required_columns.issubset(df.columns):
    missing = required_columns - set(df.columns)
    print(f"错误：CSV文件缺少必需的列：{missing}")
    sys.exit(1)

# 将Date列转换为datetime时间格式，明确指定format避免自动推断的不确定性
try:
    df['Date'] = pd.to_datetime(df['Date'], format='%Y/%m/%d')
except ValueError as e:
    print(f"日期解析失败：{e}")
    print("提示：请确认CSV文件中Date列的格式为 YYYY/MM/DD（例如：2016/1/4）")
    sys.exit(1)

# ==========================================
# 数据完整性验证
# ==========================================
if df['Date'].duplicated().any():
    print("警告：数据中存在重复日期，将保留第一条记录。")
    df = df.drop_duplicates(subset='Date', keep='first')

null_count = df['Close'].isnull().sum()
if null_count > 0:
    print(f"警告：Close列存在 {null_count} 个缺失值，将使用前向填充法填充。")
    df['Close'] = df['Close'].fillna(method='ffill')

# 按日期升序排序，确保折线图正确绘制
if not df['Date'].is_monotonic_increasing:
    print("提示：数据未按日期排序，正在按日期升序排列。")
    df = df.sort_values('Date').reset_index(drop=True)

# 提取2016年的数据并复制为一个新的DataFrame
df_2016 = df[df['Date'].dt.year == 2016].copy()

if df_2016.empty:
    print("错误：CSV文件中没有2016年的数据。")
    sys.exit(1)

# ==========================================
# 2. 分析2016年股票数据
# ==========================================
# （1）找出2016年最高收盘价及其出现的日期
max_close_idx = df_2016['Close'].idxmax()
max_close = df_2016.loc[max_close_idx, 'Close']
max_date = df_2016.loc[max_close_idx, 'Date'].strftime('%Y-%m-%d')

# （2）找出2016年最低收盘价及其出现的日期
min_close_idx = df_2016['Close'].idxmin()
min_close = df_2016.loc[min_close_idx, 'Close']
min_date = df_2016.loc[min_close_idx, 'Date'].strftime('%Y-%m-%d')

# （3）统计2016全年收盘价的均值、中位数、标准差
mean_close = df_2016['Close'].mean()
median_close = df_2016['Close'].median()
std_close = df_2016['Close'].std()

# 打印数据分析结果
print("========== 2016年 SP500 数据分析结果 ==========")
print(f"最高收盘价: {max_close:.2f} (出现日期: {max_date})")
print(f"最低收盘价: {min_close:.2f} (出现日期: {min_date})")
print(f"收盘价均值: {mean_close:.2f}")
print(f"收盘价中位数: {median_close:.2f}")
print(f"收盘价标准差: {std_close:.2f}")
print("===============================================")

# ==========================================
# 3. 使用Matplotlib完成数据可视化任务
# ==========================================
# 设置画布大小
plt.figure(figsize=(12, 6))

# 绘制2016年每日收盘价的折线图
plt.plot(df_2016['Date'], df_2016['Close'],
         label='Close Price', color='#1f77b4', linewidth=1.5)

# （1）标题：SP500 2016 Daily Close Price
plt.title('SP500 2016 Daily Close Price', fontsize=14, fontweight='bold')

# （2）X轴标签：Date
plt.xlabel('Date', fontsize=12)

# （3）Y轴标签：Close Price
plt.ylabel('Close Price', fontsize=12)

# （4）图例说明
plt.legend()

# （5）调整X轴日期显示密度（避免日期文字重叠）
plt.xticks(rotation=45)

# 使用 tight_layout() 自动调整子图参数，使之填充整个图像区域，防止X轴标签被截断
plt.tight_layout()

# 显示图表
plt.show()
