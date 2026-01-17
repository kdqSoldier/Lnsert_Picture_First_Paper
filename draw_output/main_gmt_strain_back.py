'''
@Description: 
@Author: QiLan Gao
@Date: 2025-04-06 21:22:34
@LastEditTime: 2025-04-11 10:13:46
@LastEditors: QiLan Gao
'''
import numpy as np
import xarray as xr
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
from scipy.interpolate import griddata
from scipy.ndimage import gaussian_filter
from matplotlib.colors import LightSource
import os
import sys
sys.path.append(r"draw_output")  # 添加路径到搜索列表
import way_gmt_strain  # 现在可以导入 WAY 中的模块
import matplotlib.colors as mcolors
import cartopy.mpl.ticker as cticker


colors = [(1, 1, 1), (0.3,0.3,0.3)]  # 白 -> 灰
cmap_name = 'white_to_gray'
white_to_gray = mcolors.LinearSegmentedColormap.from_list(cmap_name, colors)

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
fontzise = 12
plt.rcParams['font.size'] = fontzise

out_png = r"D:\ProJect\Python\Lnsert_Picture_First_Paper\strain_rate_plots\shear_strain_rate_over_dem.png"
# 读取剪切应变数据
# data = np.loadtxt(r"D:\ProJect\Python\Lnsert_Picture_First_Paper\draw_output\shear_strain_rate.xyz")
# data = np.loadtxt(r"D:\ProJect\Python\Lnsert_Picture_First_Paper\draw_output\last_sheet2.eun_strain_rotation.XYZ")
# strain_rate_plots\et_ground_NEW.txt_strain_rotation.txt
# strain_rate_plots\maxwell_ground_NEW.txt_strain_rotation.txt
data = np.loadtxt(r"strain_rate_plots\maxwell_ground_NEW.txt_strain_rotation.txt",skiprows=1)
# data = np.loadtxt(r"strain_rate_plots\et_ground.txt_strain_rotation_PY.txt")
# data = np.loadtxt(r"strain_rate_plots\last_sheet2.eun_strain_rotation_one1.txt")
fault_path_cubit = r"draw_output\HaiYuan_model_cubit_ground_cu.csv"
fault_data_math,fault_data_GS84 = way_gmt_strain.red_fault_cubit(fault_path_cubit)

data_jiaodu = data
# data_jiaodu = np.loadtxt(r"D:\ProJect\Python\Lnsert_Picture_First_Paper\draw_output\last_sheet2.eun_strain_rotation.XYZ")
# 剪应力数据
# lon, lat, shear_strain = data[:, 0], data[:, 1], data[:, 2]

lon, lat, shear_strain = data[:, 0], data[:, 1], data[:, 12]
e1, e2, azimuth = data[:, 8], data[:, 9], data_jiaodu[:, 10]
exx,exy,eyy = data[:, 2],data[:, 4], data[:, 6]  # εxx分量

# 设置裁剪范围
lon_min, lon_max = 101.5, 107.5
lat_min, lat_max = 34, 39.5

# lon_min, lon_max = 102.5, 106.5
# lat_min, lat_max = 35.7, 37.5

lon_min_, lon_max_ = lon_min-0.5, lon_max+0.5
lat_min_, lat_max_ = lat_min-0.5, lat_max+0.5

# 输出裁剪前 shear_strain 的最小值和最大值
v_min = np.nanmin(shear_strain)
v_max = np.nanmax(shear_strain)
print(f"剪裁前 shear_strain 的最小值: {v_min}, 最大值: {v_max}")

#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~数据裁剪~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 数据裁剪 & 数据放大
shear_multiplying_factor = 1e8
e1e2_multiplying_factor = 1e8
mask = (lon >= lon_min_) & (lon <= lon_max_) & (lat >= lat_min_) & (lat <= lat_max_)
lon, lat, shear_strain = lon[mask], lat[mask], shear_strain[mask]*shear_multiplying_factor
e1, e2, azimuth = e1[mask]*e1e2_multiplying_factor, e2[mask]*e1e2_multiplying_factor, azimuth[mask]
exx, exy, eyy = exx[mask], exy[mask], eyy[mask]

# 输出裁剪后 shear_strain 的最小值和最大值
v_min = np.nanmin(shear_strain)
v_max = np.nanmax(shear_strain)
print(f"剪裁后 shear_strain 的最小值: {v_min}, 最大值: {v_max}")
# 数据缓存
way_gmt_strain.save_mask(lon, lat, shear_strain, r"draw_output\mask_temp")

#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~构造网格~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 构造网格
grid_x, grid_y = np.meshgrid(np.linspace(lon_min_, lon_max_, 2000), np.linspace(lat_min_, lat_max_, 2000))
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
# # 在绘图代码中添加以下内容：

#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~底图断层~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 定义三个断层文件（根据实际路径修改）
fault_files = [ r"数据汇总\fault_red.dat", r"数据汇总\fault_blue.dat",r"数据汇总\fault_orange.dat"]
# fault_files = [ r"数据汇总\fault_red.dat", r"数据汇总\fault_blue.dat"]
# 用于存储所有筛选后的断层结果
all_faults = []
for file in fault_files:
    faults = way_gmt_strain.read_fault_data(file, lon_range=(lon_min, lon_max), lat_range=(lat_min, lat_max))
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
grid_z_smooth = gaussian_filter(grid_z, sigma=0)
# RdYlBu_r spring_r
cs = ax.pcolormesh(grid_x, grid_y, grid_z_smooth, cmap="RdYlBu_r", shading='auto', transform=ccrs.PlateCarree(), alpha=0.8,zorder=3)
# cs = ax.contourf(grid_x, grid_y, grid_z_smooth, levels=20, cmap="RdYlBu_r",extend='both', transform=ccrs.PlateCarree(),  alpha=0.8,zorder=3)

# # #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~正应变~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 计算主应变参数 
e1_calc, e2_calc, azimuth_calc = way_gmt_strain.calculate_principal_strains(exx, exy, eyy)
use_calculated = False 
if use_calculated:
    e1_plot = e1_calc[mask]
    azimuth_plot = azimuth_calc[mask]
else:
    e1_plot = e1
    e2_plot = e2
    azimuth_plot = azimuth
# 住应变采样
index= 0.2
grid_lon = np.arange(lon_min_, lon_max_ + index, index)
grid_lat = np.arange(lat_min_, lat_max_ + index, index)
grid_lon, grid_lat = np.meshgrid(grid_lon, grid_lat)
# 对 e1, e2 和 azimuth 进行插值
grid_e1 = griddata((lon, lat), e1, (grid_lon, grid_lat), method='cubic')
grid_e2 = griddata((lon, lat), e2, (grid_lon, grid_lat), method='cubic')
grid_azimuth = griddata((lon, lat), azimuth, (grid_lon, grid_lat), method='cubic')
# 打印插值结果的范围
print(f"插值后网格范围：经度 {lon_min} 到 {lon_max}，纬度 {lat_min} 到 {lat_max}")
print(f"插值后网格大小：{grid_lon.shape}")
# 将插值结果保存为新的稀疏采样点
lon_interpolated = grid_lon.flatten()
lat_interpolated = grid_lat.flatten()
e1_interpolated = grid_e1.flatten()
e2_interpolated = grid_e2.flatten()
azimuth_interpolated = grid_azimuth.flatten()

# print(auto_scale)
# 绘制主应变箭头
# 替换原来的调用代码
all_arrows = way_gmt_strain.plot_tensor_arrows_(
    ax, lon_interpolated, lat_interpolated,
    e1_interpolated, e2_interpolated,
    azimuth_interpolated
    # scale_factor=1  # 可调整此系数
)

# #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~坐标标注~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# # 添加坐标标注
ax.set_xticks(np.arange(lon_min, lon_max + 1, 1.0), crs=ccrs.PlateCarree())
ax.set_yticks(np.arange(lat_min, lat_max + 0.5, 0.5), crs=ccrs.PlateCarree())
# 显示东经/西经
ax.xaxis.set_major_formatter(cticker.LongitudeFormatter(zero_direction_label=True)) 
ax.yaxis.set_major_formatter(cticker.LatitudeFormatter())
# 字体大小、旋转、间距
ax.tick_params(labelsize=fontzise-2, rotation=0, pad=5)
ax.set_zorder(10)

#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~colorbar~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 打印 colorbar 使用的数据最小值和最大值
vmin = np.nanmin(grid_z_smooth)
vmax = np.nanmax(grid_z_smooth)
print(f"Colorbar 最小值: {vmin}, 最大值: {vmax}")
# 添加剪切应变率 colorbar
cbar = plt.colorbar(cs, ax=ax, orientation='vertical', label="Shear Strain Rate ($\\times 10^{-8}$/yr)",extendrect=True, spacing='proportional',shrink=0.95)
# cbar = plt.colorbar(cs, ax=ax, orientation='vertical', label="Velocity(mm/yr) " ,extendrect=True, spacing='proportional',shrink=0.9)

# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~title~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
plt.title("Strain Rate(Viscoelastic Model)",fontsize=fontzise+1)
# elastic
# 添加文本1（经纬度坐标）
bbox={
        'boxstyle': 'round',
        'facecolor': 'lavender',
        'alpha': 0.7,
        'pad': 0.5,
        'linewidth': 0
    }   
ax.text(103, 35.5, "Northeastern Tibet", transform=ccrs.PlateCarree(), color='black',bbox=bbox,zorder=10)
ax.text(104, 38.0,  "Alashan Block", transform=ccrs.PlateCarree(), color='black',  bbox=bbox, zorder=10 )
# ax.text(105.5, 37.32,  "         ", transform=ccrs.PlateCarree(), color='slateblue',  bbox=bbox, zorder=10 )
# ax.text(106, 37.32,  "400", transform=ccrs.PlateCarree(), color='slateblue',  bbox=bbox, zorder=10 )

#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~save~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# plt.show()
plt.savefig(out_png, dpi=1200)
os.startfile(out_png)


