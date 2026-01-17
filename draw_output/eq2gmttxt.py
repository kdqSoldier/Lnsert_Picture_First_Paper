'''
@Description: Split USGS CSV into magnitude bins and export GMT-ready TXT.
@Author: QiLan Gao (modified)
@Date: 2025-09-11
'''
import os
import math
import re
import pandas as pd

# === 输入 CSV 路径（注意 Windows 路径要用 r"..." 或双反斜杠）===
csv_path = r"D:\OMEN_data\project\python\Lnsert_Picture_First_Paper\draw_output\query.csv"

# === 输出目录 ===
out_dir = "bins"
os.makedirs(out_dir, exist_ok=True)

# === 读取数据 ===
df = pd.read_csv(csv_path)

# 必需列：latitude / longitude / mag / place / time（新增：time 用来取年份）
required = {"latitude", "longitude", "mag", "place", "time"}
missing = required - set(df.columns)
if missing:
    raise ValueError(f"CSV 缺少必要列: {missing}")

# 过滤缺失/异常
df = df[["time", "latitude", "longitude", "mag", "place"]].dropna(subset=["latitude", "longitude", "mag", "time"])

# ---- 辅助函数 ----
def clean_place_text(place_text: str) -> str:
    """
    '200 km W of Oula Xiuma, China' -> 'Oula Xiuma'
    '110 km ENE of Wuwei, China'    -> 'Wuwei'
    'near the coast of Central Chile' -> 'near the coast of Central Chile'
    """
    if not isinstance(place_text, str):
        return ""
    s = place_text.strip()
    # 若包含 ' of '，取最后一个 ' of ' 之后
    if " of " in s:
        s = s.split(" of ", maxsplit=1)[-1]
    # 去掉最后一个逗号及其后内容（国家/大区）
    if "," in s:
        s = s.rsplit(",", 1)[0]
    # 规范空格
    s = re.sub(r"\s+", " ", s).strip()
    return s

def to_slug(s: str) -> str:
    """
    将地名转为 GMT 友好的下划线风格：'Oula Xiuma' -> 'Oula_Xiuma'
    去掉奇怪符号，只保留字母数字下划线；连续下划线压缩。
    """
    if not isinstance(s, str):
        return ""
    s = s.strip()
    s = s.replace("·", "_")  # 可选：处理人名/地名中的间隔点
    s = re.sub(r"[^\w\s-]", "", s)   # 移除非字母数字/空格/下划线/连字符
    s = re.sub(r"[\s-]+", "_", s)    # 空格/连字符 -> 下划线
    s = re.sub(r"_+", "_", s)        # 压缩多重下划线
    return s.strip("_")

# 可改：符号大小（cm）缩放函数（线性/非线性均可）
def mag_to_size_cm(m):
    # 线性：m * 0.08 cm（你之前已调小）
    return float(m) * 0.08
    # 非线性例：return (10 ** (0.3*(float(m)-3))) * 0.2

# 可选：给特定事件添加后缀（比如 mainshock）
# 你可以用 USGS/ISC 的 id 或时间戳做键；这里示例用 time 的日期部分做键
# 键示例：'1920-12-16' -> '_mainshock'
label_suffix_by_date = {
    "1920-12-16": "_mainshock",
    # "1927-05-22": "_mainshock",  # 需要的话打开
}

# 写文件（带一行注释头，GMT 用 -h1 跳过）
def write_points_file(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        f.write("# lon lat size(cm)\n")
        for lo, la, sz in rows:
            f.write(f"{lo:.5f} {la:.5f} {sz:.3f}c\n")  # c=厘米单位

def write_labels_file(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        f.write('# lon lat label\n')
        for lo, la, label in rows:
            # 不要任何引号；空格保留（你用 gmt text 时已不加引号，因此建议 label 不含空格→但你要空格，就保持命令正确传 -h1，或改为用引号）
            # 若你一定不要引号且 GMT 解析有问题，可把中间空格换成下划线：label = label.replace(" ", "_")
            f.write(f'{lo:.5f} {la:.5f} {label}\n')

# 震级分箱范围（按数据自动确定）
min_m = int(math.floor(df["mag"].min()))
max_m = int(math.ceil(df["mag"].max()))

# 额外：收集 M>=4 的合并文件
points_ge4, labels_ge4 = [], []

# 预先解析年份与日期
df["year"] = pd.to_datetime(df["time"], errors="coerce").dt.year
df["date"] = pd.to_datetime(df["time"], errors="coerce").dt.date.astype(str)

for lo in range(min_m, max_m):
    hi = lo + 1
    sub = df[(df["mag"] >= lo) & (df["mag"] < hi)].copy()
    if sub.empty:
        continue

    # 生成 points：lon lat size(cm)
    points = []
    for _, r in sub.iterrows():
        sz = mag_to_size_cm(r["mag"])
        points.append((r["longitude"], r["latitude"], sz))

    # 生成 labels：lon lat  M{mag:.1f} {year}_{PlaceSlug}{suffix}
    labels = []
    for _, r in sub.iterrows():
        place_core = clean_place_text(r["place"])
        place_slug = to_slug(place_core)
        year_str = str(int(r["year"])) if pd.notna(r["year"]) else ""
        suffix = label_suffix_by_date.get(r["date"], "")
        lbl = f'M{float(r["mag"]):.1f} {year_str}_{place_slug}{suffix}'
        labels.append((r["longitude"], r["latitude"], lbl))

    # 写出每个分箱文件
    points_path = os.path.join(out_dir, f"eq_M{lo}-{hi}_points.txt")
    labels_path = os.path.join(out_dir, f"eq_M{lo}-{hi}_labels.txt")
    write_points_file(points_path, points)
    write_labels_file(labels_path, labels)

    # 累加 M>=4 的合并
    if hi > 4:  # 当前箱上界>4，说明本箱包含 M>=4
        points_ge4.extend(points)
        labels_ge4.extend(labels)

# 写出 M>=4 合并文件（可选）
if points_ge4:
    write_points_file(os.path.join(out_dir, "eq_M4plus_points.txt"), points_ge4)
if labels_ge4:
    write_labels_file(os.path.join(out_dir, "eq_M4plus_labels.txt"), labels_ge4)

print(f"完成！已输出到：{os.path.abspath(out_dir)}")
