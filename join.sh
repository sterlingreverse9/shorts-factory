set -e
sudo apt-get update
sudo apt-get install -y ffmpeg
ls out/*.jpg | wc -l
ffmpeg -y -framerate 20 -i out/%05d.jpg -vf scale=1080:1920:flags=lanczos -c:v libx264 -crf 19 -pix_fmt yuv420p short.mp4
gh release create "d$GITHUB_RUN_NUMBER" short.mp4 --title "3D short $GITHUB_RUN_NUMBER" --notes "3D render"
