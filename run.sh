set -e
sudo apt-get update
sudo apt-get install -y ffmpeg fonts-dejavu-core libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libxkbcommon0 libsm6
pip install bpy==4.2.0 pillow faster-whisper
curl -fsSL -o voice.mp3 'https://zapier-dev-files.s3.amazonaws.com/cli-platform/20810/CrB_wXnX8gXmw7axR0RR_Ym3bGaLLSMZ5DZamtTg8Whwy5veEpNN_Ui5oGO_Zqo7KIEU-17OPIVXfUonBf_xlEXakHRU1eDq0hArGZF9YIUHW22BR8ZZKx1a1mWAUUaWTLSsoQmAb33xwcBXlrsLrz1za7YEZZr77itOHbsbvkk'
# fast mode: fewer frames, samples and light bounces
sed -i 's/^FPS = 12/FPS = 8/; s/samples = 10/samples = 3/; s/max_bounces = 4/max_bounces = 2/' render.py
python render.py
gh release create "v$GITHUB_RUN_NUMBER" short.mp4 sheet.jpg --title "Short $GITHUB_RUN_NUMBER" --notes "Auto render"
