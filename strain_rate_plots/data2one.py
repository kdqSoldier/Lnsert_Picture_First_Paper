'''
@Description: 
@Author: QiLan Gao
@Date: 2025-03-28 17:25:04
@LastEditTime: 2025-04-06 22:40:00
@LastEditors: QiLan Gao
'''
import pandas as pd

def normalized():
    latloin=101.5/107.5/34.5/39

    # 读取数据（假设为CSV格式）
    data = pd.read_csv('strain_rate_plots\last_sheet2.eun_strain_rotation.txt', sep=r'\s+', header=0, engine='python')

    print("总列数:", len(data.columns))
    print("列名列表:", list(data.columns))

    min_lon = 101.5 # 根据实际需求设定
    max_lon = 107.5
    min_lat = 34.5
    max_lat = 39
    result=data
    filtered = result[(result['lon'] >= min_lon) & (result['lon'] <= max_lon) &
                    (result['lat'] >= min_lat) & (result['lat'] <= max_lat)]

    # 排除前两列，选择需归一化的列
    columns_to_normalize = result.columns[2:]

    # 最小-最大归一化
    normalized_data = data.copy()
    for column in columns_to_normalize:
        min_val = normalized_data[column].min()
        max_val = normalized_data[column].max()
        normalized_data[column] = (normalized_data[column] - min_val) / (max_val - min_val)

    # columns_to_save = ['lon', 'lat', 'exy']
    # normalized_data[columns_to_save].to_csv(r'strain_rate_plots\last_sheet2.eun_strain_rotation_one1.txt', sep='\t', index=False)
    normalized_data.to_csv(r'strain_rate_plots\last_sheet2.eun_strain_rotation_one1.txt', sep='\t', index=False)

def victorytogmtdata():
    data = pd.read_csv(r'draw_output\victory.xyz', sep=r'\s+', header=0, engine='python')
        # 在第3列之前插入一列，其列名设为 "new_col"，值全部为0

    # 在最后追加两列，每列的值均为0
    data["append_col1"] = 0
    data["append_col2"] = 0
    data["append_col3"] = 0

    # 保存修改后的数据到新的文件
    data.to_csv(r"draw_output\victory_modified.xyz", sep="\t", index=False,header=False)

if __name__ == "__main__":
    # normalized()
    victorytogmtdata()