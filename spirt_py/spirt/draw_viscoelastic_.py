'''
@Description: 
@Author: QiLan Gao
@Date: 2025-04-12 16:25:23
@LastEditTime: 2025-04-13 20:21:30
@LastEditors: QiLan Gao
'''

from scipy.interpolate import UnivariateSpline
import pandas as pd
import matplotlib.pyplot as plt
import os
import numpy as np
from matplotlib.ticker import MultipleLocator, AutoMinorLocator

# 设置字体
plt.rcParams['mathtext.fontset'] = 'custom'
plt.rcParams['mathtext.rm'] = 'Times New Roman'
plt.rcParams['font.sans-serif'] = ['Times New Roman']
plt.rcParams['axes.unicode_minus'] = False

fontsize = 16
linewidth = 3
marker_size = 8.5

# 自动获取数据文件路径
current_dir = os.path.dirname(__file__)
file_path = r"数据汇总\粘弹性理论\粘弹性理论图数据.csv"
out_path = r"C:\Users\OMEN\Desktop\搬砖2.0\小论文一\插图\粘弹性理论\粘弹性理论图_pt.png"
df = pd.read_csv(file_path)

# 创建平滑拟合
x = df['x']
# s 控制平滑程度
spl_maxwell = UnivariateSpline(x, df['maxwell'], s=2) 
spl_kelvin = UnivariateSpline(x, df['Kelvin'], s=2)
spl_burgers = UnivariateSpline(x, df['Burgers'], s=2)

# 生成更密集的 x 值用于平滑曲线
x_smooth = np.linspace(x.min(), x.max(), 20)

# 绘图
fig, ax = plt.subplots(figsize=(10, 6))

# 原始数据
# ax.plot(x, df['maxwell'], label='maxwell (YS)', color='#ff7979', linestyle='--', linewidth=linewidth, alpha=0.5)
# ax.plot(x, df['Kelvin'], label='Kelvin (YS)', color='#487eb0', linestyle='-', linewidth=linewidth, alpha=0.5)
# ax.plot(x, df['Burgers'], label='Burgers (YS)', color='#fda7df', linestyle='-.', linewidth=linewidth, alpha=0.5)

# ax.plot(x_smooth, spl_maxwell(x_smooth), label='maxwell', color='#0070b8', linestyle='-',linewidth=linewidth)
# ax.plot(x_smooth, spl_kelvin(x_smooth), label='Kelvin', color='#fbb01a', linestyle=':',linewidth=linewidth)
# ax.plot(x_smooth, spl_burgers(x_smooth), label='Burgers', color='#d40d8c', linestyle='-.',linewidth=linewidth)
# 平滑后数据
ax.plot(x_smooth, spl_burgers(x_smooth), label='Burgers', color='#d40d8c', linestyle='-',marker='*',linewidth=linewidth,markersize=marker_size+4)
ax.plot(x_smooth, spl_maxwell(x_smooth), label='Maxwell', color='#fbb01a', linestyle='-',marker='o',linewidth=linewidth,markersize=marker_size)
ax.plot(x_smooth, spl_kelvin(x_smooth), label='Kelvin', color='#0070b8', linestyle='-',marker='D',linewidth=linewidth,markersize=marker_size)



# # 取消右侧和上侧的外框线
# ax.spines['right'].set_visible(False)
# ax.spines['top'].set_visible(False)

# 设置 X 和 Y 轴范围
ax.set_xlim(0, 1000)
ax.set_ylim(0, 110)

# 设置大刻度和小刻度
from matplotlib.ticker import MultipleLocator, AutoMinorLocator

# X 轴
ax.xaxis.set_major_locator(MultipleLocator(100))  # 大刻度间隔
ax.xaxis.set_minor_locator(AutoMinorLocator(5))   # 小刻度间隔（每个大刻度分为 5 份）
# Y 轴
ax.yaxis.set_major_locator(MultipleLocator(10))  # 大刻度间隔
ax.yaxis.set_minor_locator(AutoMinorLocator(5))  # 小刻度间隔（每个大刻度分为 5 份）

# 设置刻度线长度
ax.tick_params(axis='both', which='major', length=8,width=1)  # 大刻度线长度
ax.tick_params(axis='both', which='minor', length=4,width=1)   # 小刻度线长度
# 启用上边和右边的刻度线
# ax.tick_params(axis='x', which='both', top=True)  # 启用顶部刻度线
ax.tick_params(axis='y', which='both', right=True)  # 启用右侧刻度线

# 隐藏 X 和 Y 轴的标注
ax.set_xticklabels([])
ax.set_yticklabels([])

ax.set_xlabel('Time', fontsize=fontsize+2)  # 设置 X 轴标签
ax.set_ylabel('Displacement', fontsize=fontsize+2)  # 设置 Y 轴标签
# 添加网格线
ax.grid(True, which='major', linestyle='--', linewidth=0.7)  # 大刻度网格
# ax.grid(True, which='minor', linestyle=':', linewidth=0.5)  # 小刻度网格
# 图 3 描述了每个模型的蠕变响应
ax.set_title('Model Creep Response', fontsize=fontsize+4, pad=10)  # 设置标题
# # 添加图例
ax.legend(fontsize=fontsize)

# 保存图像
plt.savefig(out_path, dpi=900)
os.startfile(out_path)

pdf_out_path = r"C:\Users\OMEN\Desktop\搬砖2.0\小论文一\插图\粘弹性理论\粘弹性理论图_pt.pdf"
plt.savefig(pdf_out_path, format='pdf', dpi=900)
print(f"矢量 PDF 文件已保存到: {pdf_out_path}")
os.startfile(pdf_out_path)