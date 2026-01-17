'''
@Description: 指定剖面与断层交点，从交点处开始向两侧获取坐标---已经弃用，有问题
@Author: QiLan Gao
@Date: 2024-11-25 21:57:38
@LastEditTime: 2025-02-19 19:05:23
@LastEditors: QiLan Gao
'''
import os
import numpy as np

def calculate_profile_coordinates(strike, x1, y1, length, interval):
    """
    生成剖面上的坐标点，并计算每个点的坐标。
    
    :param strike: 断层走向 (度数)
    :param x1: 基点 x 坐标
    :param y1: 基点 y 坐标
    :param length: 剖面总长度 (km)
    :param interval: 每个点的间距 (km)
    :return: 剖面上的坐标列表 [(x, y), ...]
    """
    # 剖面方向 (垂直于断层走向)
    profile_angle = np.radians(strike + 90)
    
    # 生成剖面点的坐标
    num_points = int(length / interval) + 1
    distances = np.linspace(-length / 2, length / 2, num_points)  # 距离基点的偏移量
    coordinates = [
        (x1 + d * np.cos(profile_angle), y1 + d * np.sin(profile_angle))
        for d in distances
    ]
    
    return coordinates, distances

def calculate_distance_to_fault(x, y, strike, x1, y1):
    """
    计算点到断层面的最短距离。
    
    :param x: 点的 x 坐标
    :param y: 点的 y 坐标
    :param strike: 断层走向 (度数)
    :param x1: 断层上的基点 x 坐标
    :param y1: 断层上的基点 y 坐标
    :return: 点到断层的最短距离 (km)
    """
    # 转换走向为断层单位方向向量
    fault_angle = np.radians(strike)
    fault_dx = np.cos(fault_angle)
    fault_dy = np.sin(fault_angle)
    
    # 点到断层距离公式
    numerator = abs(fault_dy * (x - x1) - fault_dx * (y - y1))
    denominator = np.sqrt(fault_dx**2 + fault_dy**2)
    return numerator / denominator

def save_to_txt(filename, data, header=None):
    """
    将数据保存到 TXT 文件。
    
    :param filename: 文件名
    :param data: 数据 (列表，每行一个记录)
    :param header: 可选的表头
    """
    with open(filename, "w") as f:
        if header:
            f.write(header + "\n")
        for row in data:
            f.write(" ".join(map(str, row)) + "\n")

# 示例输入
strike = 345       # 断层走向（度）
x1, y1 = 634.3680165,335.15026  # 基点坐标
length = 1200  # 剖面长度
interval = 10     # 点间距 (km)
out_filr_path="profile_coordinates.txt"
out_filr_path_two="profile_with_distances.txt"

# 自动获取数据文件路径
current_dir = os.path.dirname(__file__)
out_filr_path = os.path.join(current_dir, "..", "output_result", out_filr_path)
out_filr_path_two= os.path.join(current_dir, "..", "output_result", out_filr_path_two)

print(out_filr_path)
# 生成剖面坐标
profile_coords, distances = calculate_profile_coordinates(strike, x1, y1, length, interval)

# 计算每个点到断层的距离
distance_to_fault = [
    calculate_distance_to_fault(x, y, strike, x1, y1)
    for x, y in profile_coords
]

# 保存剖面坐标到 TXT 文件
save_to_txt(out_filr_path, profile_coords, header="X Y")

# 保存剖面坐标和距离到 TXT 文件
combined_data = [(x, y, dist) for (x, y), dist in zip(profile_coords, distance_to_fault)]
save_to_txt(out_filr_path_two, combined_data, header="X Y Distance_to_Fault")
