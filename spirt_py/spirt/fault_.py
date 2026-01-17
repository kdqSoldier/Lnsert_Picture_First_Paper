'''
@Description: 计算断层走向深度坐标——已经弃用，有问题
@Author: QiLan Gao
@Date: 2024-12-04 11:07:14
@LastEditTime: 2025-02-19 22:10:16
@LastEditors: QiLan Gao
'''
import numpy as np

# 地球半径（单位：千米）
R = 6371.0

# 将经纬度转换为千米
def latlon_to_km(lon, lat, lon0, lat0):
    """
    将经纬度转换为千米坐标
    lon, lat: 当前点的经纬度
    lon0, lat0: 基准点的经纬度（通常选择为参考点）
    """
    # 将经纬度转换为弧度
    lon_rad = np.radians(lon)
    lat_rad = np.radians(lat)
    lon0_rad = np.radians(lon0)
    lat0_rad = np.radians(lat0)

    # 计算经度和纬度差异
    dlon = lon_rad - lon0_rad
    dlat = lat_rad - lat0_rad

    # 计算基准点纬度的余弦
    cos_lat0 = np.cos(lat0_rad)

    # 计算X和Y方向的距离
    dx = R * dlon * cos_lat0
    dy = R * dlat

    return dx, dy

# 计算从两个坐标点反算出的走向角度（从北方向顺时针的角度）
def calculate_strike_angle(lon1, lat1, lon2, lat2):
    """
    根据两个经纬度点计算走向角度（从北方向顺时针的角度）
    lon1, lat1: 第一个坐标点
    lon2, lat2: 第二个坐标点
    """
    # 将经纬度转换为弧度
    lon1_rad = np.radians(lon1)
    lat1_rad = np.radians(lat1)
    lon2_rad = np.radians(lon2)
    lat2_rad = np.radians(lat2)

    # 计算经纬度差异
    dlon = lon2_rad - lon1_rad
    dlat = lat2_rad - lat1_rad

    # 计算方位角（单位：弧度）
    y = np.sin(dlon) * np.cos(lat2_rad)
    x = np.cos(lat1_rad) * np.sin(lat2_rad) - np.sin(lat1_rad) * np.cos(lat2_rad) * np.cos(dlon)

    # 计算方位角（单位：度）
    azimuth = np.degrees(np.arctan2(y, x))

    # 确保方位角在0到360度之间
    azimuth = (azimuth + 360) % 360

    return azimuth

# 计算深度时的走向坐标
def calculate_fault_projection(lon_lat_points, dip_angle, dip_direction, depth):
    """
    计算深度N时的走向坐标
    lon_lat_points: 输入的断裂走向坐标，格式为[(lon1, lat1), (lon2, lat2), ...]
    dip_angle: 倾角（度）
    dip_direction: 倾向（'SW'表示西南方向）
    depth: 计算深度N时的深度（单位：千米）
    """
    # 基准点（第一个坐标）
    lon0, lat0 = lon_lat_points[0]

    # 储存深度N时的坐标
    projected_points = []

    # 计算走向角度（假设前两个点计算走向）
    lon1, lat1 = lon_lat_points[0]
    lon2, lat2 = lon_lat_points[1]
    strike_angle = calculate_strike_angle(lon1, lat1, lon2, lat2)

    # 将走向角度转换为弧度
    strike_angle_rad = np.radians(strike_angle)

    for lon, lat in lon_lat_points:
        # 将经纬度转换为千米坐标
        dx, dy = latlon_to_km(lon, lat, lon0, lat0)

        # 将倾角转换为弧度
        dip_angle_rad = np.radians(dip_angle)

        # 沿走向的投影方向计算深度N时的坐标
        # 计算深度的水平投影分量
        dx_proj = dx + depth * np.sin(dip_angle_rad) * np.cos(strike_angle_rad)
        dy_proj = dy + depth * np.sin(dip_angle_rad) * np.sin(strike_angle_rad)

        # 计算新的经纬度
        new_lon = lon0 + np.degrees(dx_proj / (R * np.cos(np.radians(lat0))))
        new_lat = lat0 + np.degrees(dy_proj / R)

        projected_points.append((new_lon, new_lat))

    return projected_points

# 示例数据（海源断裂的坐标）
lon_lat_points = [
    (102.89, 37.27),
    (103.32, 37.17),
    (103.97, 37.04),
    (104.64, 36.89),
    (105.19, 36.71),
    (105.73, 36.43),
    (106.06, 36.01),
    (111.6563,28.8875)
]

# 断裂的倾角和倾向
dip_angle = 60  # 倾角60度
dip_direction = 'SW'  # 倾向西南
depth = 51  # 深度51公里

# 计算深度N时的走向坐标
projected_coords = calculate_fault_projection(lon_lat_points, dip_angle, dip_direction, depth)

# 输出结果
for coord in projected_coords:
    print(f"{coord[0]}, {coord[1]}")
