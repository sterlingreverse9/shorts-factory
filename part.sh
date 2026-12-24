set -e
sudo apt-get update
sudo apt-get install -y fonts-dejavu-core libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libxkbcommon0 libsm6
pip install bpy==4.2.0 pillow
python scene3d.py "$1" > render.log || { tail -40 render.log; exit 1; }
ls out | wc -l
