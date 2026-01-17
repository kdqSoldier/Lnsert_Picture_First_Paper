import numpy as np
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
import time
import matplotlib.pyplot as plt
import os

def calculate_strain_rate(data, x_col='X', y_col='Y', vx_col='VX', vy_col='VY', window_size=3):
    """
    计算应变率场（二维平面）
    
    参数:
        data (DataFrame): 输入数据 (X, Y, VX, VY)
        x_col, y_col (str): 坐标列名
        vx_col, vy_col (str): 速度分量列名
        window_size (int): 计算局部应变率的邻域窗口大小（奇数，如3, 5, ...）
    
    返回:
        DataFrame: 包含应变率分量 (exx, eyy, exy) 和主应变率 (e1, e2, theta) 的结果
    """
    # 确保窗口大小是奇数
    if window_size % 2 == 0:
        window_size += 1
    half_win = window_size // 2
    
    # 初始化结果列
    result = data.copy()
    # result['exx'] = np.nan  # ∂Vx/∂x
    # result['eyy'] = np.nan  # ∂Vy/∂y
    # result['exy'] = np.nan  # 0.5*(∂Vx/∂y + ∂Vy/∂x)
    # result['e1'] = np.nan   # 最大主应变率
    # result['e2'] = np.nan   # 最小主应变率
    # result['theta'] = np.nan  # 主方向角度（度）
    #     # 在返回结果前将 gs_we 和 gs_sn 插入为前两列
    # result.insert(0, "gs_sn", gs_sn)
    # result.insert(0, "gs_we", gs_we)
    # data['VX'] = data['VX'] * 3.17e-11  # mm/yr → m/s
    # data['VY'] = data['VY'] * 3.17e-11
    # data["X"] = (data["X"]+11031.6659)/111.1951
    # data["Y"] = (data["Y"]+2945.0435)/89.135
    result['gs_ew'] = (data["X"]+11031.6659)/111.1951
    result['gs_sn'] = (data["Y"]+2945.0435)/89.135
    # data["X"] = data["X"] * 111.1951- 11031.6659 # km → m
    # data["Y"] = data["Y"] * 89.1357 - 2945.0435
    # 获取坐标和速度数组
    x = data[x_col].values
    y = data[y_col].values
    vx = data[vx_col].values
    vy = data[vy_col].values

    # # 计算应变率（多线程）
    # def process_point(i):
    #     # 找到邻域内的点
    #     x0, y0 = x[i], y[i]
    #     dist = np.sqrt((x - x0)**2 + (y - y0)**2)
    #     indices = np.argsort(dist)[:window_size]  # 最近的 window_size 个点
        
    #     # 提取邻域内的坐标和速度
    #     x_win = x[indices]
    #     y_win = y[indices]
    #     vx_win = vx[indices]
    #     vy_win = vy[indices]
        
    #     # 最小二乘拟合速度梯度 (VX = a + b*x + c*y, VY = d + e*x + f*y)
    #     A = np.column_stack([np.ones_like(x_win), x_win - x0, y_win - y0])
    #     coeff_vx, _, _, _ = np.linalg.lstsq(A, vx_win, rcond=None)
    #     coeff_vy, _, _, _ = np.linalg.lstsq(A, vy_win, rcond=None)
        
    #     # 应变率分量
    #     dvx_dx = coeff_vx[1]  # ∂Vx/∂x
    #     dvy_dy = coeff_vy[2]   # ∂Vy/∂y
    #     dvx_dy = coeff_vx[2]  # ∂Vx/∂y
    #     dvy_dx = coeff_vy[1]  # ∂Vy/∂x
        
    #     exx = dvx_dx
    #     eyy = dvy_dy
    #     exy = 0.5 * (dvx_dy + dvy_dx)
        
    #     # 主应变率和方向
    #     e_mean = 0.5 * (exx + eyy)
    #     e_diff = 0.5 * np.sqrt((exx - eyy)**2 + 4 * exy**2)
    #     e1 = e_mean + e_diff  # 最大主应变率
    #     e2 = e_mean - e_diff  # 最小主应变率
    #     theta = 0.5 * np.arctan2(2 * exy, exx - eyy) * 180 / np.pi  # 角度（度）
        
    #     return exx, eyy, exy, e1, e2, theta
    
    # # 多线程计算
    # with ThreadPoolExecutor() as executor:
    #     results = list(executor.map(process_point, range(len(data))))
    
    # # 填充结果
    # for i, (exx, eyy, exy, e1, e2, theta) in enumerate(results):
    #     result.at[i, 'exx'] = exx
    #     result.at[i, 'eyy'] = eyy
    #     result.at[i, 'exy'] = exy
    #     result.at[i, 'e1'] = e1
    #     result.at[i, 'e2'] = e2
    #     result.at[i, 'theta'] = theta
    

    
    return result


def plot_strain_rate(result, output_dir="strain_rate_plots"):
    """
    绘制应变率场图（剪切应变率和主应变率）
    
    参数:
        result (DataFrame): 包含应变率计算结果的数据
        output_dir (str): 图片保存目录
    """
    os.makedirs(output_dir, exist_ok=True)
    
    x = result['gs_ew'].values
    y = result['gs_sn'].values
    exy = result['exy'].values
    e1 = result['e1'].values
    e2 = result['e2'].values
    
    # 1. 绘制剪切应变率 (exy) 热图
    plt.figure(figsize=(10, 8))
    # 使用 tricontourf 对散点数据内插并绘制填色图，levels 表示插值等级，可根据数据调整
    contour = plt.tricontourf(x, y, exy, levels=100, cmap='coolwarm')
    plt.colorbar(contour, label='Shear Strain Rate (exy)')
    plt.xlabel('X')
    plt.ylabel('Y')
    plt.title('Shear Strain Rate Heatmap')
    plt.savefig(os.path.join(output_dir, 'shear_strain_rate_heatmap.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 2. 绘制最大主应变率 (e1)
    plt.figure(figsize=(10, 8))
    plt.scatter(x, y, c=e1, cmap='viridis', s=10, alpha=0.8)
    plt.colorbar(label='Maximum Principal Strain Rate (e1)')
    plt.xlabel('X')
    plt.ylabel('Y')
    plt.title('Maximum Principal Strain Rate Field')
    plt.savefig(os.path.join(output_dir, 'max_principal_strain_rate.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 3. 绘制最小主应变率 (e2)
    plt.figure(figsize=(10, 8))
    plt.scatter(x, y, c=e2, cmap='viridis', s=10, alpha=0.8)
    plt.colorbar(label='Minimum Principal Strain Rate (e2)')
    plt.xlabel('X')
    plt.ylabel('Y')
    plt.title('Minimum Principal Strain Rate Field')
    plt.savefig(os.path.join(output_dir, 'min_principal_strain_rate.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"应变率场图已保存至目录: {output_dir}")


def save_target_sheet(input_file, target_sheet, output_file):
    # 使用 openpyxl 引擎读取 Excel 文件
    excel_file = pd.ExcelFile(input_file, engine='openpyxl')
    if target_sheet in excel_file.sheet_names:
        # 读取指定的 sheet，不使用文件中的表头（header=None），后面可根据需求分配新的列名
        df = pd.read_excel(input_file, sheet_name=target_sheet, header=None, engine='openpyxl')
        
        # 根据需要分配新的列名
        # 示例中假设该 sheet 包含6列
        df.columns = ["X", "Y", "Z", "VX", "VY", "VZ"]
        
        # 保存该 sheet 到新的 Excel 文件中
        df.to_excel(output_file, index=False)
        print(f"目标 sheet【{target_sheet}】已保存至 {output_file}")
    else:
        print(f"在文件【{input_file}】中未找到 sheet【{target_sheet}】")
        

def save_for_gmt(result, output_dir="draw_output"):
    """
    将应变率结果保存为GMT兼容格式（.xyz文件）
    格式：X Y exx eyy exy e1 e2 theta
    注意：X 和 Y 列不使用科学计数法，其余列使用科学计数法。
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # 提取需要保存的列
    gmt_data = result[['gs_ew', 'gs_sn', 'exx', 'eyy', 'exy', 'e1', 'e2', 'theta']].copy()
    
    
    # 对 X 和 Y 列使用普通小数格式（例如保留6位小数）
    # gmt_data['X'] = gmt_data['X'].apply(lambda x: f"{x:.6f}")
    # gmt_data['Y'] = gmt_data['Y'].apply(lambda x: f"{x:.6f}")
    gmt_data['gs_ew'] = gmt_data['gs_ew'].apply(lambda x: f"{x:.6f}")
    gmt_data['gs_sn'] = gmt_data['gs_sn'].apply(lambda x: f"{x:.6f}")
    
    # # 对其他列使用科学计数法
    # for col in ['exx', 'eyy', 'exy', 'e1', 'e2', 'theta']:
    #     gmt_data[col] = gmt_data[col].apply(lambda x: f"{x:.6e}")
    
    # 保存所有应变率分量到一个文件
    gmt_data.to_csv(
        os.path.join(output_dir, "strain_rate.xyz"),
        sep='\t', 
        header=False, 
        index=False
    )
    
    # 可选：单独保存剪切应变率，X和Y仍使用普通格式，其余列使用科学计数法
    shear_data = result[['gs_ew', 'gs_sn', 'exy']].copy()
    shear_data['gs_ew'] = shear_data['gs_ew'].apply(lambda x: f"{x:.6f}")
    shear_data['gs_sn'] = shear_data['gs_sn'].apply(lambda x: f"{x:.6f}")
    # shear_data['exy'] = shear_data['exy'].apply(lambda x: f"{x:.6e}")
    shear_data.to_csv(
        os.path.join(output_dir, "shear_strain_rate.xyz"),
        sep='\t', header=False, index=False
    )
    
    # 单独保存最大主应变率
    max_principal = result[['gs_ew', 'gs_sn', 'e1']].copy()
    max_principal['gs_ew'] = max_principal['gs_ew'].apply(lambda x: f"{x:.6f}")
    max_principal['gs_sn'] = max_principal['gs_sn'].apply(lambda x: f"{x:.6f}")
    # max_principal['e1'] = max_principal['e1'].apply(lambda x: f"{x:.6e}")
    max_principal.to_csv(
        os.path.join(output_dir, "max_principal_strain_rate.xyz"),
        sep='\t', header=False, index=False
    )
    
    print(f"GMT格式数据已保存至目录: {output_dir}")

def save_for_gmt_two(result, output_dir="draw_output"):
    """
    将应变率结果保存为GMT兼容格式（.xyz文件）
    格式：X Y exx eyy exy e1 e2 theta
    注意：X 和 Y 列不使用科学计数法，其余列使用科学计数法。
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # 提取需要保存的列
    gmt_data = result[['gs_ew', 'gs_sn','VX','VY']].copy()
    
    
    # 对 X 和 Y 列使用普通小数格式（例如保留6位小数）
    # gmt_data['X'] = gmt_data['X'].apply(lambda x: f"{x:.6f}")
    # gmt_data['Y'] = gmt_data['Y'].apply(lambda x: f"{x:.6f}")
    gmt_data['gs_ew'] = gmt_data['gs_ew'].apply(lambda x: f"{x:.6f}")
    gmt_data['gs_sn'] = gmt_data['gs_sn'].apply(lambda x: f"{x:.6f}")
    
    # # 对其他列使用科学计数法
    # for col in ['exx', 'eyy', 'exy', 'e1', 'e2', 'theta']:
    #     gmt_data[col] = gmt_data[col].apply(lambda x: f"{x:.6e}")
    
    # 保存所有应变率分量到一个文件
    gmt_data.to_csv(
        os.path.join(output_dir, "strain_rate.xyz"),
        sep='\t', 
        header=False, 
        index=False
    )
    
    # 可选：单独保存剪切应变率，X和Y仍使用普通格式，其余列使用科学计数法
    shear_data = result[['gs_ew', 'gs_sn', 'exy']].copy()
    shear_data['gs_ew'] = shear_data['gs_ew'].apply(lambda x: f"{x:.6f}")
    shear_data['gs_sn'] = shear_data['gs_sn'].apply(lambda x: f"{x:.6f}")
    # shear_data['exy'] = shear_data['exy'].apply(lambda x: f"{x:.6e}")
    shear_data.to_csv(
        os.path.join(output_dir, "shear_strain_rate.xyz"),
        sep='\t', header=False, index=False
    )
    
    # 单独保存最大主应变率
    max_principal = result[['gs_ew', 'gs_sn', 'e1']].copy()
    max_principal['gs_ew'] = max_principal['gs_ew'].apply(lambda x: f"{x:.6f}")
    max_principal['gs_sn'] = max_principal['gs_sn'].apply(lambda x: f"{x:.6f}")
    # max_principal['e1'] = max_principal['e1'].apply(lambda x: f"{x:.6e}")
    max_principal.to_csv(
        os.path.join(output_dir, "max_principal_strain_rate.xyz"),
        sep='\t', header=False, index=False
    )
    
    print(f"GMT格式数据已保存至目录: {output_dir}")

if __name__ == "__main__":
    input_file = r"数据汇总\PoumianAndGorund_lock_elastic\ground_all.xlsx"
    # target_sheet = "S1e19N1e21_500.0_498.0"
    target_sheet = "Lock10_10.0_8.0"
    output_file = r"strain_rate_plots\last_sheet.xlsx"
    save_target_sheet(input_file, target_sheet, output_file)

    input_file = output_file
    output_file = r"strain_rate_plots\strain_rate_field.xlsx"
    excel_file = pd.ExcelFile(input_file, engine='openpyxl')
    last_sheet = excel_file.sheet_names[-1]
    data = pd.read_excel(input_file, sheet_name=last_sheet, engine='openpyxl')  
    
    # 2. 计算应变率场
    print("开始计算应变率场...")
    start_time = time.time()
    result = calculate_strain_rate(data, window_size=12)  # 调整窗口大小
    print(f"计算完成，耗时 {time.time() - start_time:.2f} 秒")
    
    # 3. 保存结果
    result.to_excel(output_file, index=False)
    print(f"结果已保存至 {output_file}")

    # 新功能：筛选指定经纬度范围的数据并保存到新的Excel
    # 例如：筛选经度在 min_lon 到 max_lon，纬度在 min_lat 到 max_lat 范围内的数据
    min_lon = 101  # 根据实际需求设定
    max_lon = 108
    min_lat = 33.5
    max_lat = 40

# # lon_min, lon_max = 101.5, 107.5
# # lat_min, lat_max = 34, 39.5

    filtered = result[(result['gs_ew'] >= min_lon) & (result['gs_ew'] <= max_lon) &
                      (result['gs_sn'] >= min_lat) & (result['gs_sn'] <= max_lat)]
    filtered_output_file = r"strain_rate_plots\strain_rate_field_filtered_EET.xlsx"
    filtered.to_excel(filtered_output_file, index=False)
    print(f"过滤后的数据已保存至 {filtered_output_file}")
    
    save_for_gmt(result,output_dir="strain_rate_plots")
    # 4. 绘制应变率场图
    plot_strain_rate(result)
