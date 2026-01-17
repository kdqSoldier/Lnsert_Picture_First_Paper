'''
@Description: 按照指定间隔读取 Excel 文件中的每个 sheet，对每个 sheet 的数据进行坐标变换，然后保存到新的 Excel 文件中。
@Author: QiLan Gao
@Date: 2024-11-25 22:18:52
@LastEditTime: 2025-02-19 19:02:02
@LastEditors: QiLan Gao
'''
import pandas as pd
from openpyxl import Workbook

def save_to_excel(workbook, sheet_name, profile_coords, results):
    """
    将单个 sheet 的剖面点插值结果保存到 Excel 中。
    :param workbook: 打开的 Workbook 对象
    :param sheet_name: 当前 sheet 名称
    :param profile_coords: 剖面点坐标 [(x, y), ...]
    :param results: 插值结果字典 (包含多个属性列)
    """
    sheet = workbook.create_sheet(title=sheet_name)
    # 写入表头
    sheet.append(["X", "Y", "SN_速率", "ea_速率", "垂直速率"])
    for i, (x, y) in enumerate(profile_coords):
        sheet.append([
            f"{x:.2f}", f"{y:.2f}",
            f"{results['SN_速率'][i]:.3f}",
            f"{results['ea_速率'][i]:.3f}",
            f"{results['垂直速率'][i]:.3f}"
        ])

def process_sheet(sheet_name, grid_data, workbook):
    print(f"正在处理 sheet: {sheet_name} ...")
    
    # 对数据执行坐标变换操作
    grid_data.iloc[:, 0] = (grid_data.iloc[:, 0] ) + 11031.6659  # 第一列: 除以1000后加常数
    grid_data.iloc[:, 1] = (grid_data.iloc[:, 1] ) + 2945.0435  # 第二列: 除以1000后加常数
    grid_data.iloc[:, 0] = grid_data.iloc[:, 0] / 111.1951  # 第一列除以111.1951
    grid_data.iloc[:, 1] = grid_data.iloc[:, 1] / 89.1357  # 第二列除以89.1357
    
    # 保存处理后的结果到新的 Excel sheet 中
    grid_data.to_excel(workbook, sheet_name=sheet_name, index=False)

# === 主函数逻辑 ===
# 输入 Excel 文件和剖面坐标文件
excel_filename = "数据汇总\PoumianAndGorund_lock_elastic\poumian_all.xlsx"  # 替换为实际格网文件名
profile_coords_file = "profile_coordinates.txt"  # 替换为实际剖面点文件名
output_excel_file = "profile_interpolation_ground.xlsx"  # 保存结果的文件名
print(2)
# 读取 Excel 文件中所有 sheet
sheets = pd.read_excel(excel_filename, sheet_name=None,header=None)  # 每个 sheet 独立加载
sheet_names = list(sheets.keys())  # 获取所有 sheet 的名称

# 倒序每隔 10 个读取
selected_sheet_names = sheet_names[::-1][::1]  # 从最后开始倒序每隔10个
print(3)

# 创建一个新的 Excel 文件来保存结果
output_excel_file = "profile_interpolation_ground.xlsx"  # 保存结果的文件名
with pd.ExcelWriter(output_excel_file, engine='xlsxwriter',) as workbook:
    # 假设 selected_sheet_names 是你需要处理的sheet名列表
    for sheet_name in selected_sheet_names:
        grid_data = sheets[sheet_name]
        process_sheet(sheet_name, grid_data, workbook)

print(f"结果已保存到 {output_excel_file}")
