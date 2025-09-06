import serial
import time

devices = ["/dev/ttyUSB0", "/dev/ttyUSB1"]

for device in devices:
	try:
		ser = serial.Serial(device, 115200, timeout=1.0)
		time.sleep(1.5)
		ser.reset_input_buffer()
		break
	except:
		print(f"{device} not connected")

	print(f"Serial {device} OK")

def GET():
	try:
		if ser.in_waiting > 0:
			line = ser.readline().decode('utf-8')
			print(f"received: '{line}'")
			return(line)
	except Exception as e:
		return(f"An error occured: {e}")

def POST(message):
	try:
		print(f"Sending: '{message}'")
		ser.write(message.encode('utf-8'))
	except Exception as e:
		return(f"An error occured: {e}")