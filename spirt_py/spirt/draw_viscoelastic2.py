'''
@Description: 
@Author: QiLan Gao
@Date: 2025-04-12 16:25:23
@LastEditTime: 2025-04-16 11:05:34
@LastEditors: QiLan Gao
'''

from scipy.interpolate import UnivariateSpline
import pandas as pd
import matplotlib.pyplot as plt
import os
import numpy as np
from matplotlib.ticker import MultipleLocator, AutoMinorLocator

def plot_draw(ax,newx,newy,spl,y_lable,x_lable="Time",fontsize = 16,linewidth = 3.5,marker_size = 0):
    # 原始数据
    # ax.plot(x, df['maxwell'], label='maxwell (YS)', color='#ff7979', linestyle='--', linewidth=linewidth, alpha=0.5)
    # ax.plot(x, df['Kelvin'], label='Kelvin (YS)', color='#487eb0', linestyle='-', linewidth=linewidth, alpha=0.5)
    # ax.plot(x, df['Burgers'], label='Burgers (YS)', color='#fda7df', linestyle='-.', linewidth=linewidth, alpha=0.5)

    # ax.plot(x_smooth, spl_maxwell(x_smooth), label='maxwell', color='#0070b8', linestyle='-',linewidth=linewidth)
    # ax.plot(x_smooth, spl_kelvin(x_smooth), label='Kelvin', color='#fbb01a', linestyle=':',linewidth=linewidth)
    # ax.plot(x_smooth, spl_burgers(x_smooth), label='Burgers', color='#d40d8c', linestyle='-.',linewidth=linewidth)
    # 平滑后数据
    ax.plot(newx, newy, label=y_lable, color='black', linestyle='-',marker='o',linewidth=linewidth,markersize=marker_size)
    # ax2.plot(new_x, new_y_stress, label='Stress', color='black', linestyle='-',marker='*',linewidth=linewidth,markersize=marker_size)


    # 获取第一个点的 X 和 Y 坐标
    x_t0 = newx[0]
    y_t0 = spl(x_t0)
    # y_t0_strain = spl_strain(x_t0)

    # 绘制垂直于 X 轴的线，Y 坐标截止到曲线第一个点
    # ax2.vlines(x=x_t0, ymin=0, ymax=y_t0_stress, color='black', linestyle='-', linewidth=linewidth)
    ax.vlines(x=x_t0, ymin=0, ymax=y_t0, color='black', linestyle='-', linewidth=linewidth)

    # 添加标注 t₀
    ax.text(x_t0, -1.5, r'$t_0$', fontsize=fontsize+8, ha='center', va='top', color='red', fontweight='bold')
    # ax2.text(x_t0, -1.5, r'$t_0$', fontsize=fontsize+5, ha='center', va='top', color='red')

    # # 取消右侧和上侧的外框线
    ax.spines['right'].set_visible(False)
    ax.spines['top'].set_visible(False)

    # 设置 X 和 Y 轴范围
    ax.set_xlim(0, 88)
    ax.set_ylim(0, 80)

    # X 轴
    ax.xaxis.set_major_locator(MultipleLocator(8))  # 大刻度间隔
    ax.xaxis.set_minor_locator(AutoMinorLocator(5))   # 小刻度间隔（每个大刻度分为 5 份）
    # Y 轴
    ax.yaxis.set_major_locator(MultipleLocator(8))  # 大刻度间隔
    ax.yaxis.set_minor_locator(AutoMinorLocator(5))  # 小刻度间隔（每个大刻度分为 5 份）

    # # 设置刻度线长度
    # ax.tick_params(axis='both', which='major', length=8,width=1)  # 大刻度线长度
    ax.tick_params(axis='both', which='minor', length=4,width=1)   # 小刻度线长度
    # 设置刻度线长度和方向（同时显示在内侧和外侧）
    ax.tick_params(axis='both', which='major', length=12, width=1, direction='inout')  # 大刻度线
    # ax.tick_params(axis='both', which='minor', length=8, width=1, direction='inout')  # 小刻度线
    # 启用上边和右边的刻度线
    # ax.tick_params(axis='x', which='both', top=True)  # 启用顶部刻度线
    # ax.tick_params(axis='y', which='both', right=True)  # 启用右侧刻度线

    # 隐藏 X 和 Y 轴的标注
    ax.set_xticklabels([])
    ax.set_yticklabels([])

    ax.set_xlabel(x_lable, fontsize=fontsize+2)  # 设置 X 轴标签
    ax.set_ylabel(y_lable, fontsize=fontsize+2)  # 设置 Y 轴标签
    # ax.set_ylabel('strain', fontsize=fontsize+2)  # 设置 Y 轴标签
    # 添加网格线
    # ax.grid(True, which='major', linestyle='--', linewidth=0.5)  # 大刻度网格
    # ax.grid(True, which='minor', linestyle=':', linewidth=0.5)  # 小刻度网格
    # 图 3 描述了每个模型的蠕变响应
    # ax.set_title(title, fontsize=fontsize+4, pad=10)  # 设置标题
    # # 添加图例
    # ax.legend(fontsize=fontsize)
    return ax


def plot_draw_creep(ax,newx,newy,spl,y_lable,x_lable="Time",fontsize = 16,linewidth = 3.5,marker_size = 0,index=0):
    # 原始数据
    # ax.plot(x, df['maxwell'], label='maxwell (YS)', color='#ff7979', linestyle='--', linewidth=linewidth, alpha=0.5)
    # ax.plot(x, df['Kelvin'], label='Kelvin (YS)', color='#487eb0', linestyle='-', linewidth=linewidth, alpha=0.5)
    # ax.plot(x, df['Burgers'], label='Burgers (YS)', color='#fda7df', linestyle='-.', linewidth=linewidth, alpha=0.5)

    # ax.plot(x_smooth, spl_maxwell(x_smooth), label='maxwell', color='#0070b8', linestyle='-',linewidth=linewidth)
    # ax.plot(x_smooth, spl_kelvin(x_smooth), label='Kelvin', color='#fbb01a', linestyle=':',linewidth=linewidth)
    # ax.plot(x_smooth, spl_burgers(x_smooth), label='Burgers', color='#d40d8c', linestyle='-.',linewidth=linewidth)
    # 平滑后数据
    ax.plot(newx, newy, label=y_lable, color='black', linestyle='-',marker='o',linewidth=linewidth,markersize=marker_size)
    # ax2.plot(new_x, new_y_stress, label='Stress', color='black', linestyle='-',marker='*',linewidth=linewidth,markersize=marker_size)


    # 获取第一个点的 X 和 Y 坐标
    x_t0 = newx[0]
    y_t0 = spl(x_t0)
    x_t_1 = newx[-1]
    y_t_1 = spl(x_t_1)
    # y_t0_strain = spl_strain(x_t0)
    # 添加标注 y₀
    if y_lable=="Strain":
        if index==0:
            ax.vlines(x=x_t0, ymin=0, ymax=y_t0, color='black', linestyle='-', linewidth=linewidth)
            ax.vlines(x=x_t_1, ymin=0, ymax=y_t_1, color='black', linestyle='--', linewidth=linewidth-2)
            ax.hlines(y=y_t0, xmin=0, xmax=x_t0, color='black', linestyle='--', linewidth=linewidth-2)

            ax.text(-3, y_t0, r'$ε_0$', fontsize=fontsize+8, ha='right', va='center', color='red', fontweight='bold')
            ax.text(x_t0, -1.5, r'$t_0$', fontsize=fontsize+8, ha='center', va='top', color='red', fontweight='bold')
            ax.text(x_t_1, -1.5, r'$t_1$', fontsize=fontsize+8, ha='center', va='top', color='red', fontweight='bold')
        if index==1:            
            pass
    elif  y_lable=="Stress":
        ax.text(-3, y_t0-2, r'$σ_0$', fontsize=fontsize+8, ha='right', va='center', color='red', fontweight='bold')
                # ax2.vlines(x=x_t0, ymin=0, ymax=y_t0_stress, color='black', linestyle='-', linewidth=linewidth)
        ax.vlines(x=x_t0, ymin=0, ymax=y_t0, color='black', linestyle='-', linewidth=linewidth)
        ax.vlines(x=x_t_1, ymin=0, ymax=y_t_1, color='black', linestyle='-', linewidth=linewidth)
        # 绘制垂直于 Y 轴的线，X 坐标截止到曲线第一个点
        ax.hlines(y=y_t0, xmin=0, xmax=x_t0, color='black', linestyle='--', linewidth=linewidth-2)
        # 添加标注 t₀
        ax.text(x_t0, -1.5, r'$t_0$', fontsize=fontsize+8, ha='center', va='top', color='red', fontweight='bold')
        ax.text(x_t_1, -1.5, r'$t_1$', fontsize=fontsize+8, ha='center', va='top', color='red', fontweight='bold')
    # ax2.text(x_t0, -1.5, r'$t_0$', fontsize=fontsize+5, ha='center', va='top', color='red')

    # # 取消右侧和上侧的外框线
    ax.spines['right'].set_visible(False)
    ax.spines['top'].set_visible(False)

    # 设置 X 和 Y 轴范围
    ax.set_xlim(0, 88)
    ax.set_ylim(0, 50)

    # X 轴
    ax.xaxis.set_major_locator(MultipleLocator(8))  # 大刻度间隔
    ax.xaxis.set_minor_locator(AutoMinorLocator(5))   # 小刻度间隔（每个大刻度分为 5 份）
    # Y 轴
    ax.yaxis.set_major_locator(MultipleLocator(5))  # 大刻度间隔
    ax.yaxis.set_minor_locator(AutoMinorLocator(5))  # 小刻度间隔（每个大刻度分为 5 份）

    # # 设置刻度线长度
    # ax.tick_params(axis='both', which='major', length=8,width=1)  # 大刻度线长度
    ax.tick_params(axis='both', which='minor', length=4,width=1)   # 小刻度线长度
    # 设置刻度线长度和方向（同时显示在内侧和外侧）
    ax.tick_params(axis='both', which='major', length=12, width=1, direction='inout')  # 大刻度线
    # ax.tick_params(axis='both', which='minor', length=8, width=1, direction='inout')  # 小刻度线
    # 启用上边和右边的刻度线
    # ax.tick_params(axis='x', which='both', top=True)  # 启用顶部刻度线
    # ax.tick_params(axis='y', which='both', right=True)  # 启用右侧刻度线

    # 隐藏 X 和 Y 轴的标注
    ax.set_xticklabels([])
    ax.set_yticklabels([])

    ax.set_xlabel(x_lable, fontsize=fontsize+2)  # 设置 X 轴标签
    ax.set_ylabel(y_lable, fontsize=fontsize+2)  # 设置 Y 轴标签
    # ax.set_ylabel('strain', fontsize=fontsize+2)  # 设置 Y 轴标签
    # 添加网格线
    # ax.grid(True, which='major', linestyle='--', linewidth=0.5)  # 大刻度网格
    # ax.grid(True, which='minor', linestyle=':', linewidth=0.5)  # 小刻度网格
    # 图 3 描述了每个模型的蠕变响应
    # ax.set_title(title, fontsize=fontsize+4, pad=10)  # 设置标题
    # # 添加图例
    # ax.legend(fontsize=fontsize)
    return ax
# 设置字体
plt.rcParams['mathtext.fontset'] = 'custom'
plt.rcParams['mathtext.rm'] = 'Times New Roman'
plt.rcParams['font.sans-serif'] = ['Times New Roman']
plt.rcParams['axes.unicode_minus'] = False

fontsize = 24
linewidth = 3.5
marker_size = 0

# 自动获取数据文件路径
current_dir = os.path.dirname(__file__)
# file_path = r"数据汇总\粘弹性理论\应力松弛.csv"
file_path = r"数据汇总\粘弹性理论\蠕变.csv"
file_path2 = r"数据汇总\粘弹性理论\蠕变2.csv"
out_path = r"C:\Users\OMEN\Desktop\搬砖2.0\小论文一\插图\粘弹性理论\粘弹性理论图_蠕滑.png"
df = pd.read_csv(file_path)
df2 = pd.read_csv(file_path2)

# 创建平滑拟合
x = df['x']
x2 = df2['x']
# s 控制平滑程度
# 使用二次曲线拟合数据
coeff_stress = np.polyfit(x, df['stress'], 2)  # 应力的二次拟合系数
coeff_strain = np.polyfit(x, df['strain'], 2)  # 应变的二次拟合系数

coeff_stress2 = np.polyfit(x2, df2['stress'], 2)  # 应力的二次拟合系数
coeff_strain2 = np.polyfit(x2, df2['strain'], 2)  # 应变的二次拟合系数

# 创建二次拟合函数
poly_stress = np.poly1d(coeff_stress)
poly_strain = np.poly1d(coeff_strain)

poly_stress2 = np.poly1d(coeff_stress2)
poly_strain2 = np.poly1d(coeff_strain2)

# 生成更密集的 x 值用于平滑曲线
new_x = np.linspace(x.min(), x.max(), 100)  # 生成新的 x 数据点
new_y_stress = poly_stress(new_x)  # 计算 Curve1 的拟合 y 值
new_y_strain = poly_strain(new_x)  # 计算 Curve2 的拟合 y 值

new_x2 = np.linspace(x2.min(), x2.max(), 100)  # 生成新的 x 数据点
new_y_stress2 = poly_stress2(new_x2)  # 计算 Curve1 的拟合 y 值
new_y_strain2 = poly_strain2(new_x2)  # 计算 Curve2 的拟合 y 值

# 绘图
fig, (ax1,ax2) = plt.subplots(1,2,figsize=(20, 6))

# def plot_draw(ax,newx,newy,spl,title,y_lable,x_lable="Time",fontsize = 16,linewidth = 3.5,marker_size = 0):
# 应力松弛
#coeff_stress = np.polyfit(x, df['stress'], 3)  
# coeff_strain = np.polyfit(x, df['strain'], 3) 
# plot_draw(ax2,new_x,new_y_stress,poly_stress,y_lable="Stress",x_lable="Time",fontsize = fontsize,linewidth =linewidth,marker_size =marker_size)
# plot_draw(ax1,new_x,new_y_strain,poly_strain,y_lable="Strain",x_lable="Time",fontsize = fontsize,linewidth =linewidth,marker_size =marker_size)
# plt.text(-10, 90,"Stress Relaxation", fontsize=fontsize+4, ha='center', va='top', color='black', fontweight='bold')
# 蠕变
# coeff_stress = np.polyfit(x, df['stress'], 2)
# coeff_strain = np.polyfit(x, df['strain'], 2) 
plot_draw_creep(ax2,new_x,new_y_strain,poly_strain,y_lable="Strain",x_lable="Time",fontsize = fontsize,linewidth =linewidth,marker_size =marker_size)
plot_draw_creep(ax1,new_x,new_y_stress,poly_stress,y_lable="Stress",x_lable="Time",fontsize = fontsize,linewidth =linewidth,marker_size =marker_size)
plot_draw_creep(ax2,new_x2,new_y_strain2,poly_strain2,y_lable="Strain",x_lable="Time",fontsize = fontsize,linewidth =linewidth,marker_size =marker_size,index=1)
new_line_x=[new_x[-1],new_x2[0]]
new_line_y=[poly_strain(new_x[-1]),poly_strain2(new_x2[0])]
ax2.plot(new_line_x, new_line_y, color='black', linestyle='-',marker='o',linewidth=linewidth,markersize=marker_size)
plt.text(-10, 55,"Creep", fontsize=fontsize+4, ha='center', va='top', color='black', fontweight='bold')


# 保存图像
plt.savefig(out_path, dpi=900)
os.startfile(out_path)

pdf_out_path = r"C:\Users\OMEN\Desktop\搬砖2.0\小论文一\插图\粘弹性理论\粘弹性理论图_蠕滑.pdf"
plt.savefig(pdf_out_path, format='pdf', dpi=900)
print(f"矢量 PDF 文件已保存到: {pdf_out_path}")
# os.startfile(pdf_out_path)