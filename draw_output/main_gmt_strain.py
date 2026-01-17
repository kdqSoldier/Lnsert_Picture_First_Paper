'''
@Description: 
@Author: QiLan Gao
@Date: 2025-04-06 21:22:34
@LastEditTime: 2025-11-08 11:35:26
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
import matplotlib.pyplot as plt


colors = [(1, 1, 1), (0.3,0.3,0.3)]  # 白 -> 灰
cmap_name = 'white_to_gray'
white_to_gray = mcolors.LinearSegmentedColormap.from_list(cmap_name, colors)
colors = [ "#2e86de",   "#FFFFCC", "#ea2027"] # 绿色 -> 红色 -> 黄色
custom_cmap = mcolors.LinearSegmentedColormap.from_list("CustomRdYlGn_r", colors)
# 自定义 jet colormap，调整小值部分的蓝色
colors = [
    (0.6, 0.8, 1.0),  # 浅蓝色 (替代深蓝色)
    (0.0, 0.0, 1.0),  # 蓝色
    (0.0, 1.0, 1.0),  # 青色
    (1.0, 1.0, 0.0),  # 黄色
    (1.0, 0.0, 0.0)   # 红色
]
custom_jet =  mcolors.LinearSegmentedColormap.from_list("CustomJet", colors)

# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
def main_gmt_strain(user_data_type,col_name,data_mesk):
    plt.rcParams['mathtext.fontset'] = 'custom'
    plt.rcParams['mathtext.rm'] = 'Times New Roman'
    plt.rcParams['font.sans-serif'] = ['Times New Roman']
    # plt.rcParams['font.sans-serif'] = ['SimSun']
    plt.rcParams['axes.unicode_minus'] = False
    # plt.rcParams['font.weight'] = 'bold'
    # plt.rcParams['axes.titleweight'] = 'bold'
    fontzise = 12
    plt.rcParams['font.size'] = fontzise
    user_data_type = user_data_type+"_"+col_name+"_"+data_mesk

    # 设置颜色映射
    #RdYlGn_r Spectral_r
    colorbar = custom_jet
    # Spectral_r # RdYlBu_r coolwarm_r
    colorbar = "Spectral_r"
    e1e2_colorbar = '#DC143C'
    # 
    path_elasticity=r"draw_output\strain_data_aduser\et_strain_rotation.txt"
    path_viscoelasticity=r"draw_output\strain_data_aduser\maxwell_strain_rotation.txt"
    data_type = {
                # 应变文件路径，输出图片路径，应变1数据放大倍数，是否绘制主应变（箭头），主应变数据放大倍数，图片标题，colorbar标题
                'elasticity_maximum_shear':[path_elasticity,r"剪应变+主\elasticity_maxshear.png",1e8,True,1e8,
                             "Strain Rate (Elastic Model)","Shear Strain Rate ($\\times 10^{-8}$/yr)",path_viscoelasticity],
                'viscoelasticity_maximum_shear':[path_viscoelasticity,r"剪应变+主\viscoelasticity_maxshear.png",1e8,True,1e8,
                             "Strain Rate (Viscoelastic Model)","Shear Strain Rate ($\\times 10^{-8}$/yr)",path_elasticity],
                'elasticity_dilatation':[path_elasticity,r"面应变\elasticity_dilatation.png",1e8,False,1e8,
                             "Areal Strain Rate (Elastic Model)","Areal Rate ($\\times 10^{-8}$/yr)",path_viscoelasticity],
                'viscoelasticity_dilatation':[path_viscoelasticity,r"面应变\viscoelasticity_dilatation.png",1e8,False,1e8,
                            "Areal Strain Rate (Viscoelastic Model)","Areal Rate ($\\times 10^{-8}$/yr)",path_elasticity],
                'viscoelasticity_dilatation_all':[path_viscoelasticity,r"面应变\viscoelasticity_dilatation_all.png",1e8,False,1e8,
                            "Areal Strain Rate (Viscoelastic Model)","Areal Rate ($\\times 10^{-8}$/yr)",path_elasticity],
                'viscoelasticity_maximum_shear_all':[path_viscoelasticity,r"剪应变+主\viscoelasticity_maxshear_all.png",1e8,True,1e8,
                             "Strain Rate (Viscoelastic Model)","Shear Strain Rate ($\\times 10^{-8}$/yr)",path_elasticity],
                }

    data_col_dist = way_gmt_strain.get_Column_dict(data_type[user_data_type][0])

    out_png =os.path.join( r"", data_type[user_data_type][1])
    # 读取剪切应变数据
    # data = np.loadtxt(r"D:\ProJect\Python\Lnsert_Picture_First_Paper\draw_output\shear_strain_rate.xyz")
    # data = np.loadtxt(r"D:\ProJect\Python\Lnsert_Picture_First_Paper\draw_output\last_sheet2.eun_strain_rotation.XYZ")
    # strain_rate_plots\et_ground_NEW.txt_strain_rotation.txt
    # strain_rate_plots\maxwell_ground_NEW.txt_strain_rotation.txt
    data = np.loadtxt(data_type[user_data_type][0],skiprows=1)
    data1 = np.loadtxt(data_type[user_data_type][7],skiprows=1)
    # data = np.loadtxt(r"strain_rate_plots\et_ground.txt_strain_rotation_PY.txt")
    # data = np.loadtxt(r"strain_rate_plots\last_sheet2.eun_strain_rotation_one1.txt")
    fault_path_cubit = r"draw_output\HaiYuan_model_cubit_ground_cu.csv"
    fault_data_math,fault_data_GS84 = way_gmt_strain.red_fault_cubit(fault_path_cubit)

    data_jiaodu = data
    # data_jiaodu = np.loadtxt(r"D:\ProJect\Python\Lnsert_Picture_First_Paper\draw_output\last_sheet2.eun_strain_rotation.XYZ")
    # 剪应力数据
    # lon, lat, shear_strain = data[:, 0], data[:, 1], data[:, 2]

    lon, lat, shear_strain = data[:, 0], data[:, 1], data[:, data_col_dist[col_name]]
    e1, e2, azimuth = data[:, 8], data[:, 9], data_jiaodu[:, 10]
    lon1, lat1, velocity_snew1 = data1[:, 0], data1[:, 1], data1[:, data_col_dist[col_name]]

    # # 设置裁剪范围
    # lon_min, lon_max = 101.5, 107.5
    # lat_min, lat_max = 34, 39.5

    # lon_min, lon_max = 101.5, 107.5
    # lat_min, lat_max = 35, 39

    lon_min, lon_max = 102.5, 106.5
    lat_min, lat_max = 35.5, 38
    
    # 图例裁剪区域
    lenge_lon_min, lenge_lon_max = 105.9, 107.5
    lenge_lat_min, lenge_lat_max = 37.5, 39.5
    # all
    # lenge_lon_min, lenge_lon_max = 106.9, 107.5
    # lenge_lat_min, lenge_lat_max = 39, 39.5

    lon_min_, lon_max_ = lon_min-0.5, lon_max+0.5
    lat_min_, lat_max_ = lat_min-0.5, lat_max+0.5

    # 输出裁剪前 shear_strain 的最小值和最大值
    v_min = np.nanmin(shear_strain)
    v_max = np.nanmax(shear_strain)
    print(f"剪裁前 shear_strain 的最小值: {v_min}, 最大值: {v_max}")

    #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~数据裁剪~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # 数据裁剪 & 数据放大
    shear_multiplying_factor = data_type[user_data_type][2]
    e1e2_multiplying_factor = data_type[user_data_type][4]
    mask = (lon >= lon_min_) & (lon <= lon_max_) & (lat >= lat_min_) & (lat <= lat_max_)
    lon, lat, shear_strain = lon[mask], lat[mask], shear_strain[mask]*shear_multiplying_factor
    e1, e2, azimuth = e1[mask]*e1e2_multiplying_factor, e2[mask]*e1e2_multiplying_factor, azimuth[mask]
    mask1 = (lon1 >= lon_min_) & (lon1 <= lon_max_) & (lat1 >= lat_min_) & (lat1 <= lat_max_)
    lon1, lat1, velocity_snew1 = lon1[mask1], lat1[mask1], velocity_snew1[mask1]*shear_multiplying_factor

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
    grid_z1 = griddata((lon1, lat1), velocity_snew1, (grid_x, grid_y), method='cubic')
    color_vmin = min(np.nanmin(grid_z), np.nanmin(grid_z1))
    color_vmax = max(np.nanmax(grid_z), np.nanmax(grid_z1))
    print(f"网格差值后 colorbar 的最小值: {color_vmin}, 最大值: {color_vmax}")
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
    hillshade = ls.hillshade(dem_subset.z.values, vert_exag=3)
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
    print(f"网格差值后 velocity_snew 的最小值: {np.nanmin(grid_z)}, 最大值: {np.nanmax(grid_z)}")
    grid_z_smooth = gaussian_filter(grid_z, sigma=0)
    grid_z_smooth = (grid_z_smooth - np.nanmin(grid_z_smooth)) / (np.nanmax(grid_z_smooth) - np.nanmin(grid_z_smooth))
    grid_z_smooth = grid_z_smooth * (np.nanmax(grid_z) - np.nanmin(grid_z)) + np.nanmin(grid_z)
    print(f"平滑后 velocity_snew 的最小值: {np.nanmin(grid_z_smooth)}, 最大值: {np.nanmax(grid_z_smooth)}")
    # RdYlBu_r spring_r
    # cs = ax.pcolormesh(grid_x, grid_y, grid_z_smooth, cmap=colorbar, shading='auto', transform=ccrs.PlateCarree(),
    #                    alpha=0.7,zorder=3,vmin=color_vmin, vmax=color_vmax)
    cs = ax.pcolormesh(grid_x, grid_y, grid_z_smooth, cmap=colorbar, shading='auto', transform=ccrs.PlateCarree(),
                       alpha=0.7,zorder=3)
    # cs = ax.contourf(grid_x, grid_y, grid_z_smooth, levels=20, cmap="RdYlBu_r",extend='both', transform=ccrs.PlateCarree(),  alpha=0.8,zorder=3)

    # # #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~主应变~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    if data_type[user_data_type][3]:
        # 主应变参数 
        e1_plot ,e2_plot,azimuth_plot= e1,e2,azimuth
        # 住应变采样
        #0.15 0.2
        index= 0.15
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
        lon_interpolated,lat_interpolated,e1_interpolated = grid_lon.flatten(),grid_lat.flatten(),grid_e1.flatten()
        e2_interpolated,azimuth_interpolated = grid_e2.flatten(),grid_azimuth.flatten()
        # 去除插值过程中可能产生的 NaN 值
        valid_mask = (~np.isnan(e1_interpolated) & ~np.isnan(e2_interpolated) & ~np.isnan(azimuth_interpolated) &
            ~((lon_interpolated >= lenge_lon_min) & (lon_interpolated <= lenge_lon_max) &
            (lat_interpolated >= lenge_lat_min) & (lat_interpolated <= lenge_lat_max)))
        lon_interpolated = lon_interpolated[valid_mask]
        lat_interpolated = lat_interpolated[valid_mask]
        e1_interpolated = e1_interpolated[valid_mask]
        e2_interpolated = e2_interpolated[valid_mask]
        azimuth_interpolated = azimuth_interpolated[valid_mask]
        # print(auto_scale)
        # 绘制主应变箭头
        all_arrows,magnification = way_gmt_strain.plot_tensor_arrows_(
            ax, lon_interpolated, lat_interpolated,
            e1_interpolated, e2_interpolated,
            azimuth_interpolated,color=e1e2_colorbar
            # scale_factor=1  # 可调整此系数缩放箭头
        )
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~图例~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
        # 主应变图例
        lenge = np.array([[106.18, 37.85, 25, -25, 45]])  # 定义为二维数组
        way_gmt_strain.lenge_plot_tensor_arrows_(ax, lenge[0], magnification,color=e1e2_colorbar) 
        ax.text(105.9, 37.6,  "25$\\times 10^{-8}$/yr", transform=ccrs.PlateCarree(), color="black",fontsize=fontzise-2 ,zorder=10 )
        # all
        # lenge = np.array([[107.1, 39.25, 25, -25, 45]])  # 定义为二维数组
        # way_gmt_strain.lenge_plot_tensor_arrows_(ax, lenge[0], magnification,color=e1e2_colorbar) 
        # ax.text(106.7, 38.95,  "25$\\times 10^{-8}$/yr", transform=ccrs.PlateCarree(), color="black",fontsize=fontzise-6 ,zorder=10 )

    # #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~坐标标注~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # # 添加坐标标注
    ax.set_xticks(np.arange(lon_min, lon_max + 1, 1.0), crs=ccrs.PlateCarree())
    ax.set_yticks(np.arange(lat_min, lat_max + 0.5, 0.5), crs=ccrs.PlateCarree())
    ax.yaxis.set_tick_params(right=True)  # 显示右侧刻度线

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
    # cbar = plt.colorbar(cs, ax=ax, orientation='vertical', label=data_type[user_data_type][6],extendrect=True, spacing='proportional',shrink=0.55)
    cbar = plt.colorbar(cs, ax=ax, orientation='horizontal', extendrect=False,
                        spacing='proportional', shrink=0.6, aspect=40, extend='both', format='%.0f', pad=0.13)
    cbar.ax.xaxis.set_label_position('top')  # 设置标签位置为顶部

    cbar.set_label(label=data_type[user_data_type][6], labelpad=4, fontsize=fontzise, loc='center')
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~title~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    plt.title(data_type[user_data_type][5],fontsize=fontzise+1)
    # elastic
    # 添加文本1（经纬度坐标）
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~标注~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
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

if "__main__" == __name__:
    # 读取数据
    # viscoelasticity  elasticity
    user_data_type = "viscoelasticity_dilatation_all"
    # maximum_shear dilatation
    col_name = "maximum_shear"
    # all  nano
    data_mesk = "all"
    main_gmt_strain(user_data_type,col_name,data_mesk)