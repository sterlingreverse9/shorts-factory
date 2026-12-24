set -e
sudo apt-get update
sudo apt-get install -y ffmpeg fonts-dejavu-core
pip install pillow
python3 -c "import cake; cake.INTRO,cake.DUR=2.4,2.6; cake.audio()"
ls out/*.jpg | wc -l
ffmpeg -y -framerate 24 -i out/%05d.jpg -i sfx.wav -vf scale=1080:1920:flags=lanczos -af loudnorm=I=-16:TP=-1.5 -c:v libx264 -crf 19 -pix_fmt yuv420p -c:a aac -ar 48000 -b:a 192k -shortest short.mp4
ffmpeg -y -i short.mp4 -vf "fps=16/43,scale=270:480,tile=4x4" -frames:v 1 sheet.jpg
gh release create "d$GITHUB_RUN_NUMBER" short.mp4 sheet.jpg --title "3D short $GITHUB_RUN_NUMBER" --notes "3D render"
