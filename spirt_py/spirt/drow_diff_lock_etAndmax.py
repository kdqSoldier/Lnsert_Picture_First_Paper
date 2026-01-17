'''
@Description: 
@Author: QiLan Gao
@Date: 2025-03-04 10:08:30
@LastEditTime: 2025-03-04 10:13:41
@LastEditors: QiLan Gao
'''
import os
import re
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.cm as cm

# 假设 get_excel_data 函数在 daw_poumian_only_h.py 中，此处直接导入
from daw_poumian_only_h import get_excel_data

# 设置字体为 Times New Roman（新罗马）
plt.rcParams['font.sans-serif'] = ['Times New Roman']
plt.rcParams['axes.unicode_minus'] = False
fontsize = 14

# 参数设置
reference_point = (634.3680165, 335.15026)
excel_filename = r"数据汇总\PoumianAndGorund_lock_maxwell\poumian_all_1921.xlsx"
output_excel_file = r"profile_interpolation_maxwell.xlsx"
# 此处取 get_model=2 和 range_data = [3]，以便生成 8 个图（0~7）
excel_filename_get_model = 2
excel_filename_range_data = [3]
excel_filename_range_data = excel_filename_range_data[::-1]  # 保持原代码的写法
excel_filename_data_lable = "lock "

# 读取 Maxwell 数据（返回的结构为列表[ [num_data, df_dict] ]）
# profile_Maxwell_data = get_excel_data(excel_filename, output_excel_file, reference_point, excel_filename_range_data, output_=False, get_model=excel_filename_get_model)
profile_Maxwell_data=get_excel_data(excel_filename,output_excel_file,reference_point,excel_filename_range_data,output_=False,get_model=excel_filename_get_model)
# profile_Maxwell_data[0][1] 是包含多个 sheet 的字典
data_dict = profile_Maxwell_data[0][1]

# 为了保证按照 0~7 的顺序（这里假设 sheet 名称中含数字且格式为 LockX_...）
# 提取 sheet 的数字，并排序后取前8个
def extract_index(sheet_name):
    m = re.findall(r'Lock(\d+)_\d+\.\d+_\d+\.\d+', sheet_name)
    return int(m[0]) if m else 0

sorted_keys = sorted(list(data_dict.keys()), key=extract_index)
if len(sorted_keys) < 8:
    print("数据不足8个sheet，无法生成2行4列的组合图")
    sys.exit()

# 分组：第一行 (0～3)；第二行 (4～7)
group1 = sorted_keys[:4]
group2 = sorted_keys[4:8]

# 新建 2行4列的子图，图像尺寸可根据需要调整
fig, axs = plt.subplots(2, 4, figsize=(16, 8))
axs = axs.flatten()  # 一维列表

# 绘图参数
x_col = 7
y_col = 10
line_width = 1.4
marker = "o"
markersize = 4

# 统一颜色方案：这里使用 coolwarm 色板，按组内索引取色
cmap = cm.coolwarm
colors = cmap(np.linspace(0, 1, 8))

# 针对每个选定的 sheet 绘图
for i, sheet_name in enumerate(group1 + group2):
    ax = axs[i]
    df = data_dict[sheet_name]
    # 取 sheet 中匹配 Lock 的数字作为标识
    m = re.findall(r'Lock(\d+)_\d+\.\d+_\d+\.\d+', sheet_name)
    label_text = f"Lock {int(float(m[0]))}" if m else sheet_name

    # 排序后取数据
    df_sorted = df.sort_values(by=df.columns[x_col])
    x_data = df_sorted.iloc[:, x_col]
    y_data = df_sorted.iloc[:, y_col]
    # 绘制曲线（使用线+圆点）
    ax.plot(x_data, y_data, linestyle='-', marker=marker, markersize=markersize,
            linewidth=line_width, color=colors[i], label=label_text)
    ax.set_xlabel("距离(km)", fontsize=fontsize)
    ax.set_ylabel("速率(mm/year)", fontsize=fontsize)
    ax.tick_params(labelsize=fontsize-2)
    ax.grid(True)
    ax.legend(fontsize=fontsize-2, loc='best')

# 调整整体布局
plt.tight_layout()
# 显示图像或保存为文件
plt.savefig("combined_plots.png", dpi=300)
plt.show()