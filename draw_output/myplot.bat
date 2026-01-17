set GMT_SESSION_NAME=97401
gmt begin suduchang_test png
@REM gmt begin suduchang_HAUYUAN png
    gmt set MAP_FRAME_TYPE = fancy
    gmt set FONT_TAG 8p,Times-Roman
    gmt set FONT_ANNOT_PRIMARY 8p,Times-Roman,black 

    @REM gmt grdimage @earth_relief_15s.grd  -JM20c -R98/111/32/41.5 -Ba2f1 -BWSen -Ctopo -I+a-45+nt0.2+m0
    gmt grdimage earth_relief_15s.grd  -R99/110/29/44 -Ba1f1 -BWSen -Ctopo -I+a-45+nt0.2+m0
    @REM gmt grdimage @earth_relief_15s.grd -JM20c -R102.7/107.5/34.2/37.5 -Ba1f1 -BWSen -Ctopo -I+a-45+nt0.2+m0
    @REM gmt basemap -JM20c -R100/110/30/45 -Ba1f1 -BWSen+g238
    @REM gmt basemap -JM20c -R98/111/32/41.5 -Ba2f1 -BWSen

    gmt plot Gmt_my_fault_HAIYU.dat -W1.6P,black
    @REM gmt plot Gmt_my_fault_LPSDL.txt -W1.6P,255/48/48
    @REM gmt plot Gmt_my_fault_XQLDL.txt -W1.6P,255/48/48
    @REM gmt plot Gmt_my_fault_YCDL.txt -W1.6P,255/48/48
    @REM gmt plot Gmt_my_fault_YXJQ1.txt -W1.6P,255/48/48
    @REM gmt plot Gmt_my_fault_YXJQ2.txt -W1.6P,255/48/48
    @REM gmt plot Gmt_my_fault_ZLH.txt -W1.6P,255/48/48

    @REM gmt velo gnss_ordos_last_neu_velocity1.txt -Se0.3c/0.0/0 -A0.2c+e+h0+n -Gblue -W0.2p,blue
    gmt velo gnss_ordos_last_neu_velocity_small.txt -Se0.15c/0.95/0 -A0.1c+e+h0+n -G58/95/205 -W0.5p,58/95/205
    @REM gmt velo interpolated_data_84.txt -Se0.15c/0.95/0 -A0.1c+e+h0+n -G58/95/205 -W0.5p,58/95/205
    @REM gmt velo gnss_ordos_last_neu_velocity_bqh.txt -Se0.1c/0.95/0 -A0.15c+e+h0+n -G0/100/0 -W0.2p,0/100/0
    @REM gmt velo test -Se0.2c/0.0/0 -A0.15c+e+h0+n -Gblack -W0.2p,black
    @REM gmt velo test -Se0.2c/0.0/0 -A0.15c+e+h0+n -Gred -W0.2p,red
    gmt velo doundsmall.txt -Se0.2c/0.95/0 -A0.15c+e+h0+n -Gblack -W0.2p,black
    @REM Does not include fault movement data
    @REM gmt velo PYLITH_result_nofauli.txt -Se0.2c/0.95/0 -A0.15c+e+h0+n -Gblack -W0.2p,black
    @REM Contains HAIYUAN fault movement data
    @REM gmt velo pyllith_result_HAUYUAN.txt -Se0.2c/0.95/0 -A0.15c+e+h0+n -Gblack -W0.2p,black
    @REM gmt velo pyllith_result_HAIYUAN_CHANGEFREEP.txt -Se0.2c/0.95/0 -A0.15c+e+h0+n -Gblack -W0.2p,black
    @REM gmt velo  RESULT20.TXT -Se0.2c/0.95/0 -A0.15c+e+h0+n -Ggreen -W0.2p,green
    @REM gmt velo  RESULT60.TXT -Se0.2c/0.95/0 -A0.15c+e+h0+n -Gblue -W0.2p,blue
    @REM gmt velo  RESULT100.TXT -Se0.2c/0.95/0 -A0.15c+e+h0+n -Gblack -W0.2p,black
    @REM gmt velo  poumian.txt -Se0.3c/0.0/0 -A0.1c+e+h0+n -Gred -W0.5p,red
    @REM gmt velo interpolated_data_84.txt -Se0.15c/0.0/0 -A0.1c+e+h0+n -G58/95/205 -W0.5p,58/95/205
    @REM gmt velo  poumiancopy.txt -Se0.3c/0.0/0 -A0.1c+e+h0+n -Gred -W0.5p,red

    gmt text -F+f4p,0.5,blue settext.txt

    gmt plot fault_blue.dat -W0.5p,GRAY60
    gmt plot fault_orange.dat -W0.5p,GRAY60
    gmt plot fault_red.dat -W0.5p,GRAY60

    gmt plot poumian_line.txt -W1p,red

    @REM gmt text labels.txt -F+f15p,black+jCM -D0.2c/0.2c

    @REM gmt plot range_border_small.txt  -W1.0p,black,- -A
    @REM gmt plot range_border_all.txt -W1.0p,black,- -A

    echo 101.1 33.2 102.9 33.6 | gmt plot -Sr+s -W0.5p,black -Gwhite
    echo 109.7 41 5mm/yr | gmt text -F+f12p,4,black
    @REM echo 107.1 37.38 5mm/yr | gmt text -F+f13p,4,black
    @REM echo 106.5 37.38 5 0 0 0 0 | gmt velo -Se0.3c/0.95/0 -A0.2c+e+h0+n -Gblack -W0.5p,black

gmt end show
