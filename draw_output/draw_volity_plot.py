'''
@Description: 
@Author: QiLan Gao
@Date: 2025-06-17 11:31:24
@LastEditTime: 2025-11-15 12:36:21
@LastEditors: QiLan Gao
'''
# -*- coding: utf-8 -*-
import numpy as np
import pygmt
import pandas as pd
import os
import read_file
from scipy.interpolate import griddata

os.environ["GMT_VERBOSE"] = "d"

def read_data(file_path):
    """
    读取数据文件，返回 DataFrame
    """
    df = pd.read_csv(file_path, sep=r"\s+")
    return df

def draw_inset(fig, region1, region2,myelevation):
    """
    在主图中添加 inset 图
    region1: 主图区域
    region2: 研究区域
    """
    with fig.inset(
        position="jTR+w7.00c/4.0c+o-0.24c/0.015c",
        margin=0
    ):


        pygmt.config(
            MAP_FRAME_TYPE="inside",
            FONT_TAG="2p",
            FONT_ANNOT_PRIMARY="8p,Times-Roman",
            MAP_ANNOT_OFFSET_PRIMARY ="2P" 
        )
        # inset 图内容
        fig.grdimage(
            grid="earth_relief_01m.grd",
            region=region1,
            projection="M?", 
            shading=True,
            cmap=myelevation,
            frame=["a8,3.5", "WSlb"],
            transparency=60,
        )

        # 添加文字
        fig.text(x=90, y=33, text="Tibetan Plateau", font="10p,Times-Roman,black", fill="white",)
        # 红框区域
        region = region2
        rectangle = [[region2[0], region2[2], region2[1], region2[3]]]
        # 添加红框
        fig.plot(
            data=[[region2[0], region2[2], region2[1], region2[3]]] , 
            style="r+s", 
            pen="2p,red", 
            close=True,
        )


def data_class(df,vn_name="v_east(mm/yr)", ve_name="v_north(mm/yr)",station=None):
    # ep_data_name = r"epc\VENall.csv"
    data = pd.DataFrame()  
    data["lon"] = df["lon"]
    data["lat"] = df["lat"]
    data["dx"] = df[vn_name]
    data["dy"] = df[ve_name]
    if station!=None:
        data["station"] = df["station"]

    return data


def interp_velocity_to_grid(datadf, dlon=0.25, dlat=0.12, method="nearest", fill_value=np.nan):
    """
    极简：把散点 (lon,lat,ve,vn) 插值成均匀网格，并返回扁平表（lon,lat,ve,vn）

    method: 'linear' | 'nearest' | 'cubic'（2D上 cubic 要求更密集点，常用 linear/nearest）
    """
    # 1) 网格坐标
    west, east = float(datadf["lon"].min()), float(datadf["lon"].max())
    south, north = float(datadf["lat"].min()), float(datadf["lat"].max())
    lons = np.arange(west, east + 1e-12, dlon)
    lats = np.arange(south, north + 1e-12, dlat)
    LON, LAT = np.meshgrid(lons, lats)

    # 2) 散点 → 网格插值
    pts = datadf[["lon", "lat"]].to_numpy()
    ve_grid = griddata(pts, datadf["Ve"].to_numpy(), (LON, LAT), method=method, fill_value=fill_value)
    vn_grid = griddata(pts, datadf["Vn"].to_numpy(), (LON, LAT), method=method, fill_value=fill_value)

    # 3) 扁平化输出（datadf 风格）
    grid_df = pd.DataFrame({
        "lon": LON.ravel(),
        "lat": LAT.ravel(),
        "Ve":  ve_grid.ravel(),
        "Vn":  vn_grid.ravel(),
    })

    return grid_df


def mpl_cmap_to_cpt(cmap, vmin=0, vmax=1, n=256, filename="custom.cpt"):
    """
    把 matplotlib colormap 转换为 GMT CPT 文件
    cmap : matplotlib colormap 对象
    vmin, vmax : 数值范围
    n : 采样点数
    filename : 输出 cpt 文件路径
    """
    values = np.linspace(vmin, vmax, n)
    colors = cmap(values)[:, :3] * 255  # RGB (0-255)

    with open(filename, "w") as f:
        for i in range(n-1):
            r1, g1, b1 = colors[i]
            r2, g2, b2 = colors[i+1]
            f.write(f"{values[i]} {r1:.0f} {g1:.0f} {b1:.0f} "
                    f"{values[i+1]} {r2:.0f} {g2:.0f} {b2:.0f}\n")
        # CPT 文件结束标志
        f.write("B 0 0 0\n")
        f.write("F 255 255 255\n")
        f.write("N 80 80 80\n")

# 例子：你的 white_to_gray
import matplotlib.colors as mcolors
colors = [(1,1,1), (0.9,0.9,0.9)]
white_to_gray = mcolors.LinearSegmentedColormap.from_list("white_to_gray", colors)




def fix_opposite_direction(data, data_v2, method="replace"):
    """
    对比 data 和 data_v2，把方向相反的点处理一下
    method: "remove" 或 "replace"
    """
    # 计算方向点积，方向相反则点积为负
    dot = data["Ve"] * data_v2["Ve"] + data["Vn"] * data_v2["Vn"]
    mask_opposite = dot < 0

    if method == "remove":
        # 剔除方向相反的点
        data_fixed = data[~mask_opposite].reset_index(drop=True)
    elif method == "replace":
        # 用右侧点（假设右侧点是下一个点）方向替换
        data_fixed = data.copy()
        for idx in data.index[mask_opposite]:
            if idx + 1 < len(data):
                data_fixed.at[idx, "Ve"] = data.at[idx + 1, "Ve"]
                data_fixed.at[idx, "Vn"] = data.at[idx + 1, "Vn"]
            # 如果是最后一个点，可以用左侧点或直接不变
    else:
        raise ValueError("method 只能是 'remove' 或 'replace'")
    return data_fixed

def draw_pygmt():

    # # 速度场数据
    datadf =read_file.read_ground_PYandname(r'strain_rate_plots\et_ground_NEW.txt')
    grid_datadf=interp_velocity_to_grid(datadf)
    data = data_class(grid_datadf,"Ve", "Vn",station=None)
    # D:\OMEN_data\project\python\Lnsert_Picture_First_Paper\strain_rate_plots\maxwell_ground_NEW.txt
    
    datadf_v2 =read_file.read_ground_PYandname(r'strain_rate_plots\maxwell_ground_NEW.txt')
    grid_datadf_v2=interp_velocity_to_grid(datadf_v2)
    data_v2 = data_class(grid_datadf_v2,"Ve", "Vn",station=None)
    # data_fixed = fix_opposite_direction(data, data_v2, method="replace")

    # data_diff = data
    # data_diff["dx"] = (data_v2["dx"] - data["dx"])
    # data_diff["dy"] = (data_v2["dy"] - data["dy"])
    # threshold = 2
    # mask = (data_diff["dx"].abs() < threshold) & (data_diff["dy"].abs() < threshold)
    # data_diff = data_diff[mask].reset_index(drop=True)


    velo_size =0.3

    # 区域与投影设置
    # region = [min(data["lon"])-1,max(data["lon"])+0.5 ,min(data["lat"])-1 ,max(data["lat"])+0.5 ]
    # 大区域
    region =[101.5,107.5,34,39]
    # region =[101.5,108.5,34,38.5]
    projection = "M20c"
    # gmt makecpt -Celevation -T-0/6000/10
    # 创建色标，规定色标范围
    # myelevation = pygmt.makecpt(
    #     cmap="elevation", 
    #     series=[600, 5000, 10], 
    #     continuous=True
    # )
    mpl_cmap_to_cpt(white_to_gray, vmin=0, vmax=1, filename=r"draw_output\white_to_gray.cpt")
    myelevation = r"draw_output\white_to_gray.cpt"
    myelevation = pygmt.makecpt(
        cmap=myelevation, 
        series=[500, 5000, 10], 
        continuous=True
    )
    #============================================
    # 创建图形对象
    #============================================
    fig = pygmt.Figure()
    # 配置全局字体、边框样式
    pygmt.config(
        MAP_FRAME_TYPE="fancy",
        FONT_TAG="10p,Times-Roman",
        FONT_ANNOT_PRIMARY="10p,Times-Roman,black",
    )

    #============================================
    # 地形背景图 + 光照
    #============================================
    fig.grdimage(
        grid="earth_relief_15s.grd",  # 本地文件或 @earth_relief_15s
        region=region,
        projection=projection,
        shading="+a135+nt0.2+m0",  # 模拟 I+a-45+nt0.2+m0
        cmap=myelevation,
        frame=["xaf1f0.5", "WseN","yaf1f0.5"],
        # transparency=0,
    )


    #============================================
    # 断层线
    #============================================
    
    fig.plot(data=r"draw_output\fault_all_china.dat", pen="0.8p,GRAY60",transparency=100)


    #============================================
    # 海原断层
    #============================================
    # 显示图形
    data_fault_cubit, data_fault_cubit_84 = read_file.red_fault_cubit(r"draw_output\HaiYuan_model_cubit_ground_cu.csv") 
    fig.plot(
        data=data_fault_cubit_84,
        pen="2 p,black",
        # pen="2p,mediumorchid",
        transparency=50
    )
    # #BF1D2D

    #============================================
    # GNSS 速度场 
    #============================================
    vector_size = 0.3  # 矢量大小
    pen_size = 1.5
    velo_data = data
    velo_data_v2 = data_v2
    fig.velo(
        data=velo_data_v2,
        spec=f"e{velo_size+0.4}c/0.95/0",  # Se0.15c/0.95/0
        vector=f"{vector_size+0.05}c+e+h0+n",  # -A0.1c+e+h0+n
        pen=f"{pen_size}p,red",
        fill="red",
        # transparency=0
    )
    fig.velo(
        data=velo_data,
        spec=f"e{velo_size+0.4}c/0.95/0",  # Se0.15c/0.95/0
        vector=f"{vector_size+0.11}c+e+h0+n",  # -A0.1c+e+h0+n
        pen=f"{pen_size}p,58/95/205",
        fill="58/95/205",
        transparency=90
    )
    # fig.plot(x=103, y=38, style="c2c", fill="blue", pen="1p,red", transparency=90)
    #data_diff
    # fig.velo(
    #     data=data_diff,
    #     spec=f"e{velo_size+1.0}c/0.95/0",  # Se0.15c/0.95/0
    #     vector=f"{vector_size}c+e+h0+n",  # -A0.1c+e+h0+n
    #     pen=f"{pen_size}p,red",
    #     fill="red",
    #     transparency=100
    # )
    # 58/95/205
    #============================================
    # 右上角子图
    #============================================
    # 添加 inset 图（右上角）
    # draw_inset(fig, region1=[71, 115, 24, 46],region2=[100, 108, 33, 40],myelevation=myelevation)
    # 主图边框


    #============================================
    # 图例
    #============================================

    fig.legend(
        spec=r"draw_output\legend.txt",
        position="jBR+w3.8c+o0.1c/0.1c",
        box="16p,4+p1p+gwhite",
    )

    #============================================
    # fig.colorbar(
    #     frame="x0a1000",  # +lElevation(m)
    #     position="x0.3c/0.7c+w6c/0.2c+h",
    #     cmap=myelevation,
    #     verbose=True,
    # )
    arrow_df = pd.DataFrame({
        "lon": [106.35],
        "lat": [38.82],
        "Ve": [2.0],
        "Vn": [0.0],
        "Se": [0.0],
        "Sn": [0.0]
    })
    fig.velo(
    data=arrow_df,
    spec=f"e{velo_size+0.5}c/0.95/0",       # 箭头比例，等价于 -Se0.2c/0.8/0
    vector=f"{vector_size+0.1}c+e+h0+n",     # 箭头样式，等价于 -A0.4c+e+h0+n
    fill="black",
    pen=f"{pen_size}p,black"
    )

    # 2. 在箭头旁边加文字 “5 mm/yr”
    fig.text(
        x=106.85, y=38.82, text="3 mm/yr",
        font="16p,Times-Bold,black", justify="ML"  # M=middle, L=left 对齐
    )

    # 可选保存
    fig.savefig("gps_velocity_map22.png",dpi=300)



if __name__ == "__main__":
    # GNSS_data_name=r"数据汇总\GPS数据20250520\GNSS0520.txt"
    # ep_data_name = r"epc\VENall.csv"
    # # draw_matplotlib()  # 使用 Matplotlib 绘图
    # draw_pygmt(ep_data_name)  # 使用 PyGMT 绘图
    draw_pygmt()








# import numpy as np
# import pygmt

# # prepare the input x and y data
# x = np.arange(0, 105, 5)
# y = np.ones(x.size)
# # transparency level in percentage from 0 (i.e., opaque) to 100
# transparency = x

# fig = pygmt.Figure()
# fig.basemap(
#     region=[-5, 105, 0, 2],
#     frame=["xaf+lTransparency level+u%", "WSrt"],
#     projection="X15c/6c",
# )
# fig.plot(x=x, y=y, style="c0.6c", fill="blue", pen="1p,red", transparency=transparency)
# fig.savefig("alpha_test.png", dpi=300, transparent=True)  # ✓ PNG：透明正常
# fig.savefig("alpha_test.pdf")                             # ✗ PDF：你这环境可能看不到透明