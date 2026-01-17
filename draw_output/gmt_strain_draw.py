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

colors = [(1, 1, 1), (0.1,0.1,0.1)] 
cmap_name = 'white_to_gray'
white_to_gray = mcolors.LinearSegmentedColormap.from_list(cmap_name, colors)


def save_mask(lon_, lat_, shear_strain_, output_path):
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
            if not line:
                continue
                
            if line.startswith('>'):
                if current_fault is not None:
                    faults.append(current_fault)
                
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
                try:
                    lon, lat = map(float, line.split())
                    current_fault['coords'].append((lon, lat))
                except ValueError:
                    print(f"警告: 跳过无法解析的行: {line}")
    
    if current_fault is not None and current_fault['coords']:
        faults.append(current_fault)
    
    # 筛选在研究区内的断层
    filtered_faults = []
    for fault in faults:
        coords = np.array(fault['coords'])

        in_region = ((coords[:, 0] >= lon_range[0]) & (coords[:, 0] <= lon_range[1]) &
                    (coords[:, 1] >= lat_range[0]) & (coords[:, 1] <= lat_range[1]))
        if np.any(in_region):
            filtered_coords = coords[in_region]
            fault['coords'] = filtered_coords.tolist()
            filtered_faults.append(fault)
    
    return filtered_faults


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
data = np.loadtxt(r"strain_rate_plots\last_sheet2.eun_strain_rotation_one1.txt")
# data = np.loadtxt(r"D:\ProJect\Python\Lnsert_Picture_First_Paper\draw_output\victory.xyz")
fault_path_cubit = r"draw_output\HaiYuan_model_cubit_ground_cu.csv"
fault_data_math,fault_data_GS84 = red_fault_cubit(fault_path_cubit)


lon, lat, shear_strain = data[:, 0], data[:, 1], data[:, 2]
# 设置裁剪范围
lon_min, lon_max = 101.5, 107.5
lat_min, lat_max = 34, 39.5

lon_min_, lon_max_ = lon_min-0.5, lon_max+0.5
lat_min_, lat_max_ = lat_min-0.5, lat_max+0.5

v_min = np.nanmin(shear_strain)
v_max = np.nanmax(shear_strain)
print(f"剪裁前 shear_strain 的最小值: {v_min}, 最大值: {v_max}")

#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~数据裁剪~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 数据裁剪
mask = (lon >= lon_min_) & (lon <= lon_max_) & (lat >= lat_min_) & (lat <= lat_max_)
lon, lat, shear_strain = lon[mask], lat[mask], shear_strain[mask]
v_min = np.nanmin(shear_strain)
v_max = np.nanmax(shear_strain)
print(f"剪裁后 shear_strain 的最小值: {v_min}, 最大值: {v_max}")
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
dem_path = r"strain_rate_plots\earth_relief_15s.grd"  
dem_data = xr.open_dataset(dem_path)
dem_subset = dem_data.sel(lon=slice(lon_min, lon_max), lat=slice(lat_min, lat_max))
ls = LightSource(azdeg=315, altdeg=30)
hillshade = ls.hillshade(dem_subset.z.values, vert_exag=1)
ax.pcolormesh(dem_subset.lon, dem_subset.lat, hillshade, cmap=white_to_gray, shading='auto', alpha=1, zorder=1)

#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~底图断层~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
fault_files = [ r"数据汇总\fault_red.dat"]
all_faults = []
for file in fault_files:
    faults = read_fault_data(file, lon_range=(lon_min, lon_max), lat_range=(lat_min, lat_max))
    all_faults.extend(faults) 
for fault in all_faults:
    coords = np.array(fault['coords'])
    ax.plot(coords[:, 0], coords[:, 1], 
            color='black',
            linewidth=0.8,
            linestyle='-',
            transform=ccrs.PlateCarree(),
            zorder=2) 

#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~地理要素~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 叠加地理要素
ax.add_feature(cfeature.BORDERS, linestyle='-', edgecolor='black', linewidth=1)
ax.add_feature(cfeature.COASTLINE, edgecolor='black', linewidth=1)
ax.add_feature(cfeature.LAND, facecolor='none', edgecolor='black')

#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~剪切应变~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
grid_z_smooth = gaussian_filter(grid_z, sigma=3)
cs = ax.contourf(grid_x, grid_y, grid_z_smooth, levels=20, cmap="RdYlBu_r",extend='both', transform=ccrs.PlateCarree(),  alpha=0.8,zorder=3)

#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~坐标标注~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 添加坐标标注
ax.set_xticks(np.arange(lon_min , lon_max+0.4, 1.0), crs=ccrs.PlateCarree())
ax.set_yticks(np.arange(lat_min , lat_max+0.3, 0.5), crs=ccrs.PlateCarree())
ax.xaxis.set_major_formatter(cticker.LongitudeFormatter())
ax.yaxis.set_major_formatter(cticker.LatitudeFormatter())
ax.tick_params(labelsize=10)

#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~colorbar~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
vmin = np.nanmin(grid_z_smooth)
vmax = np.nanmax(grid_z_smooth)
print(f"Colorbar 最小值: {vmin}, 最大值: {vmax}")
cbar = plt.colorbar(cs, ax=ax, orientation='vertical', label="Velocity(mm/yr) " ,extendrect=True, spacing='proportional',shrink=0.9)

#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~title~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
plt.title("Surface Velocity Field")


#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~save~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# plt.show()
plt.savefig(r"D:\ProJect\Python\Lnsert_Picture_First_Paper\strain_rate_plots\shear_strain_rate_over_dem.png", dpi=300)
os.startfile(r"D:\ProJect\Python\Lnsert_Picture_First_Paper\strain_rate_plots\shear_strain_rate_over_dem.png")
