@REM set GMT_SESSION_NAME=97401
gmt begin CN-regional-faults png
    gmt set FONT_TAG 8p,Times-Roman
    gmt set FONT_ANNOT_PRIMARY 12p,Times-Roman
    @REM gmt makecpt -Cmytopo.cpt -T-1500/6500/10 -Iz 
    @REM gmt grdimage earth_relief_15s.grd -JM20c -R99/110/33/40 -Ba1f0.5+f16p -BWseN -I+a-20+nt0.4+m0 -t35 -Cmytopo.cpt\
    gmt makecpt -Celevation -T1000/5000/10 
    gmt grdimage earth_relief_15s.grd -JM20c -R102.5/106.5/35.7/37.9 -Bya1f0.5+f16p -Bxa1f0.5 -BWseN -I+a-45+nt0.25+m0 -t25
    gmt plot D:\OMEN_data\project\GMT_DRAW\ResearchArea_NortheasternTibetan\china-geospatial-data-GB2312\CN-faults.gmt -W0.8p,black
    @REM gmt plot D:\ProJect\GMT_DRAW\ResearchArea_NortheasternTibetan\range_border_small.txt -W1.2p,black,- -A 
    @REM gmt velo D:\OMEN_data\project\GMT_DRAW\ResearchArea_NortheasternTibetan\gnss_ordos_last_neu_velocity_BQH.txt -Se0.2c/0.8/0 -A0.2c+e+h0+n -G#3a5fe1 -W0.5p,#3a5fe1
    @REM gmt text D:\ProJect\GMT_DRAW\ResearchArea_NortheasternTibetan\GNSS_name.txt -F+f7p,Helvetica-Bold,black+jMC -D0/0.2c

    @REM gmt convert D:\ProJect\GMT_DRAW\ResearchArea_NortheasternTibetan\china-geospatial-data-GB2312\CN-faults.gmt -aL="断层名称" -Td | gmt plot -Sqn1:+Lh+f6p,39
    
    gmt plot D:\OMEN_data\project\GMT_DRAW\ResearchArea_NortheasternTibetan\Gmt_my_fault_HAIYU.gmt -W2.2P,#BF1D2D
    gmt plot D:\OMEN_data\project\GMT_DRAW\ResearchArea_NortheasternTibetan\poumian_line.txt -W2.5p,black,- -A
    
    @REM gmt plot bins\eq_M4-5_points.txt -h1 -R102.5/106.5/35.7/37.9 -Sc  -W0.8p,black
    @REM gmt text bins\his.txt -h1 -R102.5/106.5/35.7/37.9 -F+f12p,Helvetica,black+jML -Dj0.14c/0
    @REM gmt plot bins\eq_M4-5_points.txt -h1 -R102.5/106.5/35.7/37.9 -Sc  -W0.8p,black
    gmt plot bins\eq_M5-6_points.txt -h1 -R102.5/106.5/35.7/37.9 -Sc -G#f1c40f -W0.8p,black
    gmt text bins\eq_M5-6_labels.txt -h1 -R102.5/106.5/35.7/37.9 -F+f12p,Helvetica,black+jML -Dj0.14c/0
    gmt plot bins\eq_M6-7_points.txt -h1 -R102.5/106.5/35.7/37.9 -Sc -G#e67e22 -W0.8p,black
    @REM gmt text bins\eq_M6-7_labels.txt -h1 -R102.5/106.5/35.7/37.9 -F+f12p,Helvetica,black+jML -Dj0.14c/0

    gmt plot bins\eq_M7-8_points.txt -h1 -R102.5/106.5/35.7/37.9 -Sc -G#ab1d22 -W0.8p,black
    @REM gmt text bins\eq_M7-8_labels.txt -h1 -R102.5/106.5/35.7/37.9 -F+f12p,Helvetica,black+jML -Dj0.14c/0


    gmt legend draw_output\size_legend.txt -DjBR+w3.5c+o0.2c/0.2c -F+p0.5p+gwhite -C0.1c/0.1c

    @REM gmt colorbar -G0/6500 -Dx0.3c/0.5c+w5c/0.2c+h  -Bx0a1500+f12p,Times-Roman
    gmt colorbar -Dx0.5c/0.7c+w5c/0.2c+h  -Bx0a1000
    echo 109.4 38.5 5mm/yr | gmt text -F+f14p,4,black
    echo 108.25 38.49 5 0 0 0 0 | gmt velo -Se0.2c/0.8/0 -A0.4c+e+h0+n -Gblack -W0.8p,black
    gmt inset begin -DjTR+w6.56c/3.04c+o-2.0c/-0.5c
        gmt set MAP_FRAME_TYPE inside
        gmt set MAP_FRAME_PEN 2p
        gmt set FONT_ANNOT_PRIMARY 8P,Times-Roman
        gmt set MAP_ANNOT_OFFSET_PRIMARY 2P
        gmt makecpt -Cearth -T0/6000/100 -Z
        @REM gmt grdimage earth_relief_01m.grd -R71/115/24/46 -JM? -CTibet.cpt -BWSlb -Ba10,4
        gmt grdimage earth_relief_01m.grd -R71/110/24/42 -JM4.56c -BWSlb -Ba10,4 -Celevation
        @REM gmt grdimage earth_relief_01m.grd -R71/110/24/42 -JM? -BWSlb -Ba10,4 -Celevation
        # 102.5/106.5/35.7/37.9
        @REM echo 102.5 35.7 106.5 37.9 | gmt plot -Sr+s -W1.5p,red 
        gmt plot D:\OMEN_data\project\python\Lnsert_Picture_First_Paper\ResearchArea_NortheasternTibetan\china-geospatial-data-GB2312\inset_red_area.txt -R71/110/24/42 -JM4.56c -W1.5p,red -L


        echo 88 32 Tibetan Plateau | gmt text -F+f9p,4,black -Gwhite
    gmt inset end

    @REM gmt set PS_CHAR_ENCODING Standard+
    @REM chcp 936
    @REM echo 104.2 38.8 鄂尔多斯块体 | gmt text -F+f15p,39,black 
    @REM gmt set PS_CHAR_ENCODING Standard+
    @REM chcp 936
    @REM echo 108.2 37.2 阿拉善块体 | gmt text -F+f15p,39,black
    @REM gmt set PS_CHAR_ENCODING Standard+
    @REM chcp 936
    @REM echo 102.3 34.0 青藏高原块体 | gmt text -F+f15p,39,black

    @REM gmt basemap -JM20c -R99/110/33/40 -Ba1f0.5,4 -BWseN

    gmt set PS_CHAR_ENCODING Standard+
    chcp 936
    @REM gmt legend D:\OMEN_data\project\python\Lnsert_Picture_First_Paper\ResearchArea_NortheasternTibetan\legend_samll.txt -DjBR+w3.5c+o0.1c/0.1c -F16p,4+p1p+gwhite
    @REM gmt plot Gmt_my_fault_HAIYU.dat -W1.0P,red
gmt end show


@REM gmt begin CPT
@REM gmt makecpt -CSCM/bilbao -T-1/1/0.25
@REM gmt colorbar -Dx0c/0c+w10c/1c+h -B0
@REM gmt end show

@REM gmt inset begin -DjTR+w13c/7c+o-0.8c/0c
@REM     gmt set MAP_FRAME_TYPE inside
@REM     gmt set MAP_FRAME_PEN 2p
@REM     gmt set FONT_ANNOT_PRIMARY 8P,Times-Roman
@REM     gmt set MAP_ANNOT_OFFSET_PRIMARY 2P
@REM     gmt makecpt -Cearth -T0/6000/100 -Z
@REM     gmt grdimage @earth_relief_01m.grd -R71/115/24/46 -JM? -CTibet.cpt -BWSlb -Ba10
@REM     echo 101 33 110 40 | gmt plot -Sr+s -W2p,red 
@REM     echo 93 32 Tibetan Plateau | gmt text -F+f15p,4,black -Gwhite
@REM gmt inset end

@REM set GMT_SESSION_NAME=97401
@REM gmt begin CNs png
@REM     gmt basemap -JM20c -R99/110.5/33/40
@REM     echo 109.8 39.8 5mm/yr | gmt text -F+f10p,4,black
@REM     echo 108.8 39.79 5 0 0 0 0 | gmt velo -Se0.15c/0.8/0 -A0.1c+e+h0+n -Gblack -W0.5p,black
@REM     gmt plot D:\ProJect\GMT_DRAW\ResearchArea_NortheasternTibetan\range_border_small.txt -W1.2p,black,- -A
@REM     echo 109.8 37.0 5mm/yr | gmt text -F+f10p,4,black
@REM gmt end show