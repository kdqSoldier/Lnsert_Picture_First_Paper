# -*- coding: utf-8 -*-
'''
@Description: 使用多项式拟合后，绘制原始数据蓝色点和红色拟合曲线
@Author: QiLan Gao
@Date: 2025-02-17 18:19:11
@LastEditTime: 2025-04-18 20:20:37
@LastEditors: QiLan Gao
'''
import numpy as np
import matplotlib.pyplot as plt
import os
import matplotlib.ticker as ticker

# 配置中文字体（Windows 环境）
# 配置中文字体（Windows 环境），将字体设置为宋体
plt.rcParams['mathtext.fontset'] = 'custom'
plt.rcParams['mathtext.rm'] = 'Times New Roman'
plt.rcParams['font.sans-serif'] = ['Times New Roman']
plt.rcParams['axes.unicode_minus'] = False
# plt.rcParams['font.weight'] = 'bold'
# plt.rcParams['axes.titleweight'] = 'bold'
fontsize=18
# 读取数据（假设数据按逗号分隔）
data = np.loadtxt("spirt_py\output_result\out_poumian_point.txt", delimiter=",")
output_file="粘弹性模型速率差值图2.0.png"
x = data[:, 0]   # 第一列
y = data[:, 3]   # 第四列

# 多项式拟合，degree=10 可根据需要调整拟合程度
coeffs = np.polyfit(x, y, deg=15)
poly_func = np.poly1d(coeffs)

# 构造拟合曲线的横坐标（100个点保证曲线平滑）
x_fit = np.linspace(np.min(x), np.max(x), 100)
y_fit = poly_func(x_fit)

fig,ax=plt.subplots(1, 1, figsize=(10,6))  

ax.plot(x, y, 'bo', markersize=2.5, label="Velocity Difference" )           # 蓝色圆点，点大小调小
ax.plot(x_fit, y_fit, 'r-', linewidth=3, label="Velocity Fitting curve")  # 红色拟合曲线，并调整曲线宽度
ax.set_xlabel("Simulation Time(year)",fontsize=fontsize+1)
ax.set_ylabel("Velocity Difference(mm/yr)",fontsize=fontsize+1)
ax.set_title("SA",fontsize=fontsize+4)
ax.tick_params(axis='both', labelsize=fontsize)
# ax.grid(True)
ax.grid(True, which='major', linestyle='--')
ax.set_xlim(-100, 2100)
xticks = np.arange(-0, 2000+200, 200)
ax.set_xticks(xticks)
ax.set_ylim(-0.0001, 0.0013)
ticks = np.linspace(-0.0000, 0.0013, 15)
ax.set_yticks(ticks)
# 将实际值乘以1e3后显示，如 0.0001->0.1, 0.0012->1.2
ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, pos: f"{x*1e3:.1f}"))

plt.legend(fontsize=fontsize)

plt.draw()  # 绘图后确保所有文本对象已创建
# 在 Y 轴顶部添加 "×10^3" 注释，坐标为轴坐标（注意可根据需要调整位置）
ax.text(-0.01, 1.0, r"$\times10^{-3}$", transform=ax.transAxes, 
        ha='left', va='bottom', fontsize=fontsize)

# 保存图片，设置 dpi=300 代表300 PPI
plt.savefig(output_file, dpi=300)
os.startfile(output_file)