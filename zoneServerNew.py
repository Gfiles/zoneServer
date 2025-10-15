import cv2
import numpy as np
import time
import socket
import math
import json
import os
import sys
import time
import serial #pip install pyserial
import serial.tools.list_ports

def on_exit(signal_type):
   print('caught signal:', str(signal_type))
   
def readConfig(settingsFile): 
   if os.path.isfile(settingsFile):
      with open(settingsFile) as json_file:
         data = json.load(json_file)
   else:
      data = {
            "doc": "Configuration File Description",
            "debug": false,
            "tcpServerIP": "0.0.0.0",
            "tcpPort": 24242,
            "useTcp": true,
            "doc_sendMsg" : "always, onChange",
            "sendMsg": "always",
            "square_center" : [(940, 600), (920, 410), (910, 250), (890, 100),
                 (580, 590), (590, 400), (600, 230), (610, 90),
                 (220, 580), (260, 390), (290, 220), (320, 70)],
            "square_size" : [40, 20, 20, 20, 40, 20, 20, 20, 50, 20, 20, 20],
            "colors" : {
                "1" : (48, 79, 33),
                "2" : (7, 36, 133),
                "3": (3, 107, 170),
            },
            "tolerance" : 32,
            "showCamera" : false
        }

      # Serializing json
      json_object = json.dumps(data, indent=4)

      # Writing to config.json
      with open(settingsFile, "w") as outfile:
         outfile.write(json_object)
   return data

def main():
    global message
    global lastMessage
    if serialOn:
      for items in serials:
         strData = items.readline().strip().decode()
         if len(strData) > 0:
            if debug:
               print(strData)
            index = msgPosition.find(strData[0])
            if strData[0] in msgPosition:
               nfcID = strData[2:]
               if debug:
                  print(nfcID)
               for i in range(len(frutas)):
                  try:
                     foundID = frutas[i].index(nfcID)
                     if debug:
                        print(f"foundID = {foundID}")
                     message[index] = str(i+1)
                     break
                  except ValueError:
                     if debug:
                        print(f"No Tags")
                        pass
                     message[index] = "0"
    return message

def get_dominant_color(frame, square_center, square_size):
    """
    Gets the dominant color within a square region of the frame.

    Args:
        frame: The image frame captured from the webcam.
        square_center: A tuple (x, y) representing the center of the square.
        square_size: The size (width and height) of the square.

    Returns:
        A tuple (B, G, R) representing the dominant color.
    """
    half_size = square_size // 2
    top_left = (square_center[0] - half_size, square_center[1] - half_size)
    bottom_right = (square_center[0] + half_size, square_center[1] + half_size)

    square_region = frame[top_left[1]:bottom_right[1], top_left[0]:bottom_right[0]]
    hsv_image = cv2.cvtColor(square_region, cv2.COLOR_BGR2HSV)
    hsv_color = get_color(hsv_image)
    bgr_color = get_color(square_region)
    return bgr_color, hsv_color

def get_color(frame):
    b = frame[:, :, :1]
    g = frame[:, :, 1:2]
    r = frame[:, :, 2:]

    b_mean = np.mean(b)
    g_mean = np.mean(g)
    r_mean = np.mean(r)
    avrg_color = [int(b_mean), int(g_mean), int(r_mean)]

    return avrg_color

def getItemNumber(item, dominant_color):
    #print(f"{dominant_color} - {item}")
    for item_id in range(len(item)):
        #print(f"{abs(item[item_id][0] - dominant_color[0])} - {abs(item[item_id][1] - dominant_color[1])} - {abs(item[item_id][2] - dominant_color[2])}")
        if (abs(item[item_id][0] - dominant_color[0]) < tolerance and
            abs(item[item_id][1] - dominant_color[1]) < tolerance and
            abs(item[item_id][2] - dominant_color[2]) < tolerance):
            return str(item_id+1)

# Get the current working
# directory (CWD)
try:
    this_file = __file__
except NameError:
    this_file = sys.argv[0]
this_file = os.path.abspath(this_file)
if getattr(sys, 'frozen', False):
    cwd = os.path.dirname(sys.executable)
else:
    cwd = os.path.dirname(this_file)

print("Current working directory:", cwd)

# Read Config File
settingsFile = os.path.join(cwd, "config.json")
config = readConfig(settingsFile)
debug = config["debug"]
baudrate = config["baudrate"]
uart = config["uart"]
usbName = config["usbName"]
serialOn = config["serialOn"]
numComs = config["numComs"]
tcpServerIP = config["tcpServerIP"]
tcpPort = config["tcpPort"]
useTcp = config["useTcp"]
frutas = config["frutas"]
sendMsg = config["sendMsg"]
square_center = config["square_center"]
square_size = config["square_size"]
objects = config["objects"]
tolerance = config["tolerance"]
showCamera = config["showCamera"]

# setup Seiral
serials = []
if serialOn:
    if uart == "auto":
         ports = list(serial.tools.list_ports.comports())
         if debug:
            print(f"No Ports = {len(ports)}")
         for p in ports:
               if "USB" in p.description:
                 uart = p.device
                 serials.append(serial.Serial(
                         # Serial Port to read the data from
                         port = uart,
                         #Rate at which the information is shared to the communication channel
                           baudrate = baudrate,
                         # Number of serial commands to accept before timing out
                         timeout=0.01))
         if debug:
            print(f"{serials}")

message = list("000000000000")
lastMessage = "000000000000"
msgPosition = "123456789ABC"

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
width = 1280
height = 720
saturation = 255
cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
cap.set(cv2.CAP_PROP_SATURATION, saturation)
"""
# Define square properties (adjust center and size as needed)
square_center = [(940, 600), (920, 410), (910, 250), (890, 100),
                 (580, 590), (590, 400), (600, 230), (610, 90),
                 (220, 580), (260, 390), (290, 220), (320, 70)]
square_size = [40, 20, 20, 20, 40, 20, 20, 20, 50, 20, 20, 20]

# Define objects with their colors (BGR format) and corresponding identifiers
objects = {
    1: (48, 79, 33),   # Melancia
    2: (7, 36, 133),   # Morango(7, 36, 133)
    3: (3, 107, 170),    # Melao (67, 239, 88)
}
tolerance = 32
showCamera = False

HOST = '0.0.0.0'
PORT = 24242
"""
last_msg = None

while useTcp:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind((tcpServerIP, tcpPort))
            s.listen()
            print("TCP Server Ready")
            conn, addr = s.accept()
            with conn:
                print('Connected by', addr)
                serverReady = True
                while serverReady:
                    message = main()
                    ret, frame = cap.read()
                    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
                    for i in range(len(square_center)):
                        if message[i] == "0":
                            dominant_color, dom_hsv_color = get_dominant_color(frame.copy(), square_center[i], square_size[i])
                            if debug:
                                print(f"{dom_hsv_color} - {dominant_color}")

                            square_top = (square_center[i][0] - square_size[i] // 2, square_center[i][1] - square_size[i] // 2)
                            square_bottom = (square_center[i][0] + square_size[i] // 2, square_center[i][1] + square_size[i] // 2)
                            cv2.rectangle(frame, square_top, square_bottom, (0, 255, 0), 2)
                            cv2.rectangle(frame, (square_top[0] + 5, square_top[1] + 5), (square_bottom[0] - 5, square_bottom[1] - 5), dominant_color, 5)
                            numItem = getItemNumber(objects[i], dominant_color)
                            if numItem != None:
                                message[i] = numItem
                            
                    if debug:
                        print("--------------------")
                        time.sleep(1)
                    else:
                        print(message)

                    # Send only if the message has changed
                    newMessage = "".join(message)
                    if newMessage != last_msg:
                        conn.sendall((bytes(newMessage, "utf-8")))
                        last_msg = newMessage

                    if showCamera:
                        cv2.imshow('Dominant Color in Square', frame)

                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
    except Exception as e:
        print(e)
        s.close()
        print("Server Closed")
        serverReady = False
        print("Restarting TCP Server in 2 seconds")
        time.sleep(2)

while not useTcp:
    ret, frame = cap.read()
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    msg = ""
    for i in range(len(square_center)):
    #for i in range(4):
        dominant_color, dom_hsv_color = get_dominant_color(frame.copy(), square_center[i], square_size[i])
        if debug:
            print(f"{dom_hsv_color} - {dominant_color}")
            pass
        square_top = (square_center[i][0] - square_size[i] // 2, square_center[i][1] - square_size[i] // 2)
        square_bottom = (square_center[i][0] + square_size[i] // 2, square_center[i][1] + square_size[i] // 2)
        cv2.rectangle(frame, square_top, square_bottom, (0, 255, 0), 2)
        cv2.rectangle(frame, (square_top[0] + 5, square_top[1] + 5), (square_bottom[0] - 5, square_bottom[1] - 5), dominant_color, 5)
        numItem = getItemNumber(objects[i], dominant_color)
        if numItem == None:
            msg += 'N'
        else:
            msg += numItem
    if debug:
        print(msg)
        print("--------------------")
        time.sleep(1)
    else:
        print(msg)

    if showCamera:
        cv2.imshow('Dominant Color in Square', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
