set -e
sudo apt-get update
sudo apt-get install -y ffmpeg fonts-dejavu-core
pip install pillow
B=https://zapier-dev-files.s3.amazonaws.com/cli-platform/20811
g(){ curl -fsSL -o a$1.mp3 "$B/$2"; }
g 1 'G4sGj55Qzmb7Nxse6zegCKsZpLYfwcWuN2wFZv4l_wq2m8hzFrl_BSexo7KdHErdoLli6NfTk30nW4QdrOC70_Ud3GvNxS3RdJlTnYoyW3nrXeCEC1ktlkyNfIAAcDaDOSgysnzypT1hFIMm-aRopdJdYdrK_etV6W6xyVl113E'
g 2 'aig_fFQ-UKMXE29ekm4KVMLSnWzf0MtIr3O4ahN0npo9qY0rOe1XDLw13W7dHwyIVe0U-Yt0y-Ueb487mlWnM9irqqCmaIE4uxzv9Z9RODXWleSoEF3DlTTyaGCgnFCfHvaEzGyOhyIL2EezRUOUwTkPvc9iAIjS_0srTBv9jOo'
g 3 '5-FITqhCjuEolNCVLBlr_qlwlHC1JIPAbbCYr_obVQkIDUOdxV3ts-RTJRHKPOTUfj1OBBEHjSA5RrzIqiSJvZ8C7yZikcOh1IkqRN3Elrw_wEBk2uRRoB_tZUo6mUNNdHRwcy2NkgslEUbvr7mkDahh4KWFeCMz8HHdiR5VDtQ'
python blind.py
gh release create "v$GITHUB_RUN_NUMBER" short.mp4 sheet.jpg --title "Short $GITHUB_RUN_NUMBER" --notes "Auto render 2D"
