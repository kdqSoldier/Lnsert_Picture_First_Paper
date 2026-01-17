'''
@_______________#########_______________________ 
@______________############_____________________ 
@______________#############____________________ 
@_____________##__###########___________________ 
@____________###__######_#####__________________ 
@____________###_#######___####_________________ 
@___________###__##########_####________________ 
@__________####__###########_####_______________ 
@________#####___###########__#####_____________ 
@_______######___###_########___#####___________ 
@_______#####___###___########___######_________ 
@______######___###__###########___######_______ 
@_____######___####_##############__######______ 
@____#######__#####################_#######_____ 
@____#######__##############################____ 
@___#######__######_#################_#######___ 
@___#######__######_######_#########___######___ 
@___#######____##__######___######_____######___ 
@___#######________######____#####_____#####____ 
@____######________#####_____#####_____####_____ 
@_____#####________####______#####_____###______ 
@______#####______;###________###______#________ 
@________##_______####________####______________ 
@Description: 固定剖面距离 - 时间 
@Author: QiLan Gao
@Date: 2024-12-12 13:16:56
@LastEditTime: 2025-01-02 11:58:20
@LastEditors: QiLan Gao
'''
import pandas as pd
import numpy as np
import matplotlib.cm as cm
import matplotlib
import matplotlib.pyplot as plt
import re
import os
import sys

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
@description: 
@Author: QiLan Gao
@Date: 2025-01-02 11:59:45
@return {*}
@param {string} excel_filename pylith导出的Excel数据
@param {string} output_excel_file 输出文件名称
@param {list} reference_point 剖面数据
@param {list} index 提取Excel的数据信息  - get_model=1:[400,600,20]-【起,终,间隔】 get_model=other:[20]-【间隔】
@param {bool} output_  是否输出文件Excel
@param {int} get_model  index模式
'''
def get_excel_data(excel_filename,output_excel_file,reference_point,index=[400,600,20],output_=False,get_model=1):
    # 字典
    # num_sheets = len(profile_Maxwell_data[0][1])    
    df_result_dict_reverse , df_result_dict_forward = {} , {}
    df_result_list_forward = []
    sheets = pd.read_excel(excel_filename, sheet_name=None, header=None)
    num_sheets = len(sheets)  
    sheet_names = list(sheets.keys())
    print(".")
    # 倒序每隔 10 个读取
    # start end step
    # selected_sheet_names = sheet_names[::-1][100:201:20]    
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
        df.iloc[:, 1] = df.iloc[:, 1] / 1000
        df.iloc[:, 2] = df.iloc[:, 2] / 1000
        distances = np.sqrt((df.iloc[:, 1] - reference_point[0])**2 + (df.iloc[:, 2] - reference_point[1])**2)
        sign = np.sign(df.iloc[:, 2] - reference_point[1])
        signed_distances = sign * distances
        square_sum = np.sqrt(df.iloc[:, 3]**2 + df.iloc[:, 4]**2)
        df[len(df.columns)] = square_sum
        df[len(df.columns)] = round(signed_distances,2)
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
    write_preddata_excel(df_result_list_forward,output_excel_file,output_)

    return df_result_list_forward

'''
@description: 提取并绘制
@Author: QiLan Gao
@Date: 2025-01-02 12:00:22
@return {*}
@param {*} profile_Maxwell_data  模拟的数据 - Maxwell
@param {*} value_sets  距离数据-km
@param {*} output_file_prefix  保存图片名
'''
def extract_and_plot_from_data(profile_Maxwell_data, value_sets, output_file_prefix):

    # 存储匹配数据
    data_all = []

    for value in value_sets:
        value_set = [value]
        data = []
        for entry in profile_Maxwell_data:
            for sheet_name, df in entry[1].items():
                time_value = int(float(re.findall(r'\d+\.\d+', sheet_name)[0]))

                # 筛选符合条件的数据
                matching_rows = df[df.iloc[:, 7].isin(value_set)]
                if not matching_rows.empty:
                    for row in matching_rows.itertuples(index=False):  # 使用 itertuples
                        data.append([time_value, row[1], row[2], row[3], row[4], row[5], row[6], row[7]])  # 时间，第 7 列，第 5 列，第 3 列
        data_all.append(data.copy())

    # 调用绘图方法
    plot_profile_data_V(data_all, value_sets, output_file_prefix)
    # plot_profile_data(data_all, value_sets, output_file_prefix)

'''
@description: 绘图
@Author: QiLan Gao
@Date: 2025-01-02 12:01:28
@return {*}
@param {*} ax  子图
@param {*} data  数据
@param {*} color
@param {*} label  数据标签
@param {*} x_col  X 数据列
@param {*} y_col  Y 数据列
@param {*} x_label  X 图例标签
@param {*} y_label  Y 图例标签
@param {*} title  图名
'''
def process_single_profile(ax, data, color, label, x_col, y_col, x_label, y_label, title):
    x_data = data[x_col]
    y_data = data[y_col]
    ax.plot(x_data, y_data, linestyle='-', linewidth=3, label=label, color=color)
    ax.set_xlabel(x_label, fontsize=24)
    ax.set_ylabel(y_label, fontsize=24)
    ax.set_title(title, fontsize=30)
    ax.tick_params(axis='both', labelsize=20)
    # ax.set_yticks(np.arange(-3, 1.2, 0.1))
    # ax.set_xticks(np.arange(0, 2000, 100)) 
    # ax.set_ylim(-4, 2)
    # ax.grid(True)
    ax.grid(True, which='major', axis='y', linestyle='--')

    #     # 设置 Y 轴刻度间隔为 0.1，自动调整 Y 轴的范围
    ax.yaxis.set_major_locator(plt.MultipleLocator(0.2))
    ax.xaxis.set_major_locator(plt.MultipleLocator(100))
    # ax.tick_params(axis='y', which='major', labelsize=20)

'''
@description: 只绘制水平速率
@Author: QiLan Gao
@Date: 2025-01-02 12:04:54
@return {*}
@param {*} data_all  所有数据
@param {*} value_sets  距离数据-km
@param {*} output_file_prefix  保存图片名
'''
def plot_profile_data_V(data_all, value_sets, output_file_prefix):
    # 绘制图像
    # fig, (ax2) = plt.subplots(1, 2, figsize=(36, 16))
    fig,ax1= plt.subplots(1, 1, figsize=(30, 15))
    colors = cm.inferno(np.linspace(0, 1, len(data_all)))
    
    for value in range(len(data_all)):
        data_all[value] = pd.DataFrame(data_all[value], columns=['Time', 'x', 'y', 'ea_v', 'ns_v', 'v_v', 'h_v', 'd_haiyuan'])
        # 按时间排序
        data_all[value].sort_values(by='Time', inplace=True)
        label0=f' {value_sets[value]:6.1f}'
        # 图 2: 时间 vs 水平速率
        process_single_profile(
            ax=ax1,
            data=data_all[value],
            color=colors[value],
            label=label0,
            x_col='Time',
            y_col='ea_v',
            x_label='时间(year)',
            y_label='速率(mm/year)',
            title=' '
        )
    # 图例位置
    plt.legend(title="剖面-断裂距离(km)", title_fontsize=20, loc='best', fontsize=20, bbox_to_anchor=(1.0, 1.0))
    # 保存图像
    plt.tight_layout()
    plt.savefig( output_file_prefix, dpi=600)
    # plt.show()
    print("Plotting complete!")


'''
@description: 绘图main
@Author: QiLan Gao
@Date: 2025-01-02 12:04:54
@return {*}
@param {*} data_all  所有数据
@param {*} value_sets  距离数据-km
@param {*} output_file_prefix  保存图片名
'''
def plot_profile_data(data_all, value_sets, output_file_prefix):
    # 绘制图像
    # fig, (ax2) = plt.subplots(1, 2, figsize=(36, 16))
    fig, (ax1,ax2) = plt.subplots(1, 2, figsize=(36, 16))
    colors = cm.inferno(np.linspace(0, 1, len(data_all)))
    
    for value in range(len(data_all)):
        data_all[value] = pd.DataFrame(data_all[value], columns=['Time', 'x', 'y', 'ea_v', 'ns_v', 'v_v', 'h_v', 'd_haiyuan'])
        # 按时间排序
        data_all[value].sort_values(by='Time', inplace=True)
        label0=f' {value_sets[value]:6.1f}'
        # 图 1: 时间 vs 垂向速率
        process_single_profile(
            ax=ax1,
            data=data_all[value],
            color=colors[value],
            label=label0,
            x_col='Time',
            y_col='v_v',
            x_label='时间(year)',
            y_label='速率(mm/year)',
            title='垂向速率-剖面'
        )

        # 图 2: 时间 vs 水平速率
        process_single_profile(
            ax=ax2,
            data=data_all[value],
            color=colors[value],
            label=label0,
            x_col='Time',
            y_col='ea_v',
            x_label='时间(year)',
            y_label='走向速率(mm/year)',
            title='走向速率-剖面'
        )
    # 图例位置
    plt.legend(title="剖面-断裂距离(km)", title_fontsize=20, loc='best', fontsize=20, bbox_to_anchor=(1.0, 1.0))
    # 保存图像
    plt.tight_layout()
    plt.savefig( output_file_prefix, dpi=300)
    # plt.show()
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
    # 距离
    value_set = [-400,-300,-200,-150,-100,-50,50,150,200,300,400]
    # 粘弹性
    # excel_filename = r"Haiyuan_pre\Gmt_poumian_mexwell_creep200yer.xlsx"
    # excel_filename = r"Haiyuan_pre\Gmt_poumian_maxwell_eq600yer_20.xlsx"
    # excel_filename = r"Haiyuan_pre\Gmt_poumian_maxwell_eq12000400year_20_20_l30.xlsx"
    # excel_filename = r"Haiyuan_pre\Gmt_poumian_maxwell_eq3000yer_M2020_l30.xlsx"
    # excel_filename = r"Haiyuan_pre\Gmt_poumian_maxwell_eq600yer_M2020_Cubitl20.xlsx"
    # excel_filename = r"Haiyuan_pre\Gmt_poumian_maxwell_eq1000yer_M2020_l20.xlsx"
    # excel_filename = r"Haiyuan_pre\Gmt_poumian_maxwell_eq1000yer_M1920_l20.xlsx"
    # excel_filename = r"Haiyuan_pre\Gmt_poumian_maxwell_eq600yer.xlsx"
    # excel_filename = r"Haiyuan_pre\Gmt_poumian_maxwell_eq600yer_M2020_l30.xlsx"
    excel_filename = r"new_haiyuan\Gmt_poumian_maxwellL_cr2000yer_M2020_l05.xlsx"
    # excel_filename = r"new_haiyuan\Gmt_poumian_maxwellL_cr600yer_M2020_l05.xlsx"
    # excel_filename = r"new_haiyuan\Gmt_poumian_maxwell_cr600yer_M2020_l10.xlsx"
    # excel_filename =  r"new_haiyuan\Gmt_poumian_elastic_10yer_l10.xlsx"
    excel_filename_get_model=1
    excel_filename_range_data =  [1,2000,1]
    # excel_filename_get_model=2
    # excel_filename_range_data =  [198]
    # excel_filename_range_data = excel_filename_range_data[::-1]
    # excel_filename_range_data =  [198,398,598,798,998,1198,1398,1598,1798,1998,2198,2398,2598,2798]
    # excel_filename_range_data =  [198,398,598,798,998,1198,1398,1598]
    # excel_filename_range_data =  [198,398,598,798,998,1198,1398,1598,1798]
    # excel_filename_data_lable = "MaxWell_20_l20"
    # 输出文件
    output_=False
    output_excel_file = r"profile_interpolation_maxwell.xlsx"
    # 剖面
    profile_coords_file = r"profile_with_distances.txt"
    output_file = 'out_poumian_point.png'
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    ## 读取剖面点坐标
    profile_coords = read_profile_coordinates(profile_coords_file)
    print("Reading Data profile_Maxwell_data.......")
    profile_Maxwell_data=get_excel_data(excel_filename,output_excel_file,reference_point,excel_filename_range_data,output_,excel_filename_get_model)

    # # 距离的单点图
    # # ##################
    extract_and_plot_from_data(profile_Maxwell_data, value_set, output_file)
    # # ##################


    os.startfile(output_file)