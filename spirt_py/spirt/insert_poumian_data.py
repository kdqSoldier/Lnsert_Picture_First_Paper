import pandas as pd
import numpy as np

def insert_intermediate_points(df: pd.DataFrame) -> pd.DataFrame:
    """
    在 df 中每两个连续点之间插入一个中间点（线性插值）
    其中 df 的列格式为: [编号, X, Y, Z]
    对于编号列，新插入的点编号采用 “原编号-下一个编号” 的形式
    """
    new_rows = []
    n = len(df)
    for i in range(n - 1):
        current = df.iloc[i].tolist()
        next_point = df.iloc[i+1].tolist()
        # 先保留当前点
        new_rows.append(current)
        # 计算中间点
        mid_x = (current[1] + next_point[1]) / 2
        mid_y = (current[2] + next_point[2]) / 2
        mid_z = (current[3] + next_point[3]) / 2
        mid_id = f"{current[0]}-{next_point[0]}"
        new_rows.append([mid_id, mid_x, mid_y, mid_z])
    # 最后一个点加入
    new_rows.append(df.iloc[-1].tolist())
    new_df = pd.DataFrame(new_rows, columns=df.columns)
    return new_df

if __name__ == '__main__':
    # 输入文件路径（请根据实际情况修改）
    input_file = r"poumian_vertical_all_pylith.xlsx"
    output_file = r"points_with_interpolated.xlsx"

    # 读取 Excel 数据（默认读取第一个sheet）
    df = pd.read_excel(input_file)

    # 插入中间点
    df_new = insert_intermediate_points(df)

    # 保存新的数据到 Excel
    df_new.to_excel(output_file, index=False)

    print("插值点生成并保存成功！")