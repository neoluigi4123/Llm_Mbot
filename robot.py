"""
Robot main script
"""

from communication import POST, GET
from time import sleep
    
def move(action: str):
    # list of different Msg:
    # - 'ping': check system availability
    # - 'stop': Keep the robot still
    # - 'move forward': Go forward
    # - 'move backward': Go backward
    # - 'turn right': turn right
    # - 'turn left': turn left

    POST(action)
    for i in range(10):
        result = GET()
        if result is None:
            sleep(0.5)
        else:
            if result  == "Hello from Arduino":
                print(result)
                break

    return"Robot moved"