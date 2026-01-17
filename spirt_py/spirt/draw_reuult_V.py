'''
@Description: 根据评价值绘制热力图，数据使用计算好的评价数据
@Author: QiLan Gao
@Date: 2024-11-21 17:10:21
@LastEditTime: 2025-02-19 22:18:08
@LastEditors: QiLan Gao
'''
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import griddata

# files = {'Upper Mantle Viscosity ( Horizontal )':r"pygmt_draw\UpperMantle_chi_Horizontal.txt",
#          'Upper Mantle Viscosity ( vertical )':r"pygmt_draw\UpperMantle_Chi_vertical.txt",
#          'Upper Mantle Viscosity ( Horizontal and Velocity )':r"pygmt_draw\UpperMantle_chi_All_Velocity.txt",
#          'Lower Crust Viscosity ( Horizontal )':r"pygmt_draw\LowerCrust_chi_Horizontal.txt",
#          'Lower Crust Viscosity ( vertical  )':r"pygmt_draw\LowerCrust_Chi_vertical.txt",
#          'Lower Crust Viscosity ( Horizontal and Velocity )':r"pygmt_draw\LowerCrust_chi_All_Velocity.txt",
#         } 
files = {
         'Lower Crust Viscosity ( Horizontal )':r"pygmt_draw\LowerCrust_chi_Horizontal.txt",
         'Lower Crust Viscosity ( vertical  )':r"pygmt_draw\LowerCrust_Chi_vertical.txt",
         'Lower Crust Viscosity ( Horizontal and Velocity )':r"pygmt_draw\LowerCrust_chi_All_Velocity.txt",
        } 
figures = []

for title, filepath in files.items():

    data = pd.read_csv(filepath, sep='\t', header=None, names=['tibetan', 'ordos', 'value'])
    # # print(plt.colormaps())
    # data = pd.read_csv('pygmt_draw\chi_All_vertical.txt', sep='\t', header=None, names=['X', 'Y', 'DATA'])


    tibetan = data['tibetan']
    ordos = data['ordos']
    value = data['value']


    tibetan_log = np.log10(tibetan)
    ordos_log = np.log10(ordos)

    grid_tibetan, grid_ordos = np.mgrid[min(tibetan_log):max(tibetan_log):200j, min(ordos_log):max(ordos_log):200j]

    grid_z = griddata((tibetan_log, ordos_log), value, (grid_tibetan, grid_ordos), method='cubic')

    # 绘制热图
    fig, ax = plt.subplots(figsize=(10, 8))
    im = plt.imshow(
        grid_z.T,
        extent=(min(tibetan_log), max(tibetan_log), min(ordos_log), max(ordos_log)),
        origin='lower',
        cmap='seismic',
        aspect='auto'
    )
    cbar = plt.colorbar(im, ax=ax, label='ColorBar')
    cbar.ax.set_ylabel('ColorBar', fontsize=14,fontname='Times New Roman')

    # 设置刻度标注（每隔 1 标注刻度）
    x_ticks = np.arange(np.floor(min(tibetan_log)), np.ceil(max(tibetan_log)) + 1, 1)
    y_ticks = np.arange(np.floor(min(ordos_log)), np.ceil(max(ordos_log)) + 1, 1)
    plt.xticks(x_ticks)
    plt.yticks(y_ticks)

    ax.set_title(title, fontsize=16, fontweight='bold', fontname='Times New Roman')
    plt.xlabel('Tibetan (10e)',fontsize=14,fontname='Times New Roman')
    plt.ylabel('Ordos (10e)',fontsize=14,fontname='Times New Roman')

    # 可选：叠加原始散点
    # plt.scatter(X_log, Y_log, c=Z, cmap='viridis', edgecolor='black', s=50, label='Original Points')

    plt.legend()
    output_filename = f"{title.replace(' ', '_').replace('(', '').replace(')', '')}.png"
    output_fileout="pygmt_draw\\"+output_filename
    plt.savefig(output_fileout, dpi=300, bbox_inches='tight')  
    figures.append(fig)

plt.show()
