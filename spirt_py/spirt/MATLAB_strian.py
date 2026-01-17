import numpy as np
import matplotlib.pyplot as plt
from scipy.spatial.distance import cdist

def read_velocity_data(file_path):
    """
    读取速度场数据
    """
    data = np.loadtxt(file_path, skiprows=1)
    lon, lat, ve, vn = data[:, 0], data[:, 1], data[:, 2], data[:, 4]  # 注意：第5列是 Vn
    return lon, lat, ve, vn

def spherical_wavelet(r, scale):
    """
    球面小波函数（墨西哥帽小波）
    """
    return (2 / (np.sqrt(3) * np.pi**0.25)) * (1 - (r / scale)**2) * np.exp(-(r**2) / (2 * scale**2))

def calculate_strain(lon, lat, ve, vn, scale=50.0):
    """
    计算应变张量
    """
    # 转换为球面坐标
    theta = np.deg2rad(90 - lat)  # 余纬度
    phi = np.deg2rad(lon)         # 经度
    coords = np.column_stack([np.sin(theta) * np.cos(phi), 
                              np.sin(theta) * np.sin(phi), 
                              np.cos(theta)])
    
    # 计算球面距离矩阵
    dot_product = np.dot(coords, coords.T)
    dot_product = np.clip(dot_product, -1, 1)  # 限制值在 [-1, 1]
    ang_dist = np.arccos(dot_product) * 6371.0  # 转换为距离（单位：km）

    # 初始化应变分量
    exx = np.zeros_like(lon)
    eyy = np.zeros_like(lon)
    exy = np.zeros_like(lon)

    for i in range(len(lon)):
        weights = spherical_wavelet(ang_dist[i], scale)
        weights /= np.sum(weights)  # 归一化权重

        # 计算速度梯度（球面几何修正）
        ve_grad_lon = np.gradient(ve, np.deg2rad(lon)) / (6371.0 * np.cos(np.deg2rad(lat)))
        vn_grad_lat = np.gradient(vn, np.deg2rad(lat)) / 6371.0

        exx[i] = np.dot(weights, ve_grad_lon)
        eyy[i] = np.dot(weights, vn_grad_lat)
        exy[i] = 0.5 * (np.dot(weights, np.gradient(vn, np.deg2rad(lon))) +
                        np.dot(weights, np.gradient(ve, np.deg2rad(lat))))

    return exx, eyy, exy

def calculate_principal_strains(exx, eyy, exy):
    """
    计算主应变和主应变角
    """
    e1 = 0.5 * (exx + eyy) + np.sqrt((0.5 * (exx - eyy))**2 + exy**2)  # 最大主应变
    e2 = 0.5 * (exx + eyy) - np.sqrt((0.5 * (exx - eyy))**2 + exy**2)  # 最小主应变
    azimuth = 0.5 * np.arctan2(2 * exy, exx - eyy)  # 主应变角（弧度）
    return e1, e2, np.rad2deg(azimuth)

def plot_strain(lon, lat, e1, e2, exy, azimuth):
    """
    绘制应变结果
    """
    plt.figure(figsize=(12, 8))
    plt.subplot(2, 2, 1)
    plt.tricontourf(lon, lat, e1, levels=20, cmap='coolwarm')
    plt.colorbar(label='Maximum Principal Strain')
    plt.title('Maximum Principal Strain')

    plt.subplot(2, 2, 2)
    plt.tricontourf(lon, lat, e2, levels=20, cmap='coolwarm')
    plt.colorbar(label='Minimum Principal Strain')
    plt.title('Minimum Principal Strain')

    plt.subplot(2, 2, 3)
    plt.tricontourf(lon, lat, exy, levels=20, cmap='coolwarm')
    plt.colorbar(label='Shear Strain')
    plt.title('Shear Strain')

    plt.subplot(2, 2, 4)
    plt.tricontourf(lon, lat, azimuth, levels=20, cmap='hsv')
    plt.colorbar(label='Principal Strain Angle (°)')
    plt.title('Principal Strain Angle')

    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    # 1. 读取数据
    file_path = r'strain_rate_plots\maxwell_ground_NEW.txt'
    lon, lat, ve, vn = read_velocity_data(file_path)

    # 2. 计算应变张量
    exx, eyy, exy = calculate_strain(lon, lat, ve, vn)

    # 3. 计算主应变和主应变角
    e1, e2, azimuth = calculate_principal_strains(exx, eyy, exy)

    # 4. 绘制应变结果
    plot_strain(lon, lat, e1, e2, exy, azimuth)