'''
@Description: 
@Author: QiLan Gao
@Date: 2025-07-01 16:34:37
@LastEditTime: 2025-09-03 12:05:16
@LastEditors: QiLan Gao
'''

# -*- coding: utf-8 -*-
import numpy as np ,os ,datetime,math
import pandas as pd
from docx import Document
from docx.shared import Inches
import shutil

# 读取经纬度坐标数据——  数学——》GS84坐标系
def read_gps_coords_math(fault_path):
    """
      读取经纬度坐标数据，返回数学坐标系和GS84坐标系
    """
    fault_data_GS84_nosort , fault_data_math_nosort = [] , []
    with open(fault_path,"r") as f_data:
        f_datas = f_data.readlines()[1:]
        for line in f_datas:
            line_data=line.strip().split(",")
            # line_data_float = [float(line_data[1]),float(line_data[2]),round(float(line_data[3]),4)]
            line_data_float = [float(line_data[0])/1,float(line_data[1])/1]
            fault_data_math_nosort.append(line_data_float)
            # fault_data_GS84_nosort.append([(line_data_float[0]*111.1951-11031.6659)*1000,(line_data_float[1]*89.1357-2945.0435)*1000])
            # fault_data_GS84_nosort.append([(line_data_float[0]/1000+11031.6659)/111.1951,(line_data_float[1]/1000+2945.0435)/89.1357])
            fault_data_GS84_nosort.append([(line_data_float[0]/1+11031.6659)/111.1951,(line_data_float[1]/1+2945.0435)/89.1357])
    fault_data_math = sorted(fault_data_math_nosort, key=lambda x: x[0])
    fault_data_GS84 = sorted(fault_data_GS84_nosort, key=lambda x: x[0])
    # grid_x_flat_processed = (grid_x/1000 + 11031.6659) / 111.1951
    # grid_y_flat_processed = (grid_y/1000 + 2945.0435) / 89.1357
    # print(fault_data_math)
    return fault_data_math,fault_data_GS84


def red_fault_cubit(fault_path):
    """
      读取数学坐标数据，返回数学坐标系和GS84坐标系
    """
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


def read_pylith_ground_xlsx(file_path,sheet_name,multiple=1.0):
    """
    读取 pylith 模型数据文件，返回 DataFrame
    """
    # 读取数据
    df_math = pd.read_excel(file_path, sheet_name=sheet_name,
                       names=["x", "y", "z","Ve", "Vn","Vzong"])
    df_gs84 = pd.DataFrame()

    df_gs84['lon'] = (df_math['x']/1 + 11031.6659) / 111.1951
    df_gs84['lat'] = (df_math['y']/1 + 2945.0435) / 89.1357
    df_gs84['Ve'] = df_math['Ve']*multiple
    df_gs84['Vn'] = df_math['Vn']*multiple
    df_gs84['Vzong'] = df_math['Vzong']*multiple
    return df_math,df_gs84


def read_gnss_pd(file_path):
    """
    读取 GNSS 数据文件，返回 DataFrame
    """
    df = pd.read_csv(file_path, sep=r"\s+")
    return df


def read_csv(file_path,sep=","):
    """
    读取 GNSS 数据文件，返回 DataFrame
    """
    df = pd.read_csv(file_path, sep=sep)
    return df

def read_model_pd(file_path):
    """
    读取模型数据文件，返回 DataFrame
    """
    df = pd.read_csv(file_path, sep=r"\s+",header=None,names=["lon", "lat", "Ve","sVe", "Vn","sVn"])

    return df

def read_ven_pd_pec(file_path):
    """ 
    读取欧拉极数据文件，返回 DataFrame
    """ 
    # 读取前两行注释，提取数据名和列名
    with open(file_path, 'r', encoding='utf-8') as f:
        header_lines = [next(f).strip() for _ in range(2)]

    # 数据集名称
    data_name = header_lines[0].lstrip("#").strip()

    # 列名
    column_line = header_lines[1].lstrip("# Format:").strip()
    column_names = [col.strip() for col in column_line.split(",")]

    # 读取数据本体
    df = pd.read_csv(file_path, skiprows=2, header=None, names=column_names)

    # 设置 DataFrame 
    df.name = data_name

    # 第三步：展示前几行（可选）
    print(f"DataFrame 名称: {df.name}")
    print(df.head())
    return df

def read_Euler_Pole_pd(file_path):
    """
    读取欧拉极
    """    
    return read_ven_pd_pec(file_path)


def save_csv(df, file_path, index=False,sep=' ',header=True):
    """
    保存 GNSS 数据到文件
    """
    df.to_csv(file_path, index=index, sep=sep,header=header)

def read_get_gnss_diff_simulation(file_path):
    """
    读取 GNSS 差分模拟数据
    """
    df = pd.read_csv(file_path, sep=r"\s+")
    return df

def read_arcgis_data(gnss_file):
    gnss_file = gnss_file
    # gnss_file = r'GNSS_ALS.DAT' 
    # gnss_file = r'D:\ProJect\MATLAB\epc\2425424545.csv'
    df = pd.read_csv(gnss_file, sep='\t',header=None,skiprows=1,
                    names=["OBJECTID", "Shape", "lon","lat" ,"Ve", "Vn", "dVe", "dVn", "flag","Station", "TEST", "ytest2"])
    return df

def read_gnssmodel_gnssdat(file_name):
    file_name = file_name
    df = pd.read_csv(file_name, sep=' ')
    # station lon lat v_east(mm/yr) v_north(mm/yr) s_east(mm/yr) s_north(mm/yr) Ve_model Vn_model
    return df

def data2colname_gnssmodel_gnssdat(df):
    '''数据列名统一'''  

def read_insar_alsoNeoV(file_name,clomu_name='data'):

    df = pd.read_csv(file_name,sep=' ',names=['lon','lat',clomu_name])
    
    return df

def read_insar_allV(file_name,clomu_name='data'):

    df = pd.read_csv(file_name,sep=' ')
    
    return df

def read_arcgis_insar(file_name):
    
    df = pd.read_csv(file_name,sep='\t',skiprows=1,
                     names=["OBJECTID", "Shape", "lon","lat" ,"Ve", "Vn"])

    return df


from docx.oxml.ns import qn
from docx.shared import Pt
def set_font_songti(doc):
    """将文档所有样式字体设置为宋体"""
    style = doc.styles['Normal']
    style.font.name = u'宋体'
    style._element.rPr.rFonts.set(qn('w:eastAsia'), u'宋体')
    style.font.size = Pt(12)
    # 标题样式也设置为宋体
    for s in doc.styles:
        if s.type == 1:  # paragraph style
            s.font.name = u'宋体'
            s._element.rPr.rFonts.set(qn('w:eastAsia'), u'宋体')

def save_experiment_record(
    docx_path,
    img_path,
    params,
    params_norm,
    dx_std, dy_std, dx_rmse, dy_rmse,
    df_final,
    insar_file,
    insar_all_file,
    model_data_all
):
    """
    保存实验记录到 Word 文档
    """
    doc = Document()
    set_font_songti(doc)
    doc.add_heading('InSAR 欧拉极实验记录', 0)

    doc.add_heading('实验图片', level=1)
    doc.add_picture(img_path, width=Inches(5))

    doc.add_heading('输入数据文件', level=1)
    doc.add_paragraph(f"InSAR数据: {insar_file}")
    doc.add_paragraph(f"InSAR全部数据: {insar_all_file}")

    doc.add_heading('欧拉极参数', level=1)
    doc.add_paragraph(f"拟合参数: 纬度 = {params[0]:.3f}°, 经度 = {params[1]:.3f}°, 速率 = {params[2]:.4f} deg/Myr")
    doc.add_paragraph(f"标准化欧拉极: 纬度 = {params_norm[0]:.3f}°, 经度 = {params_norm[1]:.3f}°, 速率 = {params_norm[2]:.4f} deg/Myr")

    doc.add_heading('统计量', level=1)
    doc.add_paragraph(f"dx标准差: {dx_std:.4f}")
    doc.add_paragraph(f"dy标准差: {dy_std:.4f}")
    doc.add_paragraph(f"合成标准差: {np.sqrt(dx_std**2 + dy_std**2):.4f}")
    doc.add_paragraph(f"dxRMS: {dx_rmse:.4f}")
    doc.add_paragraph(f"dyRMS: {dy_rmse:.4f}")

    doc.add_heading('保留站点与最终残差', level=1)
    table = doc.add_table(rows=1, cols=len(df_final.columns))
    hdr_cells = table.rows[0].cells
    for i, col in enumerate(df_final.columns):
        hdr_cells[i].text = str(col)
    for _, row in df_final.iterrows():
        row_cells = table.add_row().cells
        for i, item in enumerate(row):
            row_cells[i].text = str(item)

    doc.add_heading('模型数据（前10行）', level=1)
    table2 = doc.add_table(rows=1, cols=len(model_data_all.columns))
    hdr_cells2 = table2.rows[0].cells
    for i, col in enumerate(model_data_all.columns):
        hdr_cells2[i].text = str(col)
    for _, row in model_data_all.head(10).iterrows():
        row_cells = table2.add_row().cells
        for i, item in enumerate(row):
            row_cells[i].text = str(item)

    doc.save(docx_path)
    print(f"实验记录已保存到 {docx_path}")

def save_experiment_folder(
    folder_prefix="实验记录docxANDdata",
    img_path='insar_velocity_map2.png',
    docx_path=None,
    insar_file='arcgis_insar.insatdat',
    insar_all_file='arcgis_insar_all.insatdat',
    csv_files=None
):
    """
    自动新建实验结果文件夹，并保存所有结果和原始数据文件
    """
    now_str = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    folder = f"{folder_prefix}\\insar_exp_{now_str}"
    os.makedirs(folder, exist_ok=True)

    # 复制图片
    if os.path.exists(img_path):
        shutil.copy(img_path, folder)
    # 复制word文档
    if docx_path and os.path.exists(docx_path):
        shutil.move(docx_path, folder)
    # 复制csv等结果文件
    if csv_files:
        for f in csv_files:
            if os.path.exists(f):
                shutil.copy(f, folder)
    # 复制原始数据
    if os.path.exists(insar_file):
        shutil.copy(insar_file, folder)
    if os.path.exists(insar_all_file):
        shutil.copy(insar_all_file, folder)
    print(f"实验所有结果已保存到文件夹：{folder}")


def append_experiment_summary(
    docx_path,
    img_path,
    threshold,
    dx_std, dy_std, dx_rmse, dy_rmse,
    params,
    lat_norm, lon_norm, rate_norm
):
    """
    追加实验结果到总Word文档
    """

    if os.path.exists(docx_path):
        doc = Document(docx_path)
        set_font_songti(doc)
    else:
        doc = Document()
        set_font_songti(doc)
        doc.add_heading('InSAR 欧拉极实验汇总', 0)

    doc.add_heading(f'实验时间：{datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', level=1)

    doc.add_paragraph(f"过滤系数 threshold = {threshold}")

    doc.add_heading('统计量', level=2)
    doc.add_paragraph(f"dx标准差: {dx_std:.4f}")
    doc.add_paragraph(f"dy标准差: {dy_std:.4f}")
    doc.add_paragraph(f"合成标准差: {math.sqrt(dx_std**2 + dy_std**2):.4f}")
    doc.add_paragraph(f"dxRMS: {dx_rmse:.4f}")
    doc.add_paragraph(f"dyRMS: {dy_rmse:.4f}")

    doc.add_heading('最终拟合欧拉极参数', level=2)
    doc.add_paragraph(f"纬度 = {params[0]:.3f}°, 经度 = {params[1]:.3f}°, 速率 = {params[2]:.4f} deg/Myr")
    doc.add_paragraph(f"标准化欧拉极：纬度 = {lat_norm:.3f}°, 经度 = {lon_norm:.3f}°, 速率 = {rate_norm:.4f} deg/Myr")

    doc.add_heading('速度场图', level=2)
    if os.path.exists(img_path):
        doc.add_picture(img_path, width=Inches(5))

    doc.add_page_break()
    doc.save(docx_path)
    print(f"实验汇总已追加到 {docx_path}")

def read_ground_PYandname(file_path):
    """
    读取 pylith 模型数据文件，返回 DataFrame
    """
    # 读取数据
    datadf = pd.read_csv(
        file_path, 
        sep=r"\s+",
        engine="python",
        skiprows=1,
        names=["lon", "lat", "Ve", "Se", "Vn", "Sn"]  # 指定列名
    )
    return datadf