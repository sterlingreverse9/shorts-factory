set -e
sudo apt-get update
sudo apt-get install -y ffmpeg fonts-dejavu-core
pip install pillow
B=https://zapier-dev-files.s3.amazonaws.com/cli-platform/20813
g(){ curl -fsSL -o a$1.mp3 "$B/$2"; }
g 1 'u-ZlcKQHse7w9oYYGrrhX8tlXigMsRZlFkDc-8U_V_tFs3HR0rpXYvH8eI4dR_wO-BuWWM7UHF1giFBauNQDONYzYmS7i1fc1VvBOALhd8OpaA_2SIUM31ZVySpC3vQTqK5-NyIPEAnB_ezsJPb-EcflxjwpJL1d0iLzWzRTX8I'
g 2 'Zldk-fdiwqNwU67gcoy4Lv3xRvrXNpqw_9AtibGtound_OZs3jAQXCJvvmcGIsj_WExecdIh2v5sMXcvTC-5enoRpT3XyWjklQMUyu5orV8rmCiYqAifLK0gzQgstydW0IGugUETAu9Tiz26aildkySvWN0BidZQOCt3j2_61JU'
g 3 '6MKFZGqyRWyqqsEzzxQ_28fvuunJFJyxM52GJKk5mzKQKhDG520RiDWBT1UsciIfNlrRxb7ciNG1G_rp_3qqrKbRbtMNrLc9mbubxyXn_MqS5fhQj_5sKvVqw80uYnj80NF-4KtWkmEZgFm3--uFdxPt9qhDPCkWoh3oAj-gRaI'
g 4 'cUFRITw3Cd9k6JUrwbD3s_Bp7PRZofUmuTSVCN38b_a4VVhAW3D_jXlaHdqbdcCRd5CTIwWP5qXLstCyLXX9aosjSttzuPNihvGgVdTeb17XWAsxFdzS8GsKPGukz6_9LVQOYkfdS_1kGj4Pu6SuQw_wt5AUGImEqSFqtKgyWYQ'
g 5 '7byrmSX1aS5mUvAyynO-FpaEzP1tPXC3zqrO80s9MAA5QBn1uRJeFdYn_zHd7YnZuFltQPKjyETOFzfE1f5Tdi-DSUMfMp2OGuodRBGng8CnD79wwdRn1l90SylKBfaFm2W5etfSsEUeR7R-BuPM981u7L8-kqZbvGWm7KP5vtE'
g 6 'NGsO6i4vvX5OQm4Xvpj3xZ5B2CnWgpLg_WwAlCuLBNVIN7QFTPsq4I65P9rK0KtuK0RmadQ7cYOduwZU9602VLD7JLZn_Or0L7mtbFKP0dtr8V0Z3mLa-CgigD0QwAvh1snBPLqe2RX0Rfu_i1qZg9F-jVgeAEtBAu7uG9vvjNY'
g 7 'OQWs8QYW-UIaw9XBW0FoykHtXytnewpMYM6evrI0GwK-8L8waMi5elZLVBhQOzUkw_Jjb-gNvxK7Zi44xLLO4jgyXVPl_MxNUYF5Pk4ezZdsJ1GUQXQMgBDj0LOAyrp8rSLSJR6z00XVoL4dU5iXWFMEgubzSImKvn-4WGzEoMc'
# line 7 holds both halves of the question; split it for the last two scenes
ffmpeg -y -loglevel error -i a7.mp3 -af silencedetect=noise=-35dB:d=0.25 -f null - 2> s.txt || true
T=$(grep -o 'silence_end: [0-9.]*' s.txt | awk '$2>1.2{print $2; exit}')
T=${T:-2.4}
ffmpeg -y -loglevel error -i a7.mp3 -ss "$T" a8.mp3
ffmpeg -y -loglevel error -i a7.mp3 -t "$T" h.mp3 && mv h.mp3 a7.mp3
python mirror.py
gh release create "v$GITHUB_RUN_NUMBER" short.mp4 sheet.jpg --title "Short $GITHUB_RUN_NUMBER" --notes "Auto render 2D"
