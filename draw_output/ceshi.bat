
gmt begin shear_strain png
    gmt xyz2grd shear_strain_rate.xyz -R<minX>/<maxX>/<minY>/<maxY> -I<grid_interval> -Gshear_strain.nc
    gmt grdimage shear_strain.nc -J<projection> -Ccoolwarm -Baf -BWSen+t"Shear Strain Rate"
    gmt colorbar -DJBC+w10c+h -Bxa0.1+l"Strain Rate (s^{-1})"
gmt end
