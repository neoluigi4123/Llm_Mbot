import requests
import time
from datetime import datetime

URL = "http://192.168.43.1:8081/shot.jpg"

def get_cam():
    try:
        img = requests.get(URL)
        filename = datetime.now().strftime("snapshot_%Y%m%d_%H%M%S.png")
        with open(filename, "wb") as f:
            f.write(img.content)
        return(filename)
    except Exception as e:
        return("Error:", e)