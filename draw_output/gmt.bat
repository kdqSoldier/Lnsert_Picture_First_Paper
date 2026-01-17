@echo off
REM ===== 设置参数 =====
REM 注意：不要在等号两边加空格
set INPUT=draw_output\shear_strain_rate_small.xyz
set OUTPUT=strain_rate_plots\shear_strain.png
set REGION=96/110/33/40
set GRID_INTERVAL=1

REM ===== 将所有命令放到 GMT 现代模式块中 =====
gmt begin shear_strain png
    gmt set MAP_FRAME_TYPE=fancy
    gmt set FONT_TAG=8p,Times-Roman
    gmt set FONT_ANNOT_PRIMARY=8p,Times-Roman,black
    REM 数据插值
    gmt surface %INPUT% -R%REGION% -I%GRID_INTERVAL% -Gshear_strain.nc -V

    REM 设置地图底图
    gmt coast -R%REGION% -JM15c -Glightgray -Baf -BWSen+t"shear (exy)" -N1/0.5p,red -W0.2p

    REM 绘制插值后的应变率（颜色填充+等高线）
    gmt grdcontour shear_strain.nc -C1e-6 -W0.5p,black
    gmt grdcontour shear_strain.nc -C1e-6 -W0.5p,black -A1e-6+f8p

    REM 添加颜色条
    gmt colorbar -DJBC+w10c+h -Bxa0.1e-6+l"strain (s^{-1})" -G-1e-6/1e-6

    REM 可选：叠加原始数据点
    @REM gmt plot %INPUT% -Sc0.2c -Gblack -W0.5p,white
gmt end show


