'''
@                       .::::.
@                     .::::::::.
@                    :::::::::::
@                 ..:::::::::::'
@              '::::::::::::'
@                .::::::::::
@           '::::::::::::::..
@                ..::::::::::::.
@              ``::::::::::::::::
@               ::::``:::::::::'        .:::.
@              ::::'   ':::::'       .::::::::.
@            .::::'      ::::     .:::::::'::::.
@           .:::'       :::::  .:::::::::' ':::::.
@          .::'        :::::.:::::::::'      ':::::.
@         .::'         ::::::::::::::'         ``::::.
@     ...:::           ::::::::::::'              ``::.
@    ````':.          ':::::::::'                  ::::..
@                       '.:::::'                    ':'````..
@Description: 重采样之后绘制地表速度场
@Author: QiLan Gao
@Date: 2024-12-19 11:06:36
@LastEditTime: 2024-12-26 18:59:13
@LastEditors: QiLan Gao
'''
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import griddata
from openpyxl import Workbook
import pandas as pd
import numpy as np
import matplotlib.cm as cm
from scipy.interpolate import griddata
import matplotlib.pyplot as plt
from tqdm import tqdm 
from scipy import interpolate
from multiprocessing import Pool, cpu_count
from pykrige.ok import OrdinaryKriging

def interpolate_gps_points_lines(gps_coords, grid_x, grid_y, grid_v_ew, grid_v_sn, grid_v_ver):
    """
    对给定的 GPS 坐标进行插值，返回插值后的数据。
    :param gps_coords: GPS 坐标列表 [(lon, lat), ...]
    :param grid_x: 网格 X 坐标
    :param grid_y: 网格 Y 坐标
    :param grid_v_ew: 网格上的 v_ew 数据
    :param grid_v_sn: 网格上的 v_sn 数据
    :param grid_v_ver: 网格上的 v_ver 数据
    :return: 插值后的数据列表 [(lon, lat, v_ew, v_sn, v_ver), ...]
    """
    gps_coords = np.array(gps_coords)
    gps_x = (gps_coords[:, 0])
    gps_y = (gps_coords[:, 1])

    points = np.column_stack((grid_x.flatten(), grid_y.flatten()))
    values_ew = grid_v_ew.flatten()
    values_sn = grid_v_sn.flatten()
    values_ver = grid_v_ver.flatten()

    gps_v_ew = griddata(points, values_ew, (gps_x, gps_y), method='linear')
    gps_v_sn = griddata(points, values_sn, (gps_x, gps_y), method='linear')
    gps_v_ver = griddata(points, values_ver, (gps_x, gps_y), method='linear')

    interpolated_data = np.column_stack((gps_coords, gps_v_ew, gps_v_sn, gps_v_ver))
    return interpolated_data


def interpolate_gps_points_kriging(gps_coords, grid_x, grid_y, grid_v_ew, grid_v_sn, grid_v_ver):
    """
    对给定的 GPS 坐标进行插值，返回插值后的数据。
    :param gps_coords: GPS 坐标列表 [(lon, lat), ...]
    :param grid_x: 网格 X 坐标
    :param grid_y: 网格 Y 坐标
    :param grid_v_ew: 网格上的 v_ew 数据
    :param grid_v_sn: 网格上的 v_sn 数据
    :param grid_v_ver: 网格上的 v_ver 数据
    :return: 插值后的数据列表 [(lon, lat, v_ew, v_sn, v_ver), ...]
    """
    gps_coords = np.array(gps_coords)
    gps_x = (gps_coords[:, 0])
    gps_y = (gps_coords[:, 1])

    points = np.column_stack((grid_x.flatten(), grid_y.flatten()))
    values_ew = grid_v_ew.flatten()
    values_sn = grid_v_sn.flatten()
    values_ver = grid_v_ver.flatten()

    gps_v_ew = griddata(points, values_ew, (gps_x, gps_y), method='linear')
    gps_v_sn = griddata(points, values_sn, (gps_x, gps_y), method='linear')
    gps_v_ver = griddata(points, values_ver, (gps_x, gps_y), method='linear')

    interpolated_data = np.column_stack((gps_coords, gps_v_ew, gps_v_sn, gps_v_ver))
    return interpolated_data


'''
@description: GPS坐标插值
@Author: QiLan Gao
@Date: 2025-02-20 02:20:49
@return {*}
@param {*} gps_coords
@param {*} grid_data
'''
def interpolate_gps_points_main(gps_coords_path,output_filename_math_path_,user_data_interval_, grid_data,output_gps_filename_84_,output_gps_filename_math_):
    # gps_coords_math,gps_coords_84 = read_gps_coords(gps_coords_path)
    gps_coords_math,gps_coords_84 = read_gps_coords_math(gps_coords_path)
    # 线性插值
    # interpolated_gps_data = interpolate_gps_points_lines(gps_coords_math , grid_data[0], grid_data[1],grid_data[2],grid_data[3],grid_data[4])
    # 克里金差值
    interpolated_gps_data = interpolate_gps_points_kriging(gps_coords_math, grid_data[0], grid_data[1], grid_data[2], grid_data[3], grid_data[4])
    print("插值 GPS 数据完成。")
    header = "X, Y, Z, v_ew, v_sn, v_ver" 
    # 保存插值后的 GPS 数据
    np.savetxt(output_filename_math_path_+replace_interval(output_gps_filename_math_,user_data_interval_), interpolated_gps_data, delimiter=' ', header=header, comments='', fmt='%f')

    # 保存插值后的 GPS 数据（原始 GS84 坐标）
    gps_coords_gs84 = np.array(gps_coords_84)
    interpolated_gps_data_gs84 = np.column_stack((gps_coords_gs84, interpolated_gps_data[:, 2:]))
    np.savetxt(output_filename_math_path_+replace_interval(output_gps_filename_84_,user_data_interval_), interpolated_gps_data_gs84, delimiter=' ', header=header, comments='', fmt='%f')
    pass

'''
@description: 得到需要的格网大小，重采样
@Author: QiLan Gao
@Date: 2024-12-26 18:59:35
@return {*}
@param {string} excel_filename 原始格网数据 Excel格式
@param {string} output_filename_math_ 输出数学坐标系的新格网数据
@param {string} output_filename_84_ 输出WGS84的新格网数据
@param {int/float} data_interval 格网两列两行数据间隔
'''
def grid_date(excel_filename,output_filename_math_,output_filename_84_,data_interval,num_sheet=None):    
    # 读Excel
    sheet_names = pd.ExcelFile(excel_filename).sheet_names

    # 读取最后一个工作表
    if num_sheet == None:
        last_sheet_name = sheet_names[-1]
    else:
        last_sheet_name = sheet_names[num_sheet]
    sheets_data = pd.read_excel(excel_filename, sheet_name=last_sheet_name)
    X = sheets_data.iloc[:, 0].values  # X
    Y = sheets_data.iloc[:, 1].values  # Y
    v_ew = sheets_data.iloc[:, 3].values  # v_EW
    v_sn = sheets_data.iloc[:, 4].values  # v_sn
    v_ver = sheets_data.iloc[:, 4].values  # v_ver

    # 创建网格数据坐标
    grid_x, grid_y = np.meshgrid(np.linspace(min(X), max(X), int(max(X) - min(X)) // data_interval + 1), 
                                np.linspace(min(Y), max(Y), int(max(Y) - min(Y)) // data_interval + 1))

    print("网格范围：")
    print("grid_x 范围：", grid_x.min(), grid_x.max())
    print("grid_y 范围：", grid_y.min(), grid_y.max())

    print("开始插值...")
    grid_v_ew = np.zeros_like(grid_x)
    grid_v_sn = np.zeros_like(grid_x)
    grid_v_ver = np.zeros_like(grid_x)

    # # 进度条
    # for i in tqdm(range(grid_x.shape[0]), desc="插值进度", unit="行"):
    #     for j in range(grid_x.shape[1]):
    #         # 插值新格网数据
    #         grid_v_ew[i, j] = griddata((X, Y), v_ew, (grid_x[i, j], grid_y[i, j]), method='nearest')
    #         grid_v_sn[i, j] = griddata((X, Y), v_sn, (grid_x[i, j], grid_y[i, j]), method='nearest')
    #         grid_v_ver[i, j] = griddata((X, Y), v_ver, (grid_x[i, j], grid_y[i, j]), method='nearest')
    grid_v_ew, grid_v_sn, grid_v_ver = parallel_interpolation(grid_x, grid_y, X, Y, v_ew, v_sn, v_ver)

    # 组合新数据 math
    header = "X, Y, Z, v_ew, v_sn, v_ver" 
    zero_column = np.zeros_like(grid_x.flatten())
    data = np.column_stack((grid_x.flatten(), grid_y.flatten(), zero_column, grid_v_ew.flatten(), grid_v_sn.flatten(), grid_v_ver.flatten()))
    #保存
    np.savetxt(output_filename_math_, data, delimiter=' ', header=header, comments='', fmt='%f')
    
    # 组合新数据 GS84
    grid_x_flat_processed = (grid_x/1 + 11031.6659) / 111.1951
    grid_y_flat_processed = (grid_y/1 + 2945.0435) / 89.1357
    data_ = np.column_stack((grid_x_flat_processed.flatten(), grid_y_flat_processed.flatten(), zero_column, grid_v_ew.flatten(),
                              grid_v_sn.flatten(), grid_v_ver.flatten(),zero_column,zero_column,zero_column))
    # 保存
    np.savetxt(output_filename_84_, data_, delimiter=' ', header=header, comments='', fmt='%f')
    # os.startfile(output_filename_)    

    return [grid_x, grid_y, grid_v_ew, grid_v_sn, grid_v_ver]

def interpolate_grid(args):
    i, grid_x_row, grid_y_row, X, Y, v_ew, v_sn, v_ver = args
    grid_v_ew_row = np.zeros_like(grid_x_row)
    grid_v_sn_row = np.zeros_like(grid_x_row)
    grid_v_ver_row = np.zeros_like(grid_x_row)
    for j in range(len(grid_x_row)):
        grid_v_ew_row[j] = griddata((X, Y), v_ew, (grid_x_row[j], grid_y_row[j]), method='nearest')
        grid_v_sn_row[j] = griddata((X, Y), v_sn, (grid_x_row[j], grid_y_row[j]), method='nearest')
        grid_v_ver_row[j] = griddata((X, Y), v_ver, (grid_x_row[j], grid_y_row[j]), method='nearest')
    return i, grid_v_ew_row, grid_v_sn_row, grid_v_ver_row

def parallel_interpolation(grid_x, grid_y, X, Y, v_ew, v_sn, v_ver):
    num_cores = min(cpu_count(), 16)  # 限制并行进程数为4
    pool = Pool(num_cores)
    results = []
    for i in range(grid_x.shape[0]):
        args = (i, grid_x[i, :], grid_y[i, :], X, Y, v_ew, v_sn, v_ver)
        results.append(pool.apply_async(interpolate_grid, (args,)))
    
    grid_v_ew = np.zeros_like(grid_x)
    grid_v_sn = np.zeros_like(grid_x)
    grid_v_ver = np.zeros_like(grid_x)
    
    for result in tqdm(results, desc="插值进度", unit="行"):
        i, grid_v_ew_row, grid_v_sn_row, grid_v_ver_row = result.get()
        grid_v_ew[i, :] = grid_v_ew_row
        grid_v_sn[i, :] = grid_v_sn_row
        grid_v_ver[i, :] = grid_v_ver_row

    pool.close()
    pool.join()

    return grid_v_ew, grid_v_sn, grid_v_ver
'''
@description: 绘图(速度场 断裂)
@Author: QiLan Gao
@Date: 2025-01-02 09:34:30
@return {*} null
@param {string} output_filename 格网文件数据(格式同 grid_date中的输出)
@param {string} output_image 绘图保存文件
@param {list} fault_data_math 读取的断层数据
'''
def draw_giid(output_filename,output_image,fault_data_math):
    quiver_scale=1
    quiver_width=0.002
    # 读取数据
    data = np.loadtxt(output_filename, skiprows=1)  # 跳过第一行头部
    X, Y, Zero, v_ew, v_sn, v_ver = data[:, 0], data[:, 1], data[:, 2], data[:, 3], data[:, 4], data[:, 5]

    # 计算颜色映射值
    magnitude = np.sqrt(v_ew**2 + v_sn**2)

    # 打印v_ew, v_sn的值范围，查看它们是否过小
    print(f"v_ew range: {np.min(v_ew)} to {np.max(v_ew)}")
    print(f"v_sn range: {np.min(v_sn)} to {np.max(v_sn)}")

    # 创建箭头图
    fig, ax = plt.subplots(figsize=(15, 10))

    fault_x = [point[0] for point in fault_data_math]
    fault_y = [point[1] for point in fault_data_math]

    # 断层插值成曲线 样条插值（Cubicspline Interpolation）
    tck = interpolate.splrep(fault_x, fault_y, s=0)
    xnew = np.linspace(min(fault_x), max(fault_x), 500)  # 新的 X 数据（更多的点）
    ynew = interpolate.splev(xnew, tck, der=0)  # 获取对应的 Y 值
    plt.plot(xnew, ynew, linestyle='-', linewidth=1.5, color='gray', label='Interpolated curve')
    # ax.plot(fault_x, fault_y, linestyle='-', linewidth=1.5, label="Fault Line (Math)", color='gray')

    q = ax.quiver(X, Y, v_ew, v_sn, magnitude, scale=quiver_scale,width=quiver_width, angles='xy', scale_units='xy',cmap='plasma')
    # q_v_ew = ax.quiver(X, Y, v_ew, Zero, scale=quiver_scale, width=quiver_width,color="blue", angles='xy', scale_units='xy')
    # q_v_sn = ax.quiver(X, Y, Zero, v_sn, scale=quiver_scale, width=quiver_width,color="blue", angles='xy', scale_units='xy')

        # 添加颜色条
    cbar = plt.colorbar(q, ax=ax, shrink=1, aspect=30)
    cbar.set_label('Velocity Magnitude')

    # 添加标题和标签
    ax.set_title("Surface Velocity Field")
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    # plt.colorbar(ax.quiver(X, Y, v_ew, v_sn, scale=quiver_scale, width=quiver_width,color="blue", label="2222222"))

    # 保存图像
    plt.savefig(output_image, dpi=300)
    # 显示图形
    plt.show()

def draw_comparison_velocity_fields(output_filename1, output_filename2, output_image, fault_data_math):
    quiver_scale=0.1
    quiver_width=0.002

    # 读取数据1
    data1 = np.loadtxt(output_filename1, skiprows=1)  # 跳过第一行头部
    X1, Y1, Zero1, v_ew1, v_sn1, v_ver1 = data1[:, 0], data1[:, 1], data1[:, 2], data1[:, 3], data1[:, 4], data1[:, 5]

    # 读取数据2
    data2 = np.loadtxt(output_filename2, skiprows=1)  # 跳过第一行头部
    X2, Y2, Zero2, v_ew2, v_sn2, v_ver2 = data2[:, 0], data2[:, 1], data2[:, 2], data2[:, 3], data2[:, 4], data2[:, 5]

    # 计算颜色映射值
    magnitude1 = np.sqrt(v_ew1**2 + v_sn1**2)

    # 创建箭头图
    fig, ax = plt.subplots(figsize=(15, 10))

    fault_x = [point[0] for point in fault_data_math]
    fault_y = [point[1] for point in fault_data_math]

    # 断层插值成曲线 样条插值（Cubicspline Interpolation）
    tck = interpolate.splrep(fault_x, fault_y, s=0)
    xnew = np.linspace(min(fault_x), max(fault_x), 500)  # 新的 X 数据（更多的点）
    ynew = interpolate.splev(xnew, tck, der=0)  # 获取对应的 Y 值
    plt.plot(xnew, ynew, linestyle='-', linewidth=1.5, color='gray', label='HaiYiuan Fault Line')

    # 绘制第一个速度场
    q1 = ax.quiver(X1, Y1, v_ew1, v_sn1,  scale=quiver_scale, width=quiver_width, angles='xy', scale_units='xy', color="red", alpha=0.6, label='S1e24N1e23')
    # cbar1 = plt.colorbar(q1, ax=ax, shrink=0.8, aspect=20)
    # cbar1.set_label('Velocity Magnitude')

    # 绘制第二个速度场
    q2 = ax.quiver(X2, Y2, v_ew2, v_sn2, scale=quiver_scale, width=quiver_width, angles='xy', scale_units='xy',color="blue", alpha=0.6, label='S1e19N1e20')


    # 添加标题和标签
    ax.set_title("Surface Velocity Field")
    ax.set_xlabel("X")
    ax.set_ylabel("Y")

    # 添加图例
    ax.legend()

    # 保存图像
    plt.tight_layout()
    plt.savefig(output_image, dpi=300)
    # 显示图形
    plt.show()


def draw_comparison_velocity_fields_one(output_filename1, output_image, fault_data_math):
    quiver_scale=0.1
    quiver_width=0.002

    # 读取数据1
    data1 = np.loadtxt(output_filename1, skiprows=1)  # 跳过第一行头部
    X1, Y1, Zero1, v_ew1, v_sn1, v_ver1 = data1[:, 0], data1[:, 1], data1[:, 2], data1[:, 3], data1[:, 4], data1[:, 5]

    # 计算颜色映射值
    magnitude1 = np.sqrt(v_ew1**2 + v_sn1**2)

    # 创建箭头图
    fig, ax = plt.subplots(figsize=(15, 10))

    fault_x = [point[0] for point in fault_data_math]
    fault_y = [point[1] for point in fault_data_math]

    # 断层插值成曲线 样条插值（Cubicspline Interpolation）
    tck = interpolate.splrep(fault_x, fault_y, s=0)
    xnew = np.linspace(min(fault_x), max(fault_x), 500)  # 新的 X 数据（更多的点）
    ynew = interpolate.splev(xnew, tck, der=0)  # 获取对应的 Y 值
    plt.plot(xnew, ynew, linestyle='-', linewidth=1.5, color='gray', label='HaiYiuan Fault Line')

    # 绘制第一个速度场
    q1 = ax.quiver(X1, Y1, v_ew1, v_sn1,  scale=quiver_scale, width=quiver_width, angles='xy', scale_units='xy', color="red", alpha=0.6, label='S1e24N1e23')
    # cbar1 = plt.colorbar(q1, ax=ax, shrink=0.8, aspect=20)
    # cbar1.set_label('Velocity Magnitude')

    # 添加标题和标签
    ax.set_title("Surface Velocity Field")
    ax.set_xlabel("X")
    ax.set_ylabel("Y")

    # 添加图例
    ax.legend()

    # 保存图像
    plt.tight_layout()
    plt.savefig(output_image, dpi=300)
    # 显示图形
    plt.show()

def draw_comparison_velocity_fields_gps(output_filename1, output_image, fault_data_math):
    quiver_scale=0.1
    quiver_width=0.002

    # 读取数据1
    data1 = np.loadtxt(output_filename1, skiprows=1)  # 跳过第一行头部
    X1, Y1, Zero1, v_ew1, v_sn1, v_ver1 = data1[:, 0], data1[:, 1], data1[:, 2], data1[:, 2], data1[:, 3], data1[:, 4]

    # 计算颜色映射值
    magnitude1 = np.sqrt(v_ew1**2 + v_sn1**2)

    # 创建箭头图
    fig, ax = plt.subplots(figsize=(15, 10))

    fault_x = [point[0] for point in fault_data_math]
    fault_y = [point[1] for point in fault_data_math]

    # 断层插值成曲线 样条插值（Cubicspline Interpolation）
    tck = interpolate.splrep(fault_x, fault_y, s=0)
    xnew = np.linspace(min(fault_x), max(fault_x), 500)  # 新的 X 数据（更多的点）
    ynew = interpolate.splev(xnew, tck, der=0)  # 获取对应的 Y 值
    plt.plot(xnew, ynew, linestyle='-', linewidth=1.5, color='gray', label='HaiYiuan Fault Line')

    # 绘制第一个速度场
    q1 = ax.quiver(X1, Y1, v_ew1, v_sn1,  scale=quiver_scale, width=quiver_width, angles='xy', scale_units='xy', color="red", alpha=0.6, label='S1e24N1e23')
    # cbar1 = plt.colorbar(q1, ax=ax, shrink=0.8, aspect=20)
    # cbar1.set_label('Velocity Magnitude')

    # 添加标题和标签
    ax.set_title("Surface Velocity Field")
    ax.set_xlabel("X")
    ax.set_ylabel("Y")

    # 添加图例
    ax.legend()

    # 保存图像
    plt.tight_layout()
    plt.savefig(output_image, dpi=300)
    # 显示图形
    plt.show()
''' 
@description: 读取断层 - 原始GS84数据
@Author: QiLan Gao
@Date: 2025-01-02 09:43:09
@return {*} fault_data_math 数学坐标系断层数据
@param {string} fault_path 断层文件
'''
def red_fault(fault_path):
    fault_data_GS84 , fault_data_math = [] , []
    with open(fault_path,"r") as f_data:
        f_datas = f_data.readlines()[1:]
        for line in f_datas:
            line_data=line.strip().split("  ")
            line_data_float = [float(line_data[0]),float(line_data[1])]
            fault_data_GS84.append(line_data_float)
            # fault_data_math.append([(line_data_float[0]*111.1951-11031.6659)*1000,(line_data_float[1]*89.1357-2945.0435)*1000])
            fault_data_math.append([(line_data_float[0]*111.1951-11031.6659),(line_data_float[1]*89.1357-2945.0435)])
    # grid_x_flat_processed = (grid_x/1000 + 11031.6659) / 111.1951
    # grid_y_flat_processed = (grid_y/1000 + 2945.0435) / 89.1357
    # print(fault_data_math)
    return fault_data_math


def read_gps_coords(fault_path):
    fault_data_GS84 , fault_data_math = [] , []
    with open(fault_path,"r") as f_data:
        f_datas = f_data.readlines()[1:]
        for line in f_datas:
            line_data=line.strip().split(",")
            line_data_float = [float(line_data[0]),float(line_data[1])]
            fault_data_GS84.append(line_data_float)
            # fault_data_math.append([(line_data_float[0]*111.1951-11031.6659)*1000,(line_data_float[1]*89.1357-2945.0435)*1000])
            fault_data_math.append([(line_data_float[0]*111.1951-11031.6659),(line_data_float[1]*89.1357-2945.0435)])
    # grid_x_flat_processed = (grid_x/1000 + 11031.6659) / 111.1951
    # grid_y_flat_processed = (grid_y/1000 + 2945.0435) / 89.1357
    # print(fault_data_math)
    return fault_data_math,fault_data_GS84

def read_gps_coords_math(fault_path):
    fault_data_GS84_nosort , fault_data_math_nosort = [] , []
    with open(fault_path,"r") as f_data:
        f_datas = f_data.readlines()[1:]
        for line in f_datas:
            line_data=line.strip().split(",")
            # line_data_float = [float(line_data[1]),float(line_data[2]),round(float(line_data[3]),4)]
            line_data_float = [float(line_data[0])/1,float(line_data[1])/1]
            fault_data_math_nosort.append(line_data_float)
            # fault_data_GS84_nosort.append([(line_data_float[0]*111.1951-11031.6659)*1000,(line_data_float[1]*89.1357-2945.0435)*1000])
            # fault_data_GS84_nosort.append([(line_data_float[0]/1000+11031.6659)/111.1951,(line_data_float[1]/1000+2945.0435)/89.1357])
            fault_data_GS84_nosort.append([(line_data_float[0]/1+11031.6659)/111.1951,(line_data_float[1]/1+2945.0435)/89.1357])
    fault_data_math = sorted(fault_data_math_nosort, key=lambda x: x[0])
    fault_data_GS84 = sorted(fault_data_GS84_nosort, key=lambda x: x[0])
    # grid_x_flat_processed = (grid_x/1000 + 11031.6659) / 111.1951
    # grid_y_flat_processed = (grid_y/1000 + 2945.0435) / 89.1357
    # print(fault_data_math)
    return fault_data_math,fault_data_GS84

'''
@description:  读取断层 - cubit+paraview 导出的数学坐标系断层数据
@Author: QiLan Gao
@Date: 2025-01-02 09:39:13
@return {list}  fault_data_math 数学坐标系断层数据
@param {string} fault_path 断层数据 csv
'''
def red_fault_cubit(fault_path):
    
    fault_data_GS84_nosort , fault_data_math_nosort = [] , []
    with open(fault_path,"r") as f_data:
        f_datas = f_data.readlines()[1:]
        for line in f_datas:
            line_data=line.strip().split(",")
            # line_data_float = [float(line_data[1]),float(line_data[2]),round(float(line_data[3]),4)]
            line_data_float = [float(line_data[1])/1000,float(line_data[2])/1000]
            fault_data_math_nosort.append(line_data_float)
            # fault_data_GS84_nosort.append([(line_data_float[0]*111.1951-11031.6659)*1000,(line_data_float[1]*89.1357-2945.0435)*1000])
            # fault_data_GS84_nosort.append([(line_data_float[0]/1000+11031.6659)/111.1951,(line_data_float[1]/1000+2945.0435)/89.1357])
            fault_data_GS84_nosort.append([(line_data_float[0]/1+11031.6659)/111.1951,(line_data_float[1]/1+2945.0435)/89.1357])
    fault_data_math = sorted(fault_data_math_nosort, key=lambda x: x[0])
    fault_data_GS84 = sorted(fault_data_GS84_nosort, key=lambda x: x[0])
    # grid_x_flat_processed = (grid_x/1000 + 11031.6659) / 111.1951
    # grid_y_flat_processed = (grid_y/1000 + 2945.0435) / 89.1357
    # print(fault_data_math)
    return fault_data_math


'''
@description: 得到新文件名 draw_ground//原有文件名_数据间隔.原拓展名
@Author: QiLan Gao
@Date: 2025-01-02 09:46:34
@return {string} 新文件名
@param {*} replace_data 数据间隔(km)
@param {*} user_data_interval_ 原文件名
'''
def replace_interval(replace_data,user_data_interval_):
    user_data_interval_da_='_'+str(user_data_interval_)+'km_'
    # out_replace_interval=r"draw_ground\\"+replace_data.replace("_", user_data_interval_da_, 1)
    out_replace_interval=replace_data.replace("_", user_data_interval_da_, 1)
    return out_replace_interval


'''
@description: main
@Author: QiLan Gao
@Date: 2025-01-02 09:49:06
'''
if __name__ == "__main__":

    # 地表pylith导出的文件Excel
    excel_filename= r"数据汇总\PoumianAndGorund_lock_elastic\ground_all.xlsx"
    num_sheet = 0  # 设置为None以读取最后一个工作表 
    # 改变分辨率后输出的文件 数学坐标系
    output_filename_math_path= r"spirt_py\output_result\draw_ground\\"
    output_filename_math = r"interpolated_data_math.txt" 
    output_filename_math2 = r"spirt_py\output_result\draw_ground\interpolated_20km_data_math_1921.txt"
    # 改变分辨率后输出的文件 GS84坐标系
    output_filename_84 = r"interpolated_data_GS84.txt" 
    # 得到图像文件
    output_image = r"spirt_py\output_result\interpolated_image.png"
    # 断层坐标 GS84 反演
    fault_path = r"spirt_py\output_result\Gmt_my_fault_HAIYU.dat"
    # 断层坐标 数学坐标系 cubit+paraview导出
    fault_path_cubit = r"spirt_py\output_result\HaiYuan_model_cubit_ground_cu.csv" 
    # 数据间隔 单位 千米
    user_data_interval = 70

    # 需要插值的GPS数据
    gps_coords_path = "spirt_py\output_result\剖面插值点数据.csv"
    output_gps_filename_84 = r"interpolated_gps_data_GS84.txt" 
    output_gps_filename_math = r"interpolated_gps_data_math.txt"
    output_gps_filename = [output_gps_filename_84,output_gps_filename_math]
    # 二者选其一
    # 使用断层坐标 GS84
    # fault_data_math = red_fault(fault_path)
    # 使用断层坐标 数学坐标系 cubit+paraview导出
    fault_data_math = red_fault_cubit(fault_path_cubit)

    # 读取GPS数据GS84坐标系
    # 得到改变分辨绿的网格 user_data_interval 计算时单位是米
    # grid_date(excel_filename,replace_interval(output_filename_math,user_data_interval),replace_interval(output_filename_84,user_data_interval),user_data_interval*1000)
    grid_data = grid_date(excel_filename,output_filename_math_path+replace_interval(output_filename_math,user_data_interval),output_filename_math_path+replace_interval(output_filename_84,user_data_interval),user_data_interval,num_sheet)
    
    # 对给定的 GPS 坐标进行插值，返回插值后的数据。
    interpolate_gps_points_main(gps_coords_path,output_filename_math_path,user_data_interval,grid_data,output_gps_filename_84,output_gps_filename_math)
    
    # 画图
    draw_giid(replace_interval(output_filename_math,user_data_interval),replace_interval(output_image,user_data_interval),fault_data_math)
    # 画两组数据对比
    # draw_comparison_velocity_fields(output_filename_math_path+replace_interval(output_filename_math,user_data_interval),output_filename_math2, output_image, fault_data_math)
    # 画一组数据
    # draw_comparison_velocity_fields_one(output_filename_math_path+replace_interval(output_filename_math,user_data_interval), output_image, fault_data_math)
    # 画GPS数据
    # draw_comparison_velocity_fields_gps(output_filename_math_path+replace_interval(output_gps_filename_math,user_data_interval), output_image, fault_data_math)


