'''
@                       _oo0oo_
@                      o8888888o
@                      88" . "88
@                      (| -_- |)
@                      0\  =  /0
@                    ___/`---'\___
@                  .' \\|     |// '.
@                 / \\|||  :  |||// \
@                / _||||| -:- |||||- \
@               |   | \\\  - /// |   |
@               | \_|  ''\---/''  |_/ |
@               \  .-\__  '-'  ___/-. /
@             ___'. .'  /--.--\  `. .'___
@          ."" '<  `.___\_<|>_/___.' >' "".
@         | | :  `- \`.;`\ _ /`;.`/ - ` : | |
@         \  \ `_.   \_ __\ /__ _/   .-` /  /
@     =====`-.____`.___ \_____/___.-`___.-'=====
@                       `=---='
@
@
@     ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
@
@Description: 两个数据剖面图- 默认弹性域非弹性对比
@Author: QiLan Gao
@Date: 2024-11-26 09:08:32
@LastEditTime: 2025-01-02 09:52:04
@LastEditors: QiLan Gao
'''
from openpyxl import Workbook
import pandas as pd
import numpy as np
import matplotlib.cm as cm
import matplotlib
import matplotlib.pyplot as plt
import sys
import re
import os
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.patches import Patch


'''
@description: 读取剖面
@Author: QiLan Gao
@Date: 2025-01-02 09:50:27
@return {list} coordinates 剖面数据
@param {string} filename 文件目录
'''
def read_profile_coordinates(filename):
    coordinates = []
    with open(filename, 'r') as f:
        for line in f:
            try:
                x, y = map(float, line.split())
                coordinates.append((x, y))
            except ValueError:
                continue
    return coordinates

'''
@description: 保存选择出的画图数据 get_excel_data()
@Author: QiLan Gao
@Date: 2025-01-02 09:52:53
@return {*}
@param {list} df_result_list_forward 数据[int,dist]
@param {string} output_excel_file 输出文件
@param {bool} output_  是否输出
'''
def write_preddata_excel(df_result_list_forward,output_excel_file,output_):
    # 如果 output_ 为 True，保存每个 sheet 到一个 Excel 文件
    if output_:
        with pd.ExcelWriter(output_excel_file) as writer:
            for sheet_name in df_result_list_forward.keys():
                df_result = df_result_list_forward[sheet_name]
                df_result.to_excel(writer, sheet_name=sheet_name, index=False, header=False)
                print(f"Sheet '{sheet_name}' processed and saved.")


'''
@description: 处理Excel数据 - 选择出需要时间的数据
@Author: QiLan Gao
@Date: 2025-01-02 11:43:39
@return {list} df_result_list_forward  选取的数据[int,dist]
@param {string} excel_filename pylith导出的Excel数据
@param {string} output_excel_file 输出文件名称
@param {list} reference_point 剖面数据
@param {list} index 提取Excel的数据信息  - get_model=1:[400,600,20]-【起,终,间隔】 get_model=other:[20]-【间隔】
@param {bool} output_  是否输出文件Excel
@param {int} get_model  index模式
'''
def get_excel_data(excel_filename,output_excel_file,reference_point,index_=[400,600,20],output_=False,get_model=1):
    # 字典
    # num_sheets = len(profile_Maxwell_data[0][1])    
    df_result_dict_reverse , df_result_dict_forward = {} , {}
    df_result_list_forward = []
    sheets = pd.read_excel(excel_filename, sheet_name=None,header=None)
    num_sheets = len(sheets)      
    sheet_names = list(sheets.keys())
    print(".")
    # 倒序每隔 10 个读取
    # start end step
    # selected_sheet_names = sheet_names[::-1][100:201:20]    
    index = index_
    if get_model==1:
        if len(index) == 3:
            index = [num_sheets-index[1],num_sheets-index[0],index[2]]
            if any(i < 0 for i in index):
                print("发现负值")
                exit()  # 退出程序
            selected_sheet_names = sheet_names[::-1][index[0]:index[1]:index[2]]
        else:
            selected_sheet_names = sheet_names[::-1][::index[0]]
    else:
        # index = [num_sheets-index[2],num_sheets-index[1],num_sheets-index[0]]
        selected_sheet_names = [sheet_names[i] for i in index]
    # 强制取第 0 1 
    print("...")
    for sheet_ in reversed(sheet_names[2:2]):
        if sheet_ not in selected_sheet_names:
            selected_sheet_names.append(sheet_)
    print(".....")
    for sheet_name in selected_sheet_names:        
        df = sheets[sheet_name]
        print(df.shape)
        df.iloc[:, 1] = df.iloc[:, 1]
        df.iloc[:, 2] = df.iloc[:, 2]
        distances = np.sqrt((df.iloc[:, 1] - reference_point[0])**2 + (df.iloc[:, 2] - reference_point[1])**2)
        sign = np.sign(df.iloc[:, 2] - reference_point[1])
        signed_distances = sign * distances
        square_sum = np.sqrt(df.iloc[:, 3]**2 + df.iloc[:, 4]**2)
        # 总速率
        df[len(df.columns)] = square_sum
        # 点距离断裂距离
        df[len(df.columns)] = round(signed_distances,2)
        # 断层走向角度 110°
        theta = 10+90 # 断层走向角度
        theta_rad = np.deg2rad(theta)  # 转换为弧度
        # 计算沿着断层走向的速率分量
        V_along_fault = df.iloc[:, 4] * np.cos(theta_rad) + df.iloc[:, 3] * np.sin(theta_rad)
        # 沿着断层走向的速率分量
        df[len(df.columns)] =V_along_fault
        gs_we = (df.iloc[:, 1]+11031.6659)/111.1951
        gs_sn = (df.iloc[:, 2]+2945.0435)/89.1357
        # 转换为经纬度
        df[len(df.columns)] =gs_we
        df[len(df.columns)] =gs_sn
        df_result_dict_reverse[sheet_name] = df
    print(".......")
    num_data = -1
    for sheet_name in reversed(df_result_dict_reverse.keys()):
        df_result = df_result_dict_reverse[sheet_name]
        df_result_dict_forward[sheet_name]=df_result
        # print(f"Sheet '{sheet_name}' reading")
        if num_data != len(df_result) and num_data != -1:
            sys.exit()
        else:
            num_data=len(df_result)        
    df_result_list_forward.append([num_data,df_result_dict_forward])       
    print(".........")
    write_preddata_excel(df_result_list_forward[0][1],output_excel_file,output_)

    return df_result_list_forward


'''
@description: 绘图
@Author: QiLan Gao
@Date: 2025-01-02 11:48:56
@return {*}
@param {*} ax 子图
@param {*} profile_data 绘图数据
@param {*} colors 颜色
@param {*} label_prefix  profile_data的标签
@param {*} ylabel y标签
@param {*} title  图名
@param {*} x_col  X 数据列
@param {*} y_col  y 数据列
@param {*} line_width 线宽
@param {*} color 颜色模式  color='default' - colorbar  color='red'
'''
def plot_profile_data(ax, profile_data, colors, label_prefix, ylabel, title, x_col=7, y_col=10, line_width=3.0, markersize=8,color='default',marker="",alpha=0.99,markeredgewidth=0.35):
    # markersize=6.8
    # if marker!="":
    #     linestyle=""
    # elif marker=="":
    #     linestyle="-"
    for idx, sheet_name in enumerate(profile_data.keys()):
        df = profile_data[sheet_name]
        # name= re.findall(r'\d+\.\d+', sheet_name)
        # name = re.findall(r'Lock(\d+)_\d+\.\d+_\d+\.\d+', sheet_name)
        name = re.findall(r'Lock(\d+)_\d+\.\d+_\d+\.\d+', sheet_name)
        # print(x_col)
        # df_sorted = df.sort_values(by=x_col)
        df_sorted = df.sort_values(by=df.columns[x_col])
        x_data = df_sorted.iloc[:, x_col]
        y_data = df_sorted.iloc[:, y_col]
        # if len(profile_data)!=1:
        #     # ax.plot(x_data, y_data, linestyle='-', linewidth=line_width, color=colors[idx] if color == 'default' else color, 
        #     #     label=f'{label_prefix} {idx+1}: {int(float(name[0]))} year')
        #     ax.plot(x_data, y_data, linestyle=linestyle,marker=marker,markersize=markersize, linewidth=line_width, color=colors[idx] if color == 'default' else color, 
        #         label=f'{label_prefix}{int(float(name[0]))}')
        # else:
        #     # ax.plot(x_data, y_data, linestyle='-', linewidth=line_width, color=colors[idx] if color == 'default' else color, 
        #     #     label=f'{label_prefix} : {int(float(name[0]))} year')
        #     ax.plot(x_data, y_data, linestyle=linestyle,marker=marker,markersize=markersize, linewidth=line_width, color=colors[idx] if color == 'default' else color, 
        #         label=f'{label_prefix}{int(float(name[0]))}')
        if len(profile_data) != 1:
            ax.plot(x_data, y_data, marker=marker, markersize=markersize, linewidth=line_width,
                color=colors[idx] if color == 'default' else color, markeredgecolor='black', markeredgewidth=markeredgewidth,
                label=f'{label_prefix}{int(float(name[0]))}',alpha=alpha)
        else:
            ax.plot(x_data, y_data, marker=marker, markersize=markersize, linewidth=line_width,
                color=colors[idx] if color == 'default' else color, markeredgecolor='black', markeredgewidth=markeredgewidth,
                label=f'{label_prefix}{int(float(name[0]))}',alpha=alpha)

    ax.set_xlabel("Distance to the trench (km)", fontsize=fontsize+2)

    ax.xaxis.set_major_locator(plt.MultipleLocator(100))
    ax.grid(True, linestyle='--')
    # 设置 y 轴范围
    ax.set_ylim(-4.5, 1.5)
    ticks = np.arange(-4.5, 1.5+0.5, 0.5)
    # labels = [f"{tick:g}" if not np.isclose(tick % 1, 0.5, atol=1e-3) else "" for tick in ticks]
    labels=ticks
    ax.set_yticks(ticks)
    # 不显示 y 轴标签
    # ax.yaxis.set_ticks_position('both')
    # ax.tick_params(axis='y', labelleft=False, labelright=False, left=True, right=True)

    ax.yaxis.set_ticks_position('both')
    ax.tick_params(axis='y', left=True, right=True)


    ax.set_yticklabels(labels)
    ax.set_ylabel(ylabel, fontsize=fontsize+2)
    ax.set_xlim(-600, 600)
    xticks = np.arange(-600, 600+100, 100)
    ax.set_xticks(xticks)
    ax.set_title(title, fontsize=fontsize+4)
     # 设置坐标轴刻度标签的字号
    ax.tick_params(axis='both', labelsize=fontsize-1)
    ax.grid(True)

def get_colorbar_type(dict_data):
    _color = "default"
    if len(dict_data)>1:
        _color = "default"
    else:
        _color = "red"
    return _color
'''
@description: 绘图main程序
@Author: QiLan Gao
@Date: 2025-01-02 11:53:27
@return {*}
@param {*} profile_Maxwell_data Maxwell-模拟数据
@param {*} output_file  图像保存文件
@param {*} excel_filename_data_lable  图例标签-Maxwell
@param {*} excel_filename_elastic_data_lable   图例标签-elastic
@param {*} profile_elastic_data  elastic-模拟数据
'''
def create_plots(profile_Maxwell_data,  output_file, excel_filename_data_lable, excel_filename_elastic_data_lable,profile_elastic_data):
        
    # 色板
    num_sheets = len(profile_Maxwell_data[0][1])
    # colors = cm.jet(np.linspace(0, 1, num_sheets))    
    # colors = cm.coolwarm_r(np.linspace(0, 1, num_sheets)) 
    
    
    # 创建子图并设置背景色
    # fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(24, 12))
    fig, ax2 = plt.subplots(figsize=(8, 5.5))
    # ax1.set_facecolor('#ecf0f1')
    # ax2.set_facecolor('#ecf0f1')

    # # 绘制垂直速率剖面图
    # colors = cm.coolwarm(np.linspace(0, 1, num_sheets))   
    # # colors = cm.cool(np.linspace(0, 1, num_sheets))   
    # profile_Maxwell_dist_data = profile_Maxwell_data[0][1]
    # #maxwell
    # plot_profile_data(ax1, profile_Maxwell_dist_data, colors, excel_filename_data_lable, 
    #                   "垂直速率(mm/year)", '垂直速率-剖面',y_col=5,color=get_colorbar_type(profile_Maxwell_dist_data),marker="o")# color="default"
    # if profile_elastic_data!=None:
    #     profile_elastic_dist_data = profile_elastic_data[0][1]
    #     # elastic_colors = cm.gnuplot_r(np.linspace(0, 1, len(profile_elastic_data[0][1])))
    #     # elastic_colors = cm.cool(np.linspace(0, 1, len(profile_elastic_data[0][1])))
    #     elastic_colors = cm.coolwarm(np.linspace(0, 1, len(profile_elastic_data[0][1])))
    #     # elastic
    #     plot_profile_data(ax1, profile_elastic_dist_data, elastic_colors, excel_filename_elastic_data_lable, 
    #                       "垂直速率", '垂直速率-剖面',y_col=5, color=get_colorbar_type(profile_elastic_dist_data))

    # 绘制水平速率剖面图
    profile_Maxwell_dist_data = profile_Maxwell_data[0][1]
    if profile_elastic_data!=None:
        # elastic
        profile_elastic_dist_data = profile_elastic_data[0][1]
        elastic_colors = cm.tab10(np.linspace(0, 1, len(profile_elastic_data[0][1])))
        # label_prefix = excel_filename_elastic_data_lable
        label_prefix = "E"
        # #b6a014
        plot_profile_data(ax2, profile_elastic_dist_data, elastic_colors,label_prefix,
                           "Velocity (mm/yr)", 'SA',markersize =8, color="#C32531",marker="o")
    #maxwell
    # label_prefix = excel_filename_data_lable
    label_prefix = "V"
    colors = cm.coolwarm(np.linspace(0, 1, num_sheets))   
    # #c12c1f
    plot_profile_data(ax2, profile_Maxwell_dist_data, colors, label_prefix, 
                      "Velocity (mm/yr)", 'SA', markersize =7,color="#57A3CC",marker="X")
    # 图例位置
    # plt.legend(loc='best', fontsize=fontsize, bbox_to_anchor=(1.01, 1.01))
    # 图例位置修改到右下角
    # plt.legend(loc='lower right', fontsize=fontsize+6, markerscale=2.4, handlelength=2.5)
    leg = plt.legend(loc='lower right', fontsize=fontsize+6, handlelength=2.5)
    for handle in leg.legend_handles:
        handle.set_markersize(17)  # 设置绝对标记大小
    # 调整布局
    plt.tight_layout()
    # 保存图像
    plt.savefig(output_file, dpi=300)
    
    print("Plotting complete!")


def create_3d_surface(distances, lock_depths, Z_elastic, Z_visco, output_file):
    """
    3D 图：X=距离，Y=闭锁深度，Z=速率
    Z_elastic / Z_visco 形状均为 (n_depth, n_points)
    """

    # 网格
    X, Y = np.meshgrid(distances, lock_depths)

    fig = plt.figure(figsize=(10, 7))
    ax = fig.add_subplot(111, projection='3d')

    # 弹性模型：红色面
    surf_E = ax.plot_surface(
        X, Y, Z_elastic,
        cmap='Reds',
        linewidth=0,
        antialiased=True,
        alpha=0.75
    )

    # 粘弹性模型：蓝色面
    surf_V = ax.plot_surface(
        X, Y, Z_visco,
        cmap='Blues',
        linewidth=0,
        antialiased=True,
        alpha=0.75
    )

    # 视角：稍微俯视一点，会比默认好看
    ax.view_init(elev=25, azim=-130)

    # 坐标轴标签
    ax.set_xlabel("Distance to the fault (km)", fontsize=fontsize+1)
    ax.set_ylabel("Locking depth (km)", fontsize=fontsize+1)
    ax.set_zlabel("Velocity (mm/yr)", fontsize=fontsize+1)

    # 深度轴向下增大的话，可以反转一下更符合直觉
    ax.invert_yaxis()

    # 轴范围与原图保持一致
    ax.set_xlim(-600, 600)
    ax.set_zlim(-4.5, 1.5)

    # 刻度字号
    ax.tick_params(axis='both', labelsize=fontsize-2)

    # 右侧两个 colorbar（可选，你也可以只保留一个）
    cbar_E = fig.colorbar(surf_E, ax=ax, shrink=0.6, pad=0.08)
    cbar_E.set_label('Elastic velocity (mm/yr)', fontsize=fontsize-2)

    cbar_V = fig.colorbar(surf_V, ax=ax, shrink=0.6, pad=0.02)
    cbar_V.set_label('Viscoelastic velocity (mm/yr)', fontsize=fontsize-2)

    # 构造一个简单图例
    legend_elements = [
        Patch(facecolor='red', edgecolor='k', label='E (elastic model)'),
        Patch(facecolor='blue', edgecolor='k', label='V (viscoelastic model)')
    ]
    ax.legend(handles=legend_elements, loc='upper left', fontsize=fontsize-2)

    # 标题（自定）
    ax.set_title("Velocity profiles in 3D (distance–locking depth–velocity)", fontsize=fontsize+2)

    plt.tight_layout()
    plt.savefig(output_file, dpi=600)
    print(f"3D figure saved to: {output_file}")

def plot_3d_lines(distances, lock_depth, vel_E, vel_V, output_file):
    """
    绘制单次闭锁深度的 3D 曲线：
    X = distance
    Y = locking depth (constant for this pair)
    Z = velocity
    """

    fig = plt.figure(figsize=(9, 7))
    ax = fig.add_subplot(111, projection='3d')

    # Y 方向是常数，只是为了立起曲线
    Y = np.full_like(distances, lock_depth)

    # 弹性 - 红线
    ax.plot(distances, Y, vel_E,
            color="red", linewidth=3,
            label=f"E{int(lock_depth)}")

    # 粘弹性 - 蓝线
    ax.plot(distances, Y, vel_V,
            color="blue", linewidth=3,
            label=f"V{int(lock_depth)}")

    # 轴标签
    ax.set_xlabel("Distance to fault (km)", fontsize=fontsize)
    ax.set_ylabel("Locking depth (km)", fontsize=fontsize)
    ax.set_zlabel("Velocity (mm/yr)", fontsize=fontsize)

    # 视角
    ax.view_init(elev=40, azim=-120)

    # 限制范围（你原图的范围）
    ax.set_xlim(-600, 600)
    ax.set_zlim(-4.5, 1.5)

    # 图例
    ax.legend(fontsize=fontsize)

    plt.tight_layout()
    plt.savefig(output_file, dpi=400)
    print(f"Saved 3D line figure: {output_file}")

def plot_3d_all_lines(distance_all, lock_depths, vel_E_all, vel_V_all, output_file,
                      x_positions=None):
    """
    自定义闭锁深度曲线在 X 轴上的位置：
    - x_positions: list, 长度必须与 lock_depths 一致
      例如 [0, 1.5, 3, 5, 7.5, 10, 14, 18]
    """

    n_depth = len(lock_depths)

    # 如果用户没给 x_positions，就自动等间距
    if x_positions is None:
        x_positions = np.arange(n_depth)
    else:
        if len(x_positions) != n_depth:
            raise ValueError("x_positions 的长度必须与闭锁深度数量一致！")

    x_positions = np.array(x_positions)

    fig = plt.figure(figsize=(14, 10))
    ax = fig.add_subplot(111, projection='3d')

    linewidth = 2.5
    add_linewidth = 0.5
    # 倒序绘图，让浅闭锁在前面
    for i in range(n_depth):
    # for i in reversed(range(n_depth)):
        depth = lock_depths[i]
        xpos = x_positions[i]

        X = np.full_like(distance_all, xpos)
        Y = distance_all
        ax.plot(
            X, Y, vel_E_all[i],
            color="black", linewidth=linewidth+add_linewidth,  # 外框更粗
            alpha=0.8
        )
        # Elastic
        ax.plot(
            X, Y, vel_E_all[i],
            color="#1F77B4", linewidth=linewidth, linestyle='-',
            label=f"E{int(depth)}" if i == 0 else ""
        )
        ax.plot(
            X, Y, vel_V_all[i],
            color="black", linewidth=linewidth+add_linewidth,
            alpha=0.8
        )
        # Viscoelastic
        ax.plot(
            X, Y, vel_V_all[i],
            color="#DC143C", linewidth=linewidth,
            label=f"V{int(depth)}" if i == 0 else "",alpha=0.9
        )
    x_left  = x_positions.min() - 10      # 这就是靠左那面墙
    x_right = x_positions.max() + 5       # 这就是靠右那面墙
    # 设置 X 轴刻度：位置=你给的间距，labels=真实闭锁深度
    ax.set_xlim( x_positions.max() + 10,x_positions.min() - 10)
    ax.set_xticks(x_positions)
    ax.set_xticklabels([str(int(d)) for d in lock_depths], fontsize=fontsize)

    # 其他轴
    # ax.set_xlabel("Locking depth (km)", fontsize=fontsize)
    # ax.set_ylabel("Distance to fault (km)", fontsize=fontsize)
    # ax.set_zlabel("Velocity (mm/yr)", fontsize=fontsize)

        
    # 把 3D 盒子在 X 方向拉长，这样“肉眼看到”的间距会明显增大
    x_span = x_positions.max() - x_positions.min()
    y_span = 320   # -600~600
    z_span = 8      # -4.5~1.5 大概 6      
    ax.set_box_aspect((x_span * 6.5, y_span, z_span*23))  # 1.8 可以再调大/调小
    # ax.set_box_aspect([2,1,1]) 


    # 视角
    ax.view_init(elev=34, azim=-231)

    ax.set_ylim(600, -600)
    # ax.set_zlim(-4.5, 1.5)
    ax.set_zlim(-4.5, 1.5)
    # ax.set_zticks([-4.5, -3.5, -2.5, -1.5, 0.5, 1.5])
    
    ax.tick_params(axis='both', labelsize=fontsize)
    ax.legend(loc='upper left', fontsize=fontsize)
    # ===============================
    # 4. 三个轴 + 背景样式（重点）
    # ===============================

    # 关闭 3D 网格面板的填充颜色，只保留白色背景
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_facecolor((1.0, 1.0, 1.0, 0.0))   # 完全透明
        # axis.pane.set_edgecolor((1.0, 1.0, 1.0, 0.0))   # 不画边框
        axis.pane.set_edgecolor("black")
        axis.pane.set_linewidth(1.0)

    # x_min, x_max = ax.get_xlim()
    # y_min, y_max = ax.get_ylim()
    # z_min, z_max = ax.get_zlim()
    # ax.plot([x_min, x_right], [y_min, y_min], [z_max, z_max], color='black', linewidth=1.0)
    # ax.plot([x_max, x_max], [y_min, y_max], [z_max, z_max], color='black', linewidth=1.0)
    # ax.plot([x_min, x_min], [y_min, y_min], [z_min, z_max], color='black', linewidth=1.0)

    # ================================
    # 设置 3D 坐标轴三条边为黑色直线
    # ================================
    ax.xaxis.line.set_color("black")
    ax.yaxis.line.set_color("black")
    ax.zaxis.line.set_color("black")

    ax.xaxis.line.set_linewidth(1.5)
    ax.yaxis.line.set_linewidth(1.5)
    ax.zaxis.line.set_linewidth(1.5)

    ax.tick_params(axis='both', which='both', direction='out', length=7, width=1.4)
    ax.tick_params(axis='z', which='both', direction='out', length=7, width=1.4)

    # 开一个很淡的灰色虚线网格线
    ax.grid(True)

    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis._axinfo["grid"]["color"] = "0.80"
        axis._axinfo["grid"]["linewidth"] = 0.6
        # axis._axinfo["grid"]["linestyle"] = (0, (2, 3))   # 虚线风格

     # Z 轴刻度往外侧“伸出去”，看起来像在右边
    ax.xaxis._axinfo['tick']['inward_factor']  = 0.4
    ax.yaxis._axinfo['tick']['inward_factor']  = 0.25
    ax.zaxis._axinfo['tick']['inward_factor']  = 0.0

    ax.xaxis._axinfo['tick']['outward_factor'] = 0.0
    ax.yaxis._axinfo['tick']['outward_factor'] = 0.0
    ax.zaxis._axinfo['tick']['outward_factor'] = 0.25

    # Z 轴标签稍微离轴远一点
    ax.set_zlabel("Velocity (mm/yr)", fontsize=fontsize, labelpad=4)

    # x 轴标签稍微离轴远一点
    ax.set_xlabel("Locking depth (km)", fontsize=fontsize, labelpad=18)

    # y 轴标签稍微离轴远一点
    ax.set_ylabel("Distance to fault (km)", fontsize=fontsize, labelpad=12)

    ax.dist = 8

    # ===============================
    # 5. 图例
    # ===============================
    ax.legend(loc='upper left', fontsize=fontsize, frameon=False)
    ax.zaxis._axinfo['juggled'] = (1, 2, 0)
    plt.tight_layout()
    plt.savefig(output_file, dpi=500)
    print("Saved combined 3D figure:", output_file)

    # plt.tight_layout()
    # plt.savefig(output_file, dpi=500)
    # print("Saved combined 3D figure:", output_file)

def diff_3d_all_lines(distance_all, lock_depths, vel_E_all, vel_V_all):
    diff = []
    for data_num in range(len(lock_depths)):
        diff.append(abs(vel_V_all[data_num]-vel_E_all[data_num]))
    
    return diff
    pass

def plot_diff_profiles(distance_all, lock_depths, vel_E_all, vel_V_all,  output_file):
    """
    为每个闭锁深度绘制一张 2D 剖面图，竖直堆叠在一张图里。
    X 轴：Distance to fault (km)
    Y 轴：|V - E| (mm/yr)  或 V-E（你可以按需要改）
    """

    distance_all = np.asarray(distance_all)
    lock_depths = np.asarray(lock_depths)
    vel_E_all = np.asarray(vel_E_all)
    vel_V_all = np.asarray(vel_V_all)

    # 差值：这里用绝对值，如果想看正负，可以改成 vel_V_all - vel_E_all
    diff_all = np.abs(vel_V_all - vel_E_all)   # shape: (n_depth, n_points)

    # # 将 diff_all 输出到 Excel (每列为一个 Lock 深度，首列为 distance)
    # output_diff_excel = r"LOCK\diff_profiles_all——2.xlsx"
    # try:
    #     # diff_all: list of arrays (n_depth, n_points) -> 转为 (n_points, n_depth)
    #     diff_arr = np.vstack(diff_all)            # shape -> (n_depth, n_points)
    #     diff_df = pd.DataFrame(diff_arr.T, columns=[f"Lock{int(d)}km" for d in lock_depths])
    #     diff_df.insert(0, "distance_km", distance_all)
    #     with pd.ExcelWriter(output_diff_excel) as writer:
    #         diff_df.to_excel(writer, sheet_name="diff", index=False)
    #     print(f"Diff 已保存到: {output_diff_excel}")
    #     if os.path.exists(output_diff_excel):
    #         os.startfile(output_diff_excel)
    # except Exception as e:
    #     print("保存 diff 到 Excel 失败:", e)

    # # 画图并保存 diff 图像（修正了调用）
    # output_diff_prof = r"LOCK\diff_profiles_stack.png"
    # plot_diff_profiles(distance_all, lock_depths, diff_all, output_diff_prof)
    # if os.path.exists(output_diff_prof):
    #     os.startfile(output_diff_prof)
    # ...existing code...

    n_depth = len(lock_depths)

    # 竖向多面板图
    fig, axes = plt.subplots(
        n_depth, 1,
        figsize=(10.0, 1.5 * n_depth),   # 高度随 panel 数变
        sharex=True,
        sharey=True
    )
    plt.subplots_adjust(wspace=0, hspace=0.1) 

    if n_depth == 1:
        axes = [axes]

    # 统一 Y 轴范围（略加点余量）
    y_max = diff_all.max() * 1.05
    y_min = -y_max * 0.00    # 留一点空间在 0 以下，看上去不贴边

    for i, ax in enumerate(axes):
        depth = lock_depths[i]
        diff_i = diff_all[i, :]

        # 画差值曲线
        ax.plot(distance_all, diff_i, color="#1f77b4", linewidth=1.8)

        # 参考：也可以把 V 和 E 一起画出来（如果你想）
        # ax.plot(distance_all, vel_E_all[i, :], color="black", linewidth=1.0, alpha=0.5)
        # ax.plot(distance_all, vel_V_all[i, :], color="red", linewidth=1.0, alpha=0.5)

        # 零线
        ax.axhline(0, color="gray", linewidth=0.8, linestyle="--", alpha=0.6)

        # 左上角标注闭锁深度
        ax.text(
            0.85, 0.7,
            f"{int(depth)} km",
            transform=ax.transAxes,
            fontsize=fontsize,
            fontweight="bold",
            # bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="black", linewidth=0.6)
        )

        ax.set_ylim(y_min, y_max)
        ax.grid(True, linestyle=":", alpha=0.4)
        ax.tick_params(axis='both', labelsize=fontsize)

        # 除了最下面一行，其余不标 X 轴刻度标签
        if i != n_depth - 1:
            ax.tick_params(axis='x', labelbottom=False)

    
    # 最底下的 X/Y 轴标签
    axes[-1].set_xlabel("Distance to fault (km)", fontsize=fontsize)
    fig.text(0.01, 0.5, r"Different (mm/yr)", va='center', rotation='vertical', fontsize=fontsize)

    # plt.tight_layout(rect=[0.06, 0.03, 1.0, 1.0])
    plt.savefig(output_file, dpi=400)
    print(f"Diff profile figure saved to: {output_file}")


from matplotlib import gridspec

def plot_3d_all_lines_on_ax(ax, distance_all, lock_depths, vel_E_all, vel_V_all,
                            x_positions=None):
    """
    在给定的 3D Axes 上绘制所有闭锁深度的 E/V 曲线
    （基本复制自 plot_3d_all_lines，只是去掉了 fig/保存部分）
    """

    n_depth = len(lock_depths)

    # 如果用户没给 x_positions，就自动等间距
    if x_positions is None:
        x_positions = np.arange(n_depth)
    else:
        if len(x_positions) != n_depth:
            raise ValueError("x_positions 的长度必须与闭锁深度数量一致！")

    x_positions = np.array(x_positions)

    linewidth = 2.5
    add_linewidth = 0.5

    # 正序 / 倒序都可以，这里保持你原来的写法
    for i in range(n_depth):
        depth = lock_depths[i]
        xpos = x_positions[i]

        X = np.full_like(distance_all, xpos)
        Y = distance_all

        # 黑色外框
        ax.plot(
            X, Y, vel_E_all[i],
            color="black", linewidth=linewidth+add_linewidth,
            alpha=0.8
        )
        # Elastic
        ax.plot(
            X, Y, vel_E_all[i],
            color="#1F77B4", linewidth=linewidth, linestyle='-',
            label=f"E{int(depth)}" if i == 0 else ""
        )

        ax.plot(
            X, Y, vel_V_all[i],
            color="black", linewidth=linewidth+add_linewidth,
            alpha=0.8
        )
        # Viscoelastic
        ax.plot(
            X, Y, vel_V_all[i],
            color="#DC143C", linewidth=linewidth,
            label=f"V{int(depth)}" if i == 0 else "", alpha=0.9
        )

    # X 轴范围和刻度（闭锁深度）
    ax.set_xlim(x_positions.max() + 10, x_positions.min() - 10)
    ax.set_xticks(x_positions)
    ax.set_xticklabels([str(int(d)) for d in lock_depths], fontsize=fontsize)

    # 其他轴
    ax.set_ylim(600, -600)
    ax.set_zlim(-4.5, 1.5)

    # 盒子比例
    x_span = x_positions.max() - x_positions.min()
    y_span = 320   # -600~600
    z_span = 8     # -4.5~1.5
    ax.set_box_aspect((x_span * 6.5, y_span, z_span*23))

    # 视角
    ax.view_init(elev=34, azim=-231)

    # 坐标轴样式
    ax.tick_params(axis='both', labelsize=fontsize)
    # ax.legend(loc='upper left', fontsize=fontsize, frameon=False)

    # 3D 面板背景透明 + 边框黑色
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_facecolor((1.0, 1.0, 1.0, 0.0))
        axis.pane.set_edgecolor("black")
        axis.pane.set_linewidth(1.0)

    # 轴线加粗
    ax.xaxis.line.set_color("black")
    ax.yaxis.line.set_color("black")
    ax.zaxis.line.set_color("black")

    ax.xaxis.line.set_linewidth(1.5)
    ax.yaxis.line.set_linewidth(1.5)
    ax.zaxis.line.set_linewidth(1.5)

    # 刻度朝外
    ax.tick_params(axis='both', which='both', direction='out', length=7, width=1.4)
    ax.tick_params(axis='z', which='both', direction='out', length=7, width=1.4)

    # 网格线
    ax.grid(True)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis._axinfo["grid"]["color"] = "0.80"
        axis._axinfo["grid"]["linewidth"] = 0.6

    # 调整 tick 伸出方向：Z 轴往右
    ax.xaxis._axinfo['tick']['inward_factor']  = 0.4
    ax.yaxis._axinfo['tick']['inward_factor']  = 0.25
    ax.zaxis._axinfo['tick']['inward_factor']  = 0.0

    ax.xaxis._axinfo['tick']['outward_factor'] = 0.0
    ax.yaxis._axinfo['tick']['outward_factor'] = 0.0
    ax.zaxis._axinfo['tick']['outward_factor'] = 0.25

    # 轴标签和位置
    ax.set_zlabel("Velocity (mm/yr)", fontsize=fontsize, labelpad=4)
    # ax.zaxis.label.set_rotation(180)
    ax.set_xlabel("Locking depth (km)", fontsize=fontsize, labelpad=18)
    ax.set_ylabel("Distance to fault (km)", fontsize=fontsize, labelpad=12)

    ax.dist = 8
    ax.zaxis._axinfo['juggled'] = (1, 2, 0)

def plot_3d_and_diff_combined(distance_all, lock_depths, vel_E_all, vel_V_all,
                              output_file, x_positions=None):
    """
    把 3D 多曲线 + 差值剖面堆叠图 放在一张图：
    左边：3D E/V 曲线
    右边：每个闭锁深度一行的 |V-E| 剖面
    """

    distance_all = np.asarray(distance_all)
    lock_depths = np.asarray(lock_depths)
    vel_E_all = np.asarray(vel_E_all)
    vel_V_all = np.asarray(vel_V_all)

    diff_all = np.abs(vel_V_all - vel_E_all)   # (n_depth, n_points)
    n_depth = len(lock_depths)

    # 整张图：左一列是 3D，右一列是 n_depth 行 2D
    fig = plt.figure(figsize=(22, 10))
    gs = gridspec.GridSpec(
        n_depth, 2,
        width_ratios=[2.2, 2.0],  # 左宽右窄一点
        wspace=0.25,
        hspace=0.08
    )

    # ---- 左边大 3D 轴 ----
    ax3d = fig.add_subplot(gs[:, 0], projection='3d')
    plot_3d_all_lines_on_ax(ax3d, distance_all, lock_depths,
                            vel_E_all, vel_V_all, x_positions=x_positions)

    # ---- 右边竖向堆叠差值剖面 ----
    # 统一 Y 轴范围
    y_max = diff_all.max() * 1.05
    y_min = -y_max * 0.00

    axes_right = []
    x_min_all = distance_all.min()   # 所有剖面共用同一个最小 X

    for i in range(n_depth):
        ax = fig.add_subplot(gs[i, 1])
        axes_right.append(ax)
        ax.set_xlim(-600, 600)
        ax.set_ylim(0, 2)

        depth = lock_depths[i]
        diff_i = diff_all[i, :]

        ax.plot(distance_all, diff_i, color="#000000", linewidth=3.0)
        # 1. 差值曲线
        ax.plot(distance_all, diff_i, color="#FF1493", linewidth=2.5)

        # 2. 最大值
        idx_max = np.argmax(diff_i)
        x_max = distance_all[idx_max]
        y_max_val = diff_i[idx_max]

        idx_10 = np.where(distance_all == 10)[0][0]
        y_at_10 = diff_i[idx_10]
        # 3. 最大值点
        # ax.scatter(x_max, y_max_val, color="red", s=48, zorder=5)

        # # 4. 垂直到 X 轴（y=0）
        # ax.plot(
        #     [x_max, x_max],
        #     [y_max_val, 0],
        #     color="black",
        #     linestyle="--",
        #     linewidth=1.5,
        #     alpha=0.85,
        #     zorder=4
        # )

        # 5. 水平到 X 的最小值（左侧轴位置）
        ax.plot(
            [x_min_all, x_max],          # 从最小 X 到当前点
            [y_max_val, y_max_val],
            color="black",
            linestyle="--",
            linewidth=1.5,
            alpha=0.85,
            zorder=4
        )
        ax.plot(
            [x_min_all, 10],          # 从最小 X 到当前点
            [y_at_10, y_at_10],
            color="black",
            linestyle="--",
            linewidth=1.5,
            alpha=0.85,
            zorder=4
        )

        # # 6. 标注最大值坐标
        # ax.text(
        #     x_max, y_max_val,
        #     f"({x_max:.0f}, {y_max_val:.2f})",
        #     fontsize=fontsize-4,
        #     color="red",
        #     va="bottom",
        #     zorder=6
        # )
        # # 6. 标注最大值坐标
        # ax.text(
        #     10, 0,
        #     f"({10:.0f}, {y_at_10:.2f})",
        #     fontsize=fontsize-4,
        #     color="red",
        #     va="bottom",
        #     zorder=6
        # )
        # 7. 零线和其它装饰
        ax.axhline(0, color="gray", linewidth=0.8, linestyle="-", alpha=0.5)

        ax.text(
            0.69, 0.7,
            f"Locking: {int(depth)} km",
            transform=ax.transAxes,
            fontsize=fontsize,
            # fontweight="bold",
        )

        ax.set_ylim(y_min, y_max)
        ax.grid(True, linestyle=":", alpha=0.35)
        ax.tick_params(axis='both', labelsize=fontsize-2)

        if i != n_depth - 1:
            ax.tick_params(axis='x', labelbottom=False)

    # 最底下一行 X 轴标签
    axes_right[-1].set_xlabel("Distance to fault (km)", fontsize=fontsize, labelpad=4)
    # ax.set_zlabel("Velocity (mm/yr)", fontsize=fontsize, labelpad=4)
    # 整体 Y 轴大标题（右侧所有 panel 共用）
    fig.text(0.545, 0.5, r"Velocity Difference (mm/yr)", va='center',
             rotation='vertical', fontsize=fontsize)
    
    # 整张图的大标题（可选）
    # fig.suptitle("Elastic vs. Viscoelastic velocity profiles", fontsize=fontsize+2, y=0.98)

    plt.tight_layout(rect=[0.03, 0.03, 0.98, 0.97])
    plt.savefig(output_file, dpi=500)
    print(f"Combined 3D + diff figure saved to: {output_file}")

# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 设置字体
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman']
plt.rcParams['axes.unicode_minus'] = False
# plt.rcParams['font.weight'] = 'bold'
# plt.rcParams['axes.titleweight'] = 'bold'
fontsize=22
# 自动获取数据文件路径
current_dir = os.path.dirname(__file__)

reference_point = (634.3680165, 335.15026)

# 粘弹性 & 弹性
data_list = [0, 1, 2, 3, 4, 5, 6, 7]

excel_filename = r"poumian_all_1921.xlsx"      # 粘弹性
excel_filename_elastic = r"poumian_all.xlsx"   # 弹性

excel_filename_get_model = 2
excel_filename_elastic_get_model = 2

output_ = False  # 3D 情况下中间 Excel 一般就不用再输出了
output_excel_file = r"profile_interpolation_maxwell.xlsx"
output_excel_file_elastic = r"profile_interpolation_elastic.xlsx"

# 用来累积 3D 数据
distances = None
lock_depths = []       # 闭锁深度（例如 5,10,15,...）
Z_maxwell_list = []    # 粘弹性速度
Z_elastic_list = []    # 弹性速度

distance_all = None
lock_depths = []
vel_E_all = []
vel_V_all = []

all_dfs = {}

for data_num in data_list:
    # ---- 粘弹性 ----
    profile_Maxwell_data = get_excel_data(
        excel_filename, output_excel_file,
        reference_point, [data_num],
        output_, excel_filename_get_model
    )

    # ---- 弹性 ----
    profile_elastic_data = get_excel_data(
        excel_filename_elastic, output_excel_file_elastic,
        reference_point, [data_num],
        output_, excel_filename_elastic_get_model
    )

    dfM = list(profile_Maxwell_data[0][1].values())[0]
    dfE = list(profile_elastic_data[0][1].values())[0]
    sheet_name = list(profile_Maxwell_data[0][1].keys())[0]

    # 存储到 all_dfs，避免 sheet 重名时加后缀
    m_name = f"{sheet_name}_M"
    e_name = f"{sheet_name}_E"
    idx = 1
    while m_name in all_dfs:
        idx = 1
        m_name = f"{sheet_name}_M_{idx}"
    idx = 1
    while e_name in all_dfs:
        idx = 1
        e_name = f"{sheet_name}_E_{idx}"
    all_dfs[m_name] = dfM.copy()
    all_dfs[e_name] = dfE.copy()

    # 解析闭锁深度
    depth = float(re.findall(r'Lock(\d+)_', sheet_name)[0])
    lock_depths.append(depth)

    # 按距离排序
    dfM = dfM.sort_values(by=dfM.columns[7])
    dfE = dfE.sort_values(by=dfE.columns[7])

    if distance_all is None:
        distance_all = dfM.iloc[:, 7].values

    vel_V_all.append(dfM.iloc[:, 10].values)
    vel_E_all.append(dfE.iloc[:, 10].values)

# 数组格式
lock_depths = np.array(lock_depths)
vel_E_all = np.array(vel_E_all)
vel_V_all = np.array(vel_V_all)

# 按闭锁深度排序
idx = np.argsort(lock_depths)
lock_depths = lock_depths[idx]
vel_E_all = vel_E_all[idx]
vel_V_all = vel_V_all[idx]
# # --- 插入：将 vel_E_all / vel_V_all 输出到 Excel ---
# output_vel_excel = r"LOCK\vel_profiles_all.xlsx"
# try:
#     vel_E_arr = np.array(vel_E_all)
#     vel_V_arr = np.array(vel_V_all)

#     # 如果是 (n_depth, n_points) 结构，转置为 (n_points, n_depth) 写入
#     if vel_E_arr.ndim == 2:
#         df_E = pd.DataFrame(vel_E_arr.T, columns=[f"E{int(d)}" for d in lock_depths])
#         df_V = pd.DataFrame(vel_V_arr.T, columns=[f"V{int(d)}" for d in lock_depths])
#         df_E.insert(0, "distance_km", distance_all)
#         df_V.insert(0, "distance_km", distance_all)
#     else:
#         # 单深度情况
#         df_E = pd.DataFrame({"distance_km": distance_all, f"E{int(lock_depths[0])}": vel_E_arr})
#         df_V = pd.DataFrame({"distance_km": distance_all, f"V{int(lock_depths[0])}": vel_V_arr})

#     with pd.ExcelWriter(output_vel_excel) as writer:
#         df_E.to_excel(writer, sheet_name="Elastic", index=False)
#         df_V.to_excel(writer, sheet_name="Viscoelastic", index=False)

#     print(f"vel profiles 已保存到: {output_vel_excel}")
#     if os.path.exists(output_vel_excel):
#         os.startfile(output_vel_excel)
# except Exception as e:
#     print("保存 vel profiles 到 Excel 失败:", e)
# # --- end 插入 ---
# # ...existing code...

# 自定义 X 方向上“闭锁深度曲线”的间距
x_positions = [8, 16, 24, 32, 40, 48, 56, 64]
idx = 10
for i in range(len(x_positions)):
    if i == 0:
        x_positions[i] = x_positions[i]
    else:
        x_positions[i] = x_positions[0] + i * idx

# 合成图输出路径
output_combined = r"LOCK\ALL_3D_plus_diff-2.png"
plot_3d_and_diff_combined(distance_all, lock_depths,
                          vel_E_all, vel_V_all,
                          output_combined,
                          x_positions=x_positions)

os.startfile(output_combined)