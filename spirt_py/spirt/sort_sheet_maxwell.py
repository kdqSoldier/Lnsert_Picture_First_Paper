'''
@Description: 
@Author: QiLan Gao
@Date: 2025-03-11 16:44:43
@LastEditTime: 2025-03-17 10:57:22
@LastEditors: QiLan Gao
'''
import re
import os
import pandas as pd

# 输入Excel文件路径
# input_excel = r"数据汇总\PoumianAndGorund_lowercrust_diffmaxwell\poumian_all.xlsx"
input_excel = r"数据汇总\PoumianAndGorund_uppermantle_diffmaxwell\poumian_all.xlsx"


# 打开Excel文件，获取所有sheet名称
excel_file = pd.ExcelFile(input_excel)
sheet_names = excel_file.sheet_names

def parse_coefficients(sheet_name):
    """
    解析sheet名称中粘滞系数信息，sheet名称格式：
    S5e21N5e18_501.0_500.0
    返回：(s_coeff, n_coeff) 例如：(5e21, 5e18)
    """
    m = re.match(r"^S(\d+e\d+)N(\d+e\d+)_", sheet_name)
    if m:
        s_coeff = float(m.group(1))
        n_coeff = float(m.group(2))
        return s_coeff, n_coeff
    else:
        return None, None

# 分别存储含有S和N系数的元组列表
# 修改: 存储 s 和 n 两个系数，便于二级排序
s_sheets = []
n_sheets = []
for sheet in sheet_names:
    s_coeff, n_coeff = parse_coefficients(sheet)
    if s_coeff is not None:
        s_sheets.append((sheet, s_coeff, n_coeff))
        n_sheets.append((sheet, n_coeff, s_coeff))

# 对于S系数排序，当S系数相同时，按照N系数降序排序
s_sheets_sorted = sorted(s_sheets, key=lambda x: (x[1], x[2]))
# 对于N系数排序，先按N系数降序，当N系数相同时，按S系数升序排序
n_sheets_sorted = sorted(n_sheets, key=lambda x: (x[1], x[2]))

# 定义输出Excel路径
output_S = r"数据汇总\PoumianAndGorund_uppermantle_diffmaxwell\Smaxwell_sort.xlsx"
output_N = r"数据汇总\PoumianAndGorund_uppermantle_diffmaxwell\Nmaxwell_sort.xlsx"

# 根据排序后的sheet顺序写入新的Excel文件
with pd.ExcelWriter(output_S) as writer:
    for sheet, coeff, _ in s_sheets_sorted:
        df = pd.read_excel(excel_file, sheet_name=sheet,header=None)
        df.to_excel(writer, sheet_name=sheet, index=False)
        print(f"已写入sheet: {sheet} (S系数: {coeff})")

with pd.ExcelWriter(output_N) as writer:
    for sheet, coeff, _ in n_sheets_sorted:
        df = pd.read_excel(excel_file, sheet_name=sheet,header=None)
        df.to_excel(writer, sheet_name=sheet, index=False)
        print(f"已写入sheet: {sheet} (N系数: {coeff})")

print("排序完成，结果Excel文件已生成。")