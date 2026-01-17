'''
@Description: 
@Author: QiLan Gao
@Date: 2025-03-28 11:46:41
@LastEditTime: 2025-03-28 17:13:21
@LastEditors: QiLan Gao
'''
import pygmt
import os
import matplotlib.colors as mcolors
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from numba import jit
from tqdm import tqdm  # 进度条

colors = [(1, 1, 1), (0.6,0.6,0.6)]  # 白 -> 灰
cmap_name = 'white_to_gray'
white_to_gray = mcolors.LinearSegmentedColormap.from_list(cmap_name, colors)

def red_fault_cubit(fault_path):
    fault_data_GS84_nosort, fault_data_math_nosort = [], []
    with open(fault_path, "r") as f_data:
        f_datas = f_data.readlines()[1:]
        for line in f_datas:
            line_data = line.strip().split(",")
            line_data_float = [float(line_data[1]), float(line_data[2])]
            fault_data_math_nosort.append(line_data_float)
            fault_data_GS84_nosort.append([(line_data_float[0]/1000 + 11031.6659) / 111.1951, 
                                           (line_data_float[1]/1000 + 2945.0435) / 89.1357])
    fault_data_math = sorted(fault_data_math_nosort, key=lambda x: x[0])
    fault_data_GS84 = sorted(fault_data_GS84_nosort, key=lambda x: x[0])
    return fault_data_math, fault_data_GS84

def export_cpt(colors, color_name, n_segments=256):
    cmap = mcolors.LinearSegmentedColormap.from_list(color_name, colors)
    outfile = color_name + ".cpt"
    fractions = np.linspace(0, 1, n_segments)
    values = np.linspace(0, 1, n_segments)
    
    with open(outfile, "w") as f:
        for i in range(n_segments - 1):
            start_val, end_val = values[i], values[i+1]
            r0, g0, b0, _ = cmap(fractions[i])
            r1, g1, b1, _ = cmap(fractions[i+1])
            r0, g0, b0 = int(r0 * 255), int(g0 * 255), int(b0 * 255)
            r1, g1, b1 = int(r1 * 255), int(g1 * 255), int(b1 * 255)
            f.write(f"{start_val:.6f}\t{r0}\t{g0}\t{b0}\t{end_val:.6f}\t{r1}\t{g1}\t{b1}\n")
    print(f"已生成 CPT 文件：{outfile}")

# 生成 white_to_gray CPT 文件
export_cpt([(1, 1, 1), (0.6, 0.6, 0.6)], "white_to_gray")

# 初始化 PyGMT
fig = pygmt.Figure()
pygmt.config(MAP_FRAME_TYPE="fancy", FONT_TAG="12p,Times-Roman", FONT_ANNOT_PRIMARY="12p,Times-Roman,black")
latloin = [101.5, 107.5, 34, 39.5]

# 1. 绘制地形图
print("绘制地形图...")
fig.grdimage(grid="earth_relief_15s.grd", region=latloin, frame=["a1f1", "WSen"], cmap="white_to_gray.cpt", shading="+a-45+nt0.2+m0")

# 2. 读取数据
print("读取数据...")
df = pd.read_csv("D:/ProJect/Python/Lnsert_Picture_First_Paper/draw_output/last_sheet2.eun_strain_rotation.XYZ", 
                 sep='\s+', names=["lon", "lat", "value"])

# 3. 计算分块并显示进度条
print("数据分块处理中...")
grid_spacing = 0.005

@jit(nopython=True)
def fast_bin_calc(lon, lat, grid_spacing):
    lon_bin = np.floor(lon / grid_spacing) * grid_spacing
    lat_bin = np.floor(lat / grid_spacing) * grid_spacing
    return lon_bin, lat_bin

df["lon_bin"], df["lat_bin"] = fast_bin_calc(df["lon"].values, df["lat"].values, grid_spacing)

# 显示 groupby 进度
print("计算网格平均值...")
tqdm.pandas(desc="网格均值计算")
df_mean = df.groupby(["lon_bin", "lat_bin"], as_index=False)["value"].mean().progress_apply(lambda x: x)

# 4. 进行插值
print("进行插值...")
pygmt.surface(data=df_mean, outgrid="raw.nc", region=latloin, spacing=grid_spacing)

# 5. 绘制数据
print("绘制数据...")
fig.grdimage(grid="raw.nc", region=latloin, cmap="polar",  transparency=50)

# 6. 读取断层数据
print("读取断层数据...")
fault_path_cubit = r"draw_output\HaiYuan_model_cubit_ground_cu.csv"
fault_data_math, fault_data_GS84 = red_fault_cubit(fault_path_cubit)

# # 7. 绘制断层线
# print("绘制断层线...")
# fig.plot(fault_data_GS84, pen="1.0p,orange --")
fig.colorbar(
    cmap="polar",  # -C 对应参数
    position="x7.5c/-1c+w12c/0.2c+jTC+h",  # -D 对应参数
    frame=["af"],  # -B 对应参数
)


# 8. 保存并打开结果
print("保存图像...")
fig.savefig("strain.png")
os.startfile("strain.png")
# print("绘制完成！")
