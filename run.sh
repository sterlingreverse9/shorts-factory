set -e
sudo apt-get update
sudo apt-get install -y ffmpeg fonts-dejavu-core
pip install pillow
python cake.py
gh release create "v$GITHUB_RUN_NUMBER" short.mp4 sheet.jpg --title "Short $GITHUB_RUN_NUMBER" --notes "Auto render 2D"
