BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
t() { s=$(date +%s); "$BL" -b --python build_nami.py -- "$@" > log_g_$(basename "$1").txt 2>&1; echo "$(basename "$1") $(( $(date +%s)-s ))s" >> final_n2/zeiten.txt; }
t "C:/Users/mauri/Desktop/Claude/Nami-Blender/tests/nami3d/clean/final_n2/kopf" views '{"samples":128,"pct":100,"rim":140,"lens":105,"tgt":[0,-0.05,0.24],"ch":0.32,"views":[30,-30],"pose":"sit","expr":"freudig"}'
t "C:/Users/mauri/Desktop/Claude/Nami-Blender/tests/nami3d/clean/final_n2/stand" views '{"samples":128,"pct":100,"rim":110,"lens":72,"tgt":[0,-0.01,0.195],"ch":0.29,"views":[0,35,90,180],"blend_out":"C:/Users/mauri/Desktop/Claude/Nami-Blender/tests/nami3d/clean/final_n2/nami_n2_stehend.blend"}'
t "C:/Users/mauri/Desktop/Claude/Nami-Blender/tests/nami3d/clean/final_n2/sit" views '{"samples":128,"pct":100,"rim":110,"lens":72,"tgt":[0,-0.01,0.195],"ch":0.29,"views":[0,35,90,180],"pose":"sit","blend_out":"C:/Users/mauri/Desktop/Claude/Nami-Blender/tests/nami3d/clean/final_n2/nami_n2_sitzend.blend"}'
t "C:/Users/mauri/Desktop/Claude/Nami-Blender/tests/nami3d/clean/final_n2/E" expr '{"samples":128,"pct":100,"rim":110,"lens":105,"tgt":[0,-0.05,0.24],"ch":0.32,"deg":15,"pose":"sit"}'
t "C:/Users/mauri/Desktop/Claude/Nami-Blender/tests/nami3d/clean/final_n2/T" turn '{"samples":48,"pct":60,"rim":110,"lens":72,"tgt":[0,-0.01,0.195],"ch":0.29,"frames":144}'
echo N2_DONE
