set -e
sudo apt-get update
sudo apt-get install -y ffmpeg fonts-dejavu-core
pip install pillow
B=https://zapier-dev-files.s3.amazonaws.com/cli-platform/20811
g(){ curl -fsSL -o a$1.mp3 "$B/$2"; }
g 1 'SbSxiW4Jwpc235fJi0RdQ1u2Z7GF_yrRIO4FlqhPykms3hv_OP82Jz7fC7-VUIAFXxmj3RKragJE39QasyRefxGxw0kXiU1fEivyCAsPILp5aflbMwWTWTWJ8ZIK0435Fid-Z2jaNuKIUaDewXVaYV2KgQRF2fvRpstLeRlLA9E'
g 2 '8fs6bqsF2b0PjTns21WFOUdgGlKKagf3dCUF-6nx_2L2j6GrmHp6QohpiVAGcCDML5xIGau1uK_4mP5BnJxjbnAz7CrP7kIuvsmaaSMLMcu_cYVxOBwPgBEykabLfm0S5suXIKJ5tzFZOTsyxTi8-43Sc6B5hEZIfO9-d9O6JWo'
g 3 'Tjp9OWXcfwGJIbR6xz_lHOqept05uQkLr8aSMFlzyMcdpn2O7aizkRRYhHrhhc3OVuRw1f_0OBlHPvHwlPTNheTnDGalZf4OED0vptKJRQN1tCxuR9gCXca0Ayxye4VfY9oQoIrQQNLP7vuMO-6JFZT71T1cS4h-pYRZIUKYADs'
g 4 'PLsMeBYo0iKFXpWdQvFcjEHJCKozbDZF_ptZCbbyGnuuJeIHb8ryX1LV8DwxYaxgLFYaJC4gPmHwLDHExYi35EUrVRZTrZXRb01ceZ-Mjr6LdgZSft_zl8w-LCYqwgMy-N3VNT_eCEgiIQiOKEJLgqXdE2kwDzzp4b-ikOrAHuU'
python foot.py
gh release create "v$GITHUB_RUN_NUMBER" short.mp4 sheet.jpg --title "Short $GITHUB_RUN_NUMBER" --notes "Auto render 2D"
