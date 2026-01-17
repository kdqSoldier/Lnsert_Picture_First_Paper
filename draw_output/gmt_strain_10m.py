import numpy as np
import rasterio
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
from scipy.interpolate import griddata
from scipy.ndimage import gaussian_filter

# 读取剪切应变数据
data = np.loadtxt(r"D:\ProJect\Python\Lnsert_Picture_First_Paper\draw_output\shear_strain_rate_small.xyz")
lon, lat, shear_strain = data[:, 0], data[:, 1], data[:, 2]

# 设置裁剪范围
lon_min, lon_max = 102, 107
lat_min, lat_max = 35, 38

# 数据裁剪
mask = (lon >= lon_min) & (lon <= lon_max) & (lat >= lat_min) & (lat <= lat_max)
lon, lat, shear_strain = lon[mask], lat[mask], shear_strain[mask]

# 构造网格
grid_x, grid_y = np.meshgrid(np.linspace(lon_min, lon_max, 200), np.linspace(lat_min, lat_max, 200))
grid_z = griddata((lon, lat), shear_strain, (grid_x, grid_y), method='cubic')

# 读取 SRTM DEM (tif 格式)
dem_path = r"D:\你的路径\srtm_dem.tif"  # 替换为你的 SRTM 文件路径
with rasterio.open(dem_path) as src:
    dem_data = src.read(1)  # 读取 DEM 高程数据
    transform = src.transform  # 获取坐标转换信息

# 计算 DEM 经纬度网格
cols, rows = np.meshgrid(np.arange(src.width), np.arange(src.height))
lon_dem, lat_dem = rasterio.transform.xy(transform, rows, cols)

# 转换为 numpy 数组
lon_dem = np.array(lon_dem)
lat_dem = np.array(lat_dem)

# 绘图
fig, ax = plt.subplots(figsize=(8, 6), subplot_kw={'projection': ccrs.PlateCarree()})
ax.set_extent([lon_min, lon_max, lat_min, lat_max])

# 叠加 DEM 底图
dem_plot = ax.pcolormesh(lon_dem, lat_dem, dem_data, cmap="terrain", shading='auto', alpha=0.6)
# 添加 DEM 颜色条
cbar_dem = plt.colorbar(dem_plot, ax=ax, orientation='vertical', shrink=0.6, pad=0.02)
cbar_dem.set_label("Elevation (m)")

# 叠加地理要素
ax.add_feature(cfeature.LAND, facecolor='lightgray')
ax.add_feature(cfeature.COASTLINE, linewidth=0.8)
ax.add_feature(cfeature.BORDERS, linestyle=':')

# 叠加剪切应变数据
grid_z_smooth = gaussian_filter(grid_z, sigma=2)
cs = ax.contourf(grid_x, grid_y, grid_z_smooth, levels=20, cmap="jet", transform=ccrs.PlateCarree())

# 添加颜色条
plt.colorbar(cs, ax=ax, orientation='vertical', label="Shear Strain Rate (×10⁻⁹/yr)")
plt.title("Shear Strain Rate with SRTM DEM")

plt.show()
