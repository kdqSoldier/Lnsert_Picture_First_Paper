import numpy as np
import xarray as xr
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
from scipy.interpolate import griddata
from scipy.ndimage import gaussian_filter
import cartopy.mpl.ticker as cticker
from matplotlib.colors import LightSource
import os
import matplotlib.colors as mcolors
from scipy import interpolate
from matplotlib.patches import FancyArrow







colors = [(1, 1, 1), (0.3,0.3,0.3)]  # 白 -> 灰
cmap_name = 'white_to_gray'
white_to_gray = mcolors.LinearSegmentedColormap.from_list(cmap_name, colors)


def save_mask(lon_, lat_, shear_strain_, output_path):
    # 保存裁剪后的数据到 CSV 文件
    cropped_data = np.column_stack((lon_, lat_, shear_strain_))
    output_cropped = output_path
    np.savetxt(output_cropped, cropped_data, delimiter=",", header="lon,lat,shear_strain", comments="")
    print(f"裁剪后的数据已保存到 {output_cropped}")

def red_fault_cubit(fault_path):
    
    fault_data_GS84_nosort , fault_data_math_nosort = [] , []
    with open(fault_path,"r") as f_data:
        f_datas = f_data.readlines()[1:]
        for line in f_datas:
            line_data=line.strip().split(",")
            # line_data_float = [float(line_data[1]),float(line_data[2]),round(float(line_data[3]),4)]
            line_data_float = [float(line_data[1]),float(line_data[2])]
            fault_data_math_nosort.append(line_data_float)
            # fault_data_GS84_nosort.append([(line_data_float[0]*111.1951-11031.6659)*1000,(line_data_float[1]*89.1357-2945.0435)*1000])
            fault_data_GS84_nosort.append([(line_data_float[0]/1000+11031.6659)/111.1951,(line_data_float[1]/1000+2945.0435)/89.1357])
    fault_data_math = sorted(fault_data_math_nosort, key=lambda x: x[0])
    fault_data_GS84 = sorted(fault_data_GS84_nosort, key=lambda x: x[0])
    # grid_x_flat_processed = (grid_x/1000 + 11031.6659) / 111.1951
    # grid_y_flat_processed = (grid_y/1000 + 2945.0435) / 89.1357
    # print(fault_data_math)
    return fault_data_math,fault_data_GS84

def read_fault_data(fault_file, lon_range=(101.5, 107.5), lat_range=(34, 39.5)):
    faults = []
    current_fault = None
    
    with open(fault_file, 'r') as f:
        # lines = f.readlines()
        # print("文件总行数：", len(lines))
        for line in f:
            line = line.strip()
            if not line:  # 跳过空行
                continue
                
            if line.startswith('>'):
                # 新断层开始
                if current_fault is not None:
                    faults.append(current_fault)
                
                # 更健壮的头部解析
                parts = line.split()
                if len(parts) >= 2:
                    fault_name = parts[1] if len(parts) > 1 else f"Fault_{len(faults)+1}"
                    fault_color = parts[2] if len(parts) > 2 else "black"
                else:
                    fault_name = f"Fault_{len(faults)+1}"
                    fault_color = "black"
                
                current_fault = {
                    'name': fault_name,
                    'color': fault_color,
                    'coords': []
                }
            elif current_fault is not None:
                # 添加坐标点
                try:
                    lon, lat = map(float, line.split())
                    current_fault['coords'].append((lon, lat))
                except ValueError:
                    print(f"警告: 跳过无法解析的行: {line}")
    
    # 添加最后一个断层
    if current_fault is not None and current_fault['coords']:
        faults.append(current_fault)
    
    # 筛选在研究区内的断层
    filtered_faults = []
    for fault in faults:
        coords = np.array(fault['coords'])
        
        # 检查是否有任何点在研究区内
        in_region = ((coords[:, 0] >= lon_range[0]) & (coords[:, 0] <= lon_range[1]) &
                    (coords[:, 1] >= lat_range[0]) & (coords[:, 1] <= lat_range[1]))
        if np.any(in_region):
            # 裁剪到研究区范围内
            filtered_coords = coords[in_region]
            fault['coords'] = filtered_coords.tolist()
            filtered_faults.append(fault)
    
    return filtered_faults

# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 修正后的主应变箭头绘制部分
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
def calculate_principal_strains(exx, exy, eyy):
    """从应变张量分量计算主应变参数"""
    # 计算最大剪切应变
    emax = np.sqrt((exx-eyy)**2/4 + exy**2)
    
    # 主应变大小 (单位: nanostrain/yr)
    e1 = (exx + eyy)/2 + emax  # 最大主应变
    e2 = (exx + eyy)/2 - emax  # 最小主应变
    
    # 计算方位角(度) - 最大主应变方向
    azimuth = np.rad2deg(0.5 * np.arctan2(2*exy, (exx-eyy)))
    
    return e1, e2, azimuth
def plot_tensor_arrows_(ax, lon, lat, e1, e2, azimuth, scale_factor=1):
    # 数据准备
    # mask = ~np.isnan(e1) & ~np.isnan(azimuth)
    # lon, lat, e1, e2, azimuth = lon[mask], lat[mask], e1[mask], e2[mask], azimuth[mask]
    print(f"e1(最大主应变)最大拉伸方向 的最小值: {np.nanmin(e1)}, 最大值: {np.nanmax(e1)}\ne2(最小主应变)垂直方向 的最小值: {np.nanmin(e2)}, 最大值: {np.nanmax(e2)}")

    # 动态缩放
    max_strain = max(np.nanmax(np.abs(e1)), np.nanmax(np.abs(e2)))    
    magnification = (0.05 * (ax.get_xlim()[1] - ax.get_xlim()[0])) / max_strain * scale_factor+0.00015
    # magnification = 0.1
    print(magnification)
    # 106.5 37.5
    lon = np.append(lon, 105.7)
    lat = np.append(lat, 37.28)
    e1 = np.append(e1, 400)
    e2 = np.append(e2, -400)
    azimuth = np.append(azimuth, 45)
    # 四向角度计算（保持原始旋转）
    angles = np.array([azimuth, azimuth+90, azimuth+180, azimuth+270]) % 360
    # angles = angles*-1
    # 
    strains = np.array([e1, e2, e1, e2])
    # colors = ['r', 'r', 'r', 'r']
    # colors = ['white', 'white', 'white', 'white']
    colors = ['white', 'white', 'white', 'white']
    colors = "white"
    # 绘制箭头（关键修复点）
    quivers = []
    width_=0.004
    headwidth_=4.0
    headlength_=5.0
    headaxislength_=4.0
    for i in range(0,4,2):
        print(i)
        u = strains[i] * magnification * np.cos(np.radians(angles[i]))
        v = strains[i] * magnification * np.sin(np.radians(angles[i]))
        q1 = ax.quiver(
            lon, lat, u, v,
            angles='xy',      
            scale_units='xy',   
            scale=scale_factor,          
            pivot='tail',     
            width=width_,  
            headwidth=headwidth_, 
            headlength=headlength_, 
            headaxislength=headaxislength_,   
            color=colors,
            zorder=5
        )
        quivers.append(q1)
        u2 = strains[i+1] * magnification * np.cos(np.radians(angles[i+1]))
        v2 = strains[i+1] * magnification * np.sin(np.radians(angles[i+1]))
        q2 = ax.quiver(
            lon, lat, u2, v2,
            angles='xy',      
            scale_units='xy',   
            scale=scale_factor,          
            pivot='tip',     
            width=width_,  
            headwidth=headwidth_, 
            headlength=headlength_, 
            headaxislength=headaxislength_,    
            color=colors,
            zorder=5
        )
        quivers.append(q2)
    # 验证第一个点的箭头方向
    sample_idx = 10
    print(f"方向验证 - 理论角度: {angles[0][sample_idx]:.1f}° -> "
          f"实际向量: [u={u[sample_idx]:.2e}, v={v[sample_idx]:.2e}]")
    return quivers

def plot_tensor_arrows(ax, lon, lat, e1, e2, azimuth, scale_factor=1):
    """
    使用 FancyArrow 绘制主应变箭头
    """
    # 数据准备
    print(f"e1(最大主应变)最大拉伸方向 的最小值: {np.nanmin(e1)}, 最大值: {np.nanmax(e1)}")
    print(f"e2(最小主应变)垂直方向 的最小值: {np.nanmin(e2)}, 最大值: {np.nanmax(e2)}")

    # 动态缩放
    max_strain = max(np.nanmax(np.abs(e1)), np.nanmax(np.abs(e2)))
    magnification = (0.05 * (ax.get_xlim()[1] - ax.get_xlim()[0])) / max_strain * scale_factor + 0.0002
    print(f"动态缩放系数: {magnification}")
    lon = np.append(lon, 107.2)
    lat = np.append(lat, 34.2)
    e1 = np.append(e1, 400)
    e2 = np.append(e2, -400)
    azimuth = np.append(azimuth, 45)
    # 四向角度计算（保持原始旋转）
    angles = np.radians(np.array([azimuth, azimuth + 90, azimuth + 180, azimuth + 270]) % 360)
    strains = np.array([e1, e2, e1, e2])
    colors = ['blue', 'red', 'blue', 'red']  # 自定义箭头颜色
    colors = "white"
    # 绘制箭头
    for i in range(0, 4, 2):
        u = strains[i] * magnification * np.cos(angles[i])
        v = strains[i] * magnification * np.sin(angles[i])
        width_=0.004
        headwidth_=0.1
        headlength_=0.1
        for x, y, dx, dy in zip(lon, lat, u, v):
            # 计算箭头长度
            arrow_length = np.sqrt(dx**2 + dy**2)

            # 绘制箭头
            arrow = FancyArrow(
                x, y, dx, dy,  # 起点 (x, y) 和方向 (dx, dy)
                width=width_ * arrow_length,  # 箭头杆的宽度
                head_width=headwidth_ * arrow_length,  # 箭头头部的宽度
                head_length=headlength_ * arrow_length,  # 箭头头部的长度
                color=colors,  # 箭头填充颜色
                edgecolor='black',  # 箭头边框颜色
                linewidth=0.5,  # 边框宽度
                zorder=5
            )
            ax.add_patch(arrow)
        u = strains[i+1] * magnification * np.cos(angles[i+1])
        v = strains[i+1] * magnification * np.sin(angles[i+1])
        for x, y, dx, dy in zip(lon, lat, u, v):
            # 计算箭头长度
            arrow_length = np.sqrt(dx**2 + dy**2)
            x_start = x - dx / arrow_length * headlength_ * arrow_length
            y_start = y - dy / arrow_length * headlength_ * arrow_length
            # 绘制箭头
            arrow = FancyArrow(
                x_start, y_start, dx, dy,  # 起点 (x, y) 和方向 (dx, dy)
                width=width_ * arrow_length,  # 箭头杆的宽度
                head_width=headwidth_ * arrow_length,  # 箭头头部的宽度
                head_length=headlength_ * arrow_length,  # 箭头头部的长度
                color=colors,  # 箭头填充颜色
                edgecolor='black',  # 箭头边框颜色
                linewidth=0.5,
                zorder=5  # 边框宽度
            )
            ax.add_patch(arrow)

    # 验证第一个点的箭头方向
    sample_idx = 10
    print(f"方向验证 - 理论角度: {np.degrees(angles[0][sample_idx]):.1f}° -> "
          f"实际向量: [u={u[sample_idx]:.2e}, v={v[sample_idx]:.2e}]")


# def plot_strain_ellipses(ax, lon, lat, e1, e2, azimuth, scale=1e8):
#     """用椭圆表示应变张量"""
#     for x, y, s1, s2, ang in zip(lon, lat, e1, e2, azimuth):
#         # 椭圆参数（长轴=e1，短轴=e2）
#         ellipse = Ellipse((x, y), 
#                          width=abs(s1)*scale, 
#                          height=abs(s2)*scale,
#                          angle=ang,
#                          facecolor='none',
#                          edgecolor='purple' if s1>0 else 'green',
#                          linewidth=1.2,
#                          alpha=0.7)
#         ax.add_patch(ellipse)
        
#         # 标记主方向
#         ax.plot([x, x + s1*scale*np.cos(np.radians(ang))],
#                [y, y + s1*scale*np.sin(np.radians(ang))],
#                'r-', lw=1)
#         ax.plot([x, x + s2*scale*np.cos(np.radians(ang+90))],
#                [y, y + s2*scale*np.sin(np.radians(ang+90))],
#                'b-', lw=1)

# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
plt.rcParams['mathtext.fontset'] = 'custom'
plt.rcParams['mathtext.rm'] = 'Times New Roman'
plt.rcParams['font.sans-serif'] = ['Times New Roman']
# plt.rcParams['font.sans-serif'] = ['SimSun']
plt.rcParams['axes.unicode_minus'] = False
# plt.rcParams['font.weight'] = 'bold'
# plt.rcParams['axes.titleweight'] = 'bold'
# 读取剪切应变数据
# data = np.loadtxt(r"D:\ProJect\Python\Lnsert_Picture_First_Paper\draw_output\shear_strain_rate.xyz")
# data = np.loadtxt(r"D:\ProJect\Python\Lnsert_Picture_First_Paper\draw_output\last_sheet2.eun_strain_rotation.XYZ")
data = np.loadtxt(r"strain_rate_plots\maxwell_ground.txt_strain_rotation_PY.txt")
# data = np.loadtxt(r"strain_rate_plots\et_ground.txt_strain_rotation_PY.txt")
# data = np.loadtxt(r"strain_rate_plots\last_sheet2.eun_strain_rotation_one1.txt")
# data = np.loadtxt(r"D:\ProJect\Python\Lnsert_Picture_First_Paper\draw_output\victory.xyz")
fault_path_cubit = r"draw_output\HaiYuan_model_cubit_ground_cu.csv"
fault_data_math,fault_data_GS84 = red_fault_cubit(fault_path_cubit)

data_jiaodu = data
# data_jiaodu = np.loadtxt(r"D:\ProJect\Python\Lnsert_Picture_First_Paper\draw_output\last_sheet2.eun_strain_rotation.XYZ")
# 剪应力数据
# lon, lat, shear_strain = data[:, 0], data[:, 1], data[:, 2]

lon, lat, shear_strain = data[:, 0], data[:, 1], data[:, 4]
e1, e2, azimuth = data[:, 8], data[:, 9], data_jiaodu[:, 10]
exx,exy,eyy = data[:, 2],data[:, 4], data[:, 6]  # εxx分量

# 设置裁剪范围
lon_min, lon_max = 101.5, 107.5
lat_min, lat_max = 34, 39.5

# lon_min, lon_max = 102.5, 106.5
# lat_min, lat_max = 35.5, 37.5

lon_min_, lon_max_ = lon_min-0.5, lon_max+0.5
lat_min_, lat_max_ = lat_min-0.5, lat_max+0.5

# 输出裁剪后 shear_strain 的最小值和最大值
v_min = np.nanmin(shear_strain)
v_max = np.nanmax(shear_strain)
print(f"剪裁前 shear_strain 的最小值: {v_min}, 最大值: {v_max}")

#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~数据裁剪~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 数据裁剪 & 数据放大
shear_multiplying_factor = 1e9
e1e2_multiplying_factor = 1e9
mask = (lon >= lon_min_) & (lon <= lon_max_) & (lat >= lat_min_) & (lat <= lat_max_)
lon, lat, shear_strain = lon[mask], lat[mask], shear_strain[mask]*shear_multiplying_factor
e1, e2, azimuth = e1[mask]*e1e2_multiplying_factor, e2[mask]*e1e2_multiplying_factor, azimuth[mask]
exx, exy, eyy = exx[mask], exy[mask], eyy[mask]

# 输出裁剪后 shear_strain 的最小值和最大值
v_min = np.nanmin(shear_strain)
v_max = np.nanmax(shear_strain)
print(f"剪裁后 shear_strain 的最小值: {v_min}, 最大值: {v_max}")
# 数据缓存
save_mask(lon, lat, shear_strain, r"draw_output\mask_temp")

#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~构造网格~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 构造网格
grid_x, grid_y = np.meshgrid(np.linspace(lon_min_, lon_max_, 900), np.linspace(lat_min_, lat_max_, 900))
grid_z = griddata((lon, lat), shear_strain, (grid_x, grid_y), method='cubic')

#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~图形~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 绘图
fig, ax = plt.subplots(figsize=(8, 5), subplot_kw={'projection': ccrs.PlateCarree()})
ax.set_extent([lon_min, lon_max, lat_min, lat_max])
ax.set_aspect('equal')
#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~DEM~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 读取 DEM (earth_relief_15s.grd)
dem_path = r"strain_rate_plots\earth_relief_15s.grd"  
dem_data = xr.open_dataset(dem_path)
dem_subset = dem_data.sel(lon=slice(lon_min, lon_max), lat=slice(lat_min, lat_max))
# 生成光照阴影 光源方向：西北方向（315°），仰角 45°
ls = LightSource(azdeg=315, altdeg=30)
# 计算阴影效果
hillshade = ls.hillshade(dem_subset.z.values, vert_exag=1)
# 叠加黑白 DEM + 光照阴影
ax.pcolormesh(dem_subset.lon, dem_subset.lat, hillshade, cmap=white_to_gray, shading='auto', alpha=1, zorder=1)
# ax.pcolormesh(dem_subset.lon, dem_subset.lat, hillshade, color="white", shading='auto', alpha=0.8)

#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~模拟断层~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# # 断层插值成曲线 样条插值（Cubic Spline Interpolation）
# fault_x = [point[0] for point in fault_data_GS84]
# fault_y = [point[1] for point in fault_data_GS84]
# tck = interpolate.splrep(fault_x, fault_y, s=0)
# xnew = np.linspace(min(fault_x), max(fault_x), 500)
# ynew = interpolate.splev(xnew, tck, der=0)
# ax.plot(xnew, ynew, linestyle='--', linewidth=1.3, color='orange', label='HaiYiuan Fault Line', zorder=3,alpha=0.5)
# 在绘图代码中添加以下内容：

#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~底图断层~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 定义三个断层文件（根据实际路径修改）
fault_files = [ r"数据汇总\fault_red.dat", r"数据汇总\fault_blue.dat",r"数据汇总\fault_orange.dat"]
# fault_files = [ r"数据汇总\fault_red.dat", r"数据汇总\fault_blue.dat"]
# 用于存储所有筛选后的断层结果
all_faults = []
for file in fault_files:
    faults = read_fault_data(file, lon_range=(lon_min, lon_max), lat_range=(lat_min, lat_max))
    all_faults.extend(faults)  # 合并结果
# 绘制断层 (在DEM图层之后，应变图层之前)
for fault in all_faults:
    coords = np.array(fault['coords'])
    ax.plot(coords[:, 0], coords[:, 1], 
            color='black',
            linewidth=0.8,
            linestyle='-',
            transform=ccrs.PlateCarree(),
            zorder=2)  # 确保在DEM之上但在应变图层之下


#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~地理要素~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 叠加地理要素
ax.add_feature(cfeature.BORDERS, linestyle='-', edgecolor='black', linewidth=1)
ax.add_feature(cfeature.COASTLINE, edgecolor='black', linewidth=1)
ax.add_feature(cfeature.LAND, facecolor='none', edgecolor='black')

#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~剪切应变~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 叠加剪切应变数据
grid_z_smooth = gaussian_filter(grid_z, sigma=3)
# cs = ax.pcolormesh(grid_x, grid_y, grid_z_smooth, cmap="RdYlBu_r", shading='auto', transform=ccrs.PlateCarree(), alpha=0.8,zorder=3)
cs = ax.contourf(grid_x, grid_y, grid_z_smooth, levels=20, cmap="RdYlBu_r",extend='both ', transform=ccrs.PlateCarree(),  alpha=0.8,zorder=3)

# # #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~正应变~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# # 计算主应变参数 
# # e1_calc, e2_calc, azimuth_calc = e1, e2, azimuth
# e1_calc, e2_calc, azimuth_calc = calculate_principal_strains(exx, exy, eyy)
# # 使用数据中提供的值或计算值 (根据您的数据质量决定)
# # 设为True使用上面计算的值
# use_calculated = False 
# if use_calculated:
#     e1_plot = e1_calc[mask]
#     azimuth_plot = azimuth_calc[mask]
# else:
#     # 使用数据文件中提供的值
#     # 最大主应变大小
#     e1_plot = e1
#     e2_plot = e2
#     # 最大主应变方向(度)
#     azimuth_plot = azimuth
# # # 稀疏采样 (避免箭头过于密集)
# # sparse = 15  # 每5个点取一个
# # lon_sparse = lon[::sparse]
# # lat_sparse = lat[::sparse]
# # e1_sparse = e1_plot[::sparse]
# # e2_sparse = e2_plot[::sparse]
# # azimuth_sparse = azimuth_plot[::sparse]
# # 定义新的网格范围和间隔
# index= 0.15
# grid_lon = np.arange(lon_min_, lon_max_ + index, index)  # 经度范围，步长为 0.2 度
# grid_lat = np.arange(lat_min_, lat_max_ + index, index)  # 纬度范围，步长为 0.2 度
# grid_lon, grid_lat = np.meshgrid(grid_lon, grid_lat)
# # 对 e1, e2 和 azimuth 进行插值
# grid_e1 = griddata((lon, lat), e1, (grid_lon, grid_lat), method='cubic')
# grid_e2 = griddata((lon, lat), e2, (grid_lon, grid_lat), method='cubic')
# grid_azimuth = griddata((lon, lat), azimuth, (grid_lon, grid_lat), method='cubic')
# # 打印插值结果的范围
# print(f"插值后网格范围：经度 {lon_min} 到 {lon_max}，纬度 {lat_min} 到 {lat_max}")
# print(f"插值后网格大小：{grid_lon.shape}")

# # 将插值结果保存为新的稀疏采样点
# lon_interpolated = grid_lon.flatten()
# lat_interpolated = grid_lat.flatten()
# e1_interpolated = grid_e1.flatten()
# e2_interpolated = grid_e2.flatten()
# azimuth_interpolated = grid_azimuth.flatten()
# # 去除插值过程中可能产生的 NaN 值
# valid_mask = ~np.isnan(e1_interpolated) & ~np.isnan(e2_interpolated) & ~np.isnan(azimuth_interpolated)
# lon_interpolated = lon_interpolated[valid_mask]
# lat_interpolated = lat_interpolated[valid_mask]
# e1_interpolated = e1_interpolated[valid_mask]
# e2_interpolated = e2_interpolated[valid_mask]
# azimuth_interpolated = azimuth_interpolated[valid_mask]

# # print(auto_scale)
# # 绘制主应变箭头
# # 替换原来的调用代码
# all_arrows = plot_tensor_arrows_(
#     ax, lon_interpolated, lat_interpolated,
#     e1_interpolated, e2_interpolated,
#     azimuth_interpolated
#     # scale_factor=1  # 可调整此系数
# )

# # 替换原来的调用代码
# # all_arrows = plot_tensor_arrows(
# #     ax, lon_interpolated, lat_interpolated,
# #     e1_interpolated, e2_interpolated,
# #     azimuth_interpolated,
# #     scale_factor=1  # 可调整此系数
# # )
# #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~坐标标注~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# # 添加坐标标注
# ax.set_xticks(np.arange(lon_min , lon_max+0.4, 1.0), crs=ccrs.PlateCarree())
# ax.set_yticks(np.arange(lat_min , lat_max+0.3, 0.5), crs=ccrs.PlateCarree())
# ax.xaxis.set_major_formatter(cticker.LongitudeFormatter())
# ax.yaxis.set_major_formatter(cticker.LatitudeFormatter())
# ax.tick_params(labelsize=10)



#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~colorbar~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 打印 colorbar 使用的数据最小值和最大值
vmin = np.nanmin(grid_z_smooth)
vmax = np.nanmax(grid_z_smooth)
print(f"Colorbar 最小值: {vmin}, 最大值: {vmax}")
# 添加剪切应变率 colorbar
cbar = plt.colorbar(cs, ax=ax, orientation='vertical', label="Shear Strain Rate " ,extendrect=True, spacing='proportional',shrink=0.9)
# cbar = plt.colorbar(cs, ax=ax, orientation='vertical', label="Velocity(mm/yr) " ,extendrect=True, spacing='proportional',shrink=0.9)

# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~title~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
plt.title("Shear Strain Rate(Viscoelasticity)")
# elastic
# plt.title("Surface Velocity Field")


#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~save~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# plt.show()
plt.savefig(r"D:\ProJect\Python\Lnsert_Picture_First_Paper\strain_rate_plots\shear_strain_rate_over_dem.png", dpi=1200)
os.startfile(r"D:\ProJect\Python\Lnsert_Picture_First_Paper\strain_rate_plots\shear_strain_rate_over_dem.png")

# import glob
# import pandas as pd
# # 读取所有 DAT 文件并存入列表
# dat_files = [r'数据汇总\fault_blue.dat',r'数据汇总\fault_orange.dat',r'数据汇总\fault_red.dat']
# dfs=[]
# for file in dat_files:
#     df = pd.read_csv(file, sep="\t", header=None, engine="python")
#     dfs.append(df)

# # 合并所有 DataFrame
# merged_df = pd.concat(dfs, ignore_index=True)

# # 保存合并后的数据到一个新的文件（例如 merged.dat），不包含表头和索引
# merged_df.to_csv(r"数据汇总\fault_all_china.dat", sep="\t", index=False, header=False)

# print("合并完成，并保存为 data_folder\\merged.dat")

