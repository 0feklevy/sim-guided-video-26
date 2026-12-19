#!/bin/zsh
# usage: render.sh fig.svg outdir   ->  outdir/fig1-pipeline.png (2400 px wide) and .pdf (170 mm wide)
S=${0:a:h}; SVG=${1:a}; OUT=${2:a}
H=$(grep -o 'viewBox="0 0 1700 [0-9]*"' $SVG | grep -o '[0-9]*"$' | tr -d '"')
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
printf '<!doctype html><html><head><style>html,body{margin:0;padding:0;background:#fff}svg{display:block}</style></head><body>%s</body></html>' "$(cat $SVG)" > $S/png.html
"$CH" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1.4117647 --window-size=1700,$H --screenshot=$OUT/fig1-pipeline.png file://$S/png.html >/dev/null 2>&1
HMM=$(echo "scale=3; $H/10" | bc)
printf '<!doctype html><html><head><style>@page{size:170mm %smm;margin:0}html,body{margin:0;padding:0}svg{display:block;width:170mm;height:%smm}</style></head><body>%s</body></html>' $HMM $HMM "$(cat $SVG)" > $S/pdf.html
"$CH" --headless=new --disable-gpu --no-pdf-header-footer --print-to-pdf=$OUT/fig1-pipeline.pdf file://$S/pdf.html >/dev/null 2>&1
rm -f $S/png.html $S/pdf.html
echo "H=$H"
