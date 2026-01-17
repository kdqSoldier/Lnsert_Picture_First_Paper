'''
@
@　　┏┓　　　┏┓+ +
@　┏┛┻━━━┛┻┓ + +
@　┃　　　　　　　┃ 　
@　┃　　　━　　　┃ ++ + + +
@ ████━████ ┃+
@　┃　　　　　　　┃ +
@　┃　　　┻　　　┃
@　┃　　　　　　　┃ + +
@　┗━┓　　　┏━┛
@　　　┃　　　┃　　　　　　　　　　　
@　　　┃　　　┃ + + + +
@　　　┃　　　┃
@　　　┃　　　┃ +  神兽保佑
@　　　┃　　　┃    代码无bug　　
@　　　┃　　　┃　　+　　　　　　　　　
@　　　┃　 　　┗━━━┓ + +
@　　　┃ 　　　　　　　┣┓
@　　　┃ 　　　　　　　┏┛
@　　　┗┓┓┏━┳┓┏┛ + + + +
@　　　　┃┫┫　┃┫┫
@　　　　┗┻┛　┗┻┛+ + + +
@
@Description: 两个数据剖面图- 默认弹性域非弹性对比(没对数据进行处理，直接画图)
@Author: QiLan Gao
@Date: 2024-11-26 09:08:32
@LastEditTime: 2025-01-08 16:27:58
@LastEditors: QiLan Gao
'''
from openpyxl import Workbook
import pandas as pd
import numpy as np
import matplotlib.cm as cm
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator, MaxNLocator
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
def get_excel_data(excel_filename,get_model=0,index=[400,600,20]):
    # 字典
    # num_sheets = len(profile_Maxwell_data[0][1])    
    df_result_dict_reverse , df_result_dict_forward = {} , {}
    df_result_list_forward = []
    sheets = pd.read_excel(excel_filename, sheet_name=None)
    num_sheets = len(sheets)  
    sheet_names = list(sheets.keys())
    sheet_names = sorted(sheet_names)
    if get_model==1:
        if len(index) == 3:
            index = [num_sheets-index[1],num_sheets-index[0],index[2]]
            if any(i < 0 for i in index):
                print("发现负值")
                exit()  # 退出程序
            selected_sheet_names = sheet_names[::-1][index[0]:index[1]:index[2]]
        else:
            selected_sheet_names = sheet_names[::-1][::index[0]]
    elif get_model == 0:
        selected_sheet_names = sheet_names
    else:
        # index = [num_sheets-index[2],num_sheets-index[1],num_sheets-index[0]]
        selected_sheet_names = [sheet_names[i-1] for i in index]
    print(".")
    for sheet_name in selected_sheet_names:
        df = sheets[sheet_name]
        df_result_dict_reverse[sheet_name] = df
    print(".......")
    num_data = -1
    df_result_list_forward.append([num_sheets,df_result_dict_reverse])       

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
def plot_profile_data(ax, profile_data, colors, ylabel, title, x_col=7, y_col=5, line_width=2, color='default'):
    for idx, sheet_name in enumerate(profile_data.keys()):
        df = profile_data[sheet_name]
        name= sheet_name
        _find_unm=name.find("_")
        u=name[:_find_unm]
        # df_sorted = df.sort_values(by=x_col)
        df_sorted = df.sort_values(by=df.columns[x_col])
        x_data = df_sorted.iloc[:, x_col]
        y_data = df_sorted.iloc[:, y_col]
        if len(profile_data)!=1:
            ax.plot(x_data, y_data, linestyle='-', linewidth=line_width, color=colors[idx] if color == 'default' else color, 
                label=f'{name[:_find_unm]}')
        else:
            ax.plot(x_data, y_data, linestyle='-', linewidth=line_width, color=colors[idx] if color == 'default' else color, 
                label=f'{name[:_find_unm]}')

    ax.set_xlabel("距离(km)", fontsize=24)
    ax.set_ylabel(ylabel, fontsize=24)
    ax.set_title(title, fontsize=30)
     # 设置坐标轴刻度标签的字号
    ax.tick_params(axis='both', labelsize=20)
    ax.grid(True)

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
def create_plots(profile_Maxwell_data,  output_file,profile_elastic_data):
        
    # 色板
    num_sheets = len(profile_Maxwell_data[0][1])
    # colors = cm.jet(np.linspace(0, 1, num_sheets))    
    # colors = cm.coolwarm_r(np.linspace(0, 1, num_sheets)) 
    
    
    # 创建子图并设置背景色
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(36, 16))
    # ax1.set_facecolor('#ecf0f1')
    # ax2.set_facecolor('#ecf0f1')

    # 轴刻度
    plt.gca().xaxis.set_major_locator(MultipleLocator(100))
    plt.gca().yaxis.set_major_locator(MultipleLocator(0.2))

    # 绘制垂直速率剖面图
    colors = cm.coolwarm(np.linspace(0, 1, num_sheets))   
    # colors = cm.cool(np.linspace(0, 1, num_sheets))   
    profile_Maxwell_dist_data = profile_Maxwell_data[0][1]
    plot_profile_data(ax1, profile_Maxwell_dist_data, colors,  "垂直速率(mm/year)", '垂直速率-剖面',y_col=5, color="default")# color="default"
    if profile_elastic_data!=None:
        profile_elastic_dist_data = profile_elastic_data[0][1]
        # elastic_colors = cm.gnuplot_r(np.linspace(0, 1, len(profile_elastic_data[0][1])))
        elastic_colors = cm.cool(np.linspace(0, 1, len(profile_elastic_data[0][1])))
        new_var = plot_profile_data(ax1, profile_elastic_dist_data, elastic_colors,  "垂直速率", '垂直速率-剖面',y_col=5, color="default") #color="black"

    # 绘制水平速率剖面图
    profile_Maxwell_dist_data = profile_Maxwell_data[0][1]
    plot_profile_data(ax2, profile_Maxwell_dist_data, colors,  "水平速率(mm/year)", '水平速率-剖面', y_col=3, color="default")
    if profile_elastic_data!=None:
        plot_profile_data(ax2, profile_elastic_dist_data, elastic_colors,  "水平速率", '水平速率-剖面', y_col=3, color="default")

    # 图例位置
    plt.legend(loc='best', fontsize=22, bbox_to_anchor=(1.05, 1))
    # 调整布局
    plt.tight_layout()
    # 保存图像
    plt.savefig(output_file, dpi=400)
    
    print("Plotting complete!")

if __name__ == "__main__":
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # 设置字体
    matplotlib.rcParams['font.sans-serif'] = ['Microsoft YaHei']
    matplotlib.rcParams['axes.unicode_minus'] = False
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    reference_point = (634.3680165, 335.15026)
    # 粘弹性
    excel_filename = r"poumian_all\poumian_all.xlsx"
    # excel_filename = r"poumian_all\poumian_all_difflock_elastic.xlsx"
    # excel_filename = r"poumian_all\poumian_all_difflock_maxwell.xlsx"
    # excel_filename_get_model=1
    # excel_filename_range_data =  [42,49,1]
    excel_filename_get_model=2
    excel_filename_range_data =  [7,14,21,28,35,42,49]
    # excel_filename_range_data = excel_filename_range_data[::-1]
    # excel_filename_data_lable = "MaxWell_20_l20"
    # 弹性
    elastic_ok = False
    excel_filename_elastic = r"poumian_all\poumian_all.xlsx"
    excel_filename_elastic_get_model=1
    excel_filename_elastic_range_data  =  [42,49,1]
    # excel_filename_elastic_get_model=2
    # excel_filename_elastic_range_data  = [198,398,599]
    # excel_filename_elastic_range_data  = [198]
    # excel_filename_elastic_range_data = excel_filename_elastic_range_data[::-1]
    # excel_filename_elastic_data_lable = "lock 20(db)"
    # excel_filename_elastic_data_lable = "MaxWell_20_20"
    # 剖面
    profile_coords_file = r"profile_with_distances.txt"
    # 输出文件
    output_=True
    output_excel_file = r"profile_interpolation_maxwell.xlsx"
    output_excel_file_elastic = r"profile_interpolation_elastic.xlsx"
    # 弹性考虑？
    # draw_elastic = False
    # png
    # output_file = 'maxwell_1920_2020_200year.png'
    output_file = 'maxwell_20.png'
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    ## 读取剖面点坐标
    profile_coords = read_profile_coordinates(profile_coords_file)
    print("Reading Data profile_Maxwell_data.......")
    # 数据处理-Maxwell
    profile_Maxwell_data=get_excel_data(excel_filename,excel_filename_get_model,excel_filename_range_data)
    # 数据处理-Elastic
    if elastic_ok == True:
        print("Reading Data profile_elastic_data.......")
        profile_elastic_data=get_excel_data(excel_filename_elastic,excel_filename_elastic_get_model,excel_filename_elastic_range_data)
    else:
        profile_elastic_data = None
    print("Drawing.......")
    # 绘图
    create_plots(profile_Maxwell_data, output_file, profile_elastic_data)

    #打开png
    os.startfile(output_file)