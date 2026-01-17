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
    sheets = pd.read_excel(excel_filename, sheet_name=None)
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
def plot_profile_data(ax, profile_data, colors, label_prefix, ylabel, title, x_col=7, y_col=10, line_width=3.0, color='default',marker="",alpha=0.9,markeredgewidth=0.35):
    markersize=6.8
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
                label=f'{label_prefix}',alpha=alpha)
        else:
            ax.plot(x_data, y_data, marker=marker, markersize=markersize, linewidth=line_width,
                color=colors[idx] if color == 'default' else color, markeredgecolor='black', markeredgewidth=markeredgewidth,
                label=f'{label_prefix}',alpha=alpha)

    ax.set_xlabel("Distance to the trench (km)", fontsize=fontsize+1)

    ax.xaxis.set_major_locator(plt.MultipleLocator(100))
    ax.grid(True, linestyle='--')
    # 设置 y 轴范围
    ax.set_ylim(-4.0, 1.5)
    ticks = np.arange(-4.0, 1.5+0.5, 0.5)
    # labels = [f"{tick:g}" if not np.isclose(tick % 1, 0.5, atol=1e-3) else "" for tick in ticks]
    labels=ticks
    ax.set_yticks(ticks)
    ax.set_yticklabels(labels)
    ax.set_ylabel(ylabel, fontsize=fontsize+1)
    ax.set_xlim(-600, 600)
    xticks = np.arange(-600, 600+100, 100)
    ax.set_xticks(xticks)
    ax.set_title(title, fontsize=fontsize+4)
     # 设置坐标轴刻度标签的字号
    ax.tick_params(axis='both', labelsize=fontsize)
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
    fig, ax2 = plt.subplots(figsize=(10,6))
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
        label_prefix = "Uniform Viscoelastic Model"
        # #b6a014
        plot_profile_data(ax2, profile_elastic_dist_data, elastic_colors,label_prefix,
                           "Velocity (mm/yr)", '', color="#E88C41",marker="X")
    #maxwell
    # label_prefix = excel_filename_data_lable
    label_prefix = "Asymmetric Viscoelastic Model"
    colors = cm.coolwarm(np.linspace(0, 1, num_sheets))   
    # #c12c1f
    plot_profile_data(ax2, profile_Maxwell_dist_data, colors, label_prefix, 
                      "Velocity (mm/yr)", '', color="#446B8C",marker="o")
    # 图例位置
    # plt.legend(loc='best', fontsize=fontsize, bbox_to_anchor=(1.01, 1.01))
    # 图例位置修改到右下角
    plt.legend(loc='lower right', fontsize=fontsize)
    # 调整布局
    plt.tight_layout()
    # 保存图像
    plt.savefig(output_file, dpi=300)
    
    print("Plotting complete!")

def create_plots_way(ax,profile_Maxwell_data,  output_file, excel_filename_data_lable, excel_filename_elastic_data_lable,profile_elastic_data):
        
    # 色板
    num_sheets = len(profile_Maxwell_data[0][1])
    # colors = cm.jet(np.linspace(0, 1, num_sheets))    
    # colors = cm.coolwarm_r(np.linspace(0, 1, num_sheets)) 
    
    
    # 创建子图并设置背景色
    # fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(24, 12))
    ax2 = ax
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


    if profile_elastic_data!=None:
        # elastic
        profile_elastic_dist_data = profile_elastic_data[0][1]
        elastic_colors = cm.tab10(np.linspace(0, 1, len(profile_elastic_data[0][1])))
        # label_prefix = excel_filename_elastic_data_lable
        label_prefix = "V10 (Heterogeneous)"
        # #b6a014
        plot_profile_data_way(ax2, profile_elastic_dist_data, elastic_colors, label_prefix,
                           "Velocity (mm/yr)", '', color="#436BE1",marker="o",markersize=5.8,alpha=0.95)
    #maxwell
    # 绘制水平速率剖面图
    profile_Maxwell_dist_data = profile_Maxwell_data[0][1]
    # label_prefix = excel_filename_data_lable
    label_prefix = "V10 (Homogeneous)"
    colors = cm.coolwarm(np.linspace(0, 1, num_sheets))
    # #c12c1f
    plot_profile_data_way(ax2, profile_Maxwell_dist_data, colors, label_prefix, 
                      "Velocity (mm/yr)", '', color="red",marker="^",markersize=6.1,alpha=0.95)


    # 图例位置
    # plt.legend(loc='best', fontsize=fontsize, bbox_to_anchor=(1.01, 1.01))
    # 图例位置修改到右下角
    # plt.legend(loc='lower right', fontsize=fontsize-2, ncol=1,  columnspacing=0.5, handletextpad=0.5, framealpha=1.0, fancybox=False)
    # 调整布局
    plt.tight_layout()
    # 保存图像
    plt.savefig(output_file, dpi=300)


def get_markevery_by_distance(x_data):
    """
    根据距断层距离控制点密度：
    - |x| <= 200 km：每个点都画
    - 200 < |x| <= 400 km：每 5 个点画一个
    - |x| > 400 km：每 10 个点画一个
    """
    mark_idx = []
    for i, x in enumerate(x_data):
        d = abs(x)
        if d <= 30:
            mark_idx.append(i)          # 近场：点密
        elif d <= 40:
            if i % 2 == 0:              # 中场：每 5 个点一个
                mark_idx.append(i)
        elif d <= 220:
            if i % 2 == 0:              # 中场：每 5 个点一个
                mark_idx.append(i)
        elif d <= 315:
            if i % 2 == 0:              # 中场：每 5 个点一个
                mark_idx.append(i)
        elif d <= 400:
            if i % 2 == 0:             # 远场：每 10 个点一个
                mark_idx.append(i)
        elif d <= 500:
            if i % 2 == 0:              # 中场：每 5 个点一个
                mark_idx.append(i)
        else:
            if i % 2 == 0:             # 远场：每 10 个点一个
                mark_idx.append(i)
    return mark_idx


def plot_profile_data_way(ax, profile_data, colors, label_prefix, ylabel, title, x_col=7, y_col=10, line_width=3.0, color='default',
                          marker="",alpha=1.0,markeredgewidth=0.35,markersize=6.0):
    # markersize=6.0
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
        markevery = get_markevery_by_distance(x_data)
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
            ax.plot(x_data, y_data, marker=marker,linestyle="", markersize=markersize, linewidth=line_width,
                color=colors[idx] if color == 'default' else color, markeredgecolor='black', markeredgewidth=markeredgewidth,
                label=f'{label_prefix}',alpha=alpha,markevery=markevery)
        else:
            ax.plot(x_data, y_data, marker=marker,linestyle="", markersize=markersize, linewidth=line_width,
                color=colors[idx] if color == 'default' else color, markeredgecolor='black', markeredgewidth=markeredgewidth,
                label=f'{label_prefix}',alpha=alpha,markevery=markevery)

    ax.set_xlabel("Distance to the trench (km)", fontsize=fontsize+1)

    ax.xaxis.set_major_locator(plt.MultipleLocator(100))
    ax.grid(True, linestyle='--')
    # 设置 y 轴范围
    ax.set_ylim(-4.0, 1.3)
    ticks = np.arange(-4.0, 1.3+0.5, 0.5)
    # labels = [f"{tick:g}" if not np.isclose(tick % 1, 0.5, atol=1e-3) else "" for tick in ticks]
    labels=ticks
    ax.set_yticks(ticks)
    ax.set_yticklabels(labels)
    ax.set_ylabel(ylabel, fontsize=fontsize+1)
    ax.set_xlim(-600, 600)
    xticks = np.arange(-600, 600+100, 100)
    ax.set_xticks(xticks)
    ax.set_title(title, fontsize=fontsize+4)
     # 设置坐标轴刻度标签的字号
    ax.tick_params(axis='both', labelsize=fontsize)
    ax.grid(True)
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 设置字体
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman']
plt.rcParams['axes.unicode_minus'] = False
# plt.rcParams['font.weight'] = 'bold'
# plt.rcParams['axes.titleweight'] = 'bold'
fontsize=18
# 自动获取数据文件路径
current_dir = os.path.dirname(__file__)
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
reference_point = (634.3680165, 335.15026)
# 粘弹性
excel_filename = r"poumian_all_1921.xlsx"
# excel_filename_get_model=1
# excel_filename_range_data =   [0,8,1]
excel_filename_get_model=2
excel_filename_range_data =  [1]
excel_filename_range_data = excel_filename_range_data[::-1]
excel_filename_data_lable = "lock "
# 弹性
elastic_ok = True
excel_filename_elastic = r"poumian_all_2020.xlsx"
# excel_filename_elastic = r"数据汇总\PoumianAndGorund_lock_maxwell\poumian_all_2020.xlsx"
# excel_filename_elastic_get_model=1
# excel_filename_elastic_range_data  =  [0,8,1]
excel_filename_elastic_get_model=2
excel_filename_elastic_range_data  = [0]
excel_filename_elastic_range_data = excel_filename_elastic_range_data[::-1]
excel_filename_elastic_data_lable = "lock "
# excel_filename_elastic_data_lable = "MaxWell_20_20"
# 输出文件
output_=True
output_excel_file = r"profile_interpolation_maxwell_con1.xlsx"
output_excel_file_elastic = r"profile_interpolation_elastic_con1.xlsx"
# 弹性考虑？
draw_elastic = False
# png
# output_file = 'maxwell_1920_2020_200year.png'
output_file = 'maxwell_1921_2020_two.png'
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
## 读取剖面点坐标
print("Reading Data profile_Maxwell_data.......")
# 数据处理-Maxwell
profile_Maxwell_data=get_excel_data(excel_filename,output_excel_file,reference_point,excel_filename_range_data,output_,excel_filename_get_model)
# 数据处理-Elastic
if elastic_ok == True:
    print("Reading Data profile_elastic_data.......")
    profile_elastic_data=get_excel_data(excel_filename_elastic,output_excel_file_elastic,reference_point,excel_filename_elastic_range_data,output_,excel_filename_elastic_get_model)
else:
    profile_elastic_data = None
print("Drawing.......")
# 绘图
create_plots(profile_Maxwell_data, output_file, excel_filename_data_lable, excel_filename_elastic_data_lable, profile_elastic_data)

#打开png
os.startfile(output_file)