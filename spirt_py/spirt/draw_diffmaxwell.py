'''
@Description: 这是Ubuntu下重命名的脚本
@Author: QiLan Gao
@Date: 2025-01-08 09:27:36
@LastEditTime: 2025-02-19 22:20:53
@LastEditors: QiLan Gao
'''
import os
import pandas as pd
import re


def list_first_level_paths(root_dir):
    """
    列出指定路径下的一级子目录和文件路径。
    :param root_dir: 根目录路径
    :return: 一级目录和文件的路径列表
    """
    first_level_paths = []  # 保存一级目录和文件路径

    # 遍历 root_dir 下的所有内容，只处理一级
    for item in os.listdir(root_dir):
        item_path = os.path.join(root_dir, item)
        first_level_paths.append(item_path)

    return first_level_paths

def read_excel_two_newexcel(excel_filename):
    sheets = pd.read_excel(excel_filename, sheet_name=None)
    num_sheets = len(sheets)  
    sheet_names = list(sheets.keys())
    print(sheet_names)


if __name__ == "__main__":
    # script_dir = os.path.dirname(os.path.abspath(__file__))
    root_directory = "/home/aduser/disk_sim/HaiYuan_Py/maxwell_diff/" 
    two_directory = "/pylith_setting"
    paths = list_first_level_paths(root_directory)
    
    # 打印所有路径
    print("\n".join(paths))    
    for path in paths:
        raturn_data_lock  , raturn_data_maxwell = [] , []
        print("$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$\n")
        path_all=path+two_directory+"/"
        new_name_maxwell =""
        for key,value in raturn_data_maxwell:            
            new_name_maxwell = new_name_maxwell+key[:1]+str((value))
            new_name_maxwell = new_name_maxwell.replace("+", "")

        new_filename = root_directory+"/HaiYuan_cubit_Max"+new_name_maxwell+"_"+raturn_data_lock[0][0]+str(int(raturn_data_lock[0][1]))
        print(new_filename)
        os.rename(path, new_filename)
    pass