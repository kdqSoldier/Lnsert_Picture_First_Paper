'''
@Description: 生成pylith模拟使用的粘弹性TXT文件
@Author: QiLan Gao
@Date: 2024-12-16 15:52:25
@LastEditTime: 2025-10-06 12:12:35
@LastEditors: QiLan Gao
'''
import os
# 自动获取数据文件路径
current_dir = os.path.dirname(__file__)

# 设置范围
start_value = 19  # 开始值
end_value = 20 # 结束值
log_num = 8

# 输出文件路径
output_file = 'generated_grid_with_repeated_first_value.txt'

output_file = os.path.join(current_dir, "..", "output_result", output_file)
with open(output_file, 'w') as f:
    # 按照范围生成数据
    for i in range(start_value, end_value + 1):
        for j in range(start_value, end_value + 1):
            # 输出第一列值五次，然后是第二列值
            f.write(f"{0**i:.1e}\t{log_num*10**i:.1e}\t{log_num*10**i:.1e}\t{log_num*10**i:.1e}\t{log_num*10**i:.1e}\t{0**j:.1e}\t{log_num*10**j:.1e}\t{log_num*10**j:.1e}\t{log_num*10**j:.1e}\t{log_num*10**j:.1e}\n")

print(f"数据已保存为 {output_file}")
