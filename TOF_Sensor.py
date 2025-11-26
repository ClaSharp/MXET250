
import board 
import adafruit_vl53l4cd
from threading import Thread

class TOF_Sensor():
    def __init__(self, refresh_rate = 50):
        #Init VL5314CD Adafruit TOF Sensor to I2C Bus
        i2c = board.I2C()  # uses board.SCL and board.SDA
        self.vl53 = adafruit_vl53l4cd.VL53L4CD(i2c)  #Activated Circuit Python Lib

        #Init VL5313CD Control Parameters
        self.vl53.inter_measurement = 0 # 0 by Default
        self.vl53.timing_budget = refresh_rate # ms Sensor Refresh Rate

        #Create Internal Class Variables
        self.dist_reading = None #Distance Reading [cm]
    def create_sensor_thread(self):
        self.vl53.start_ranging() #Activate Sensor to Start Returning Data
        self.thread = Thread(target = self._read_data)
        self.start_sensor_thread()
    def start_sensor_thread(self):
        self.thread.start()
    def kill_sensor_thread(self):
        self.thread.join()
    def _read_data(self):
        while True:
            while not self.vl53.data_ready:
                pass
            self.vl53.clear_interrupt()
            self.dist_reading = self.vl53.distance

if __name__ == "__main__":
    import time
    TOF = TOF_Sensor(200)  #Init with 200ms Delay
    TOF.create_sensor_thread()
    time.sleep(1)
    try:
        while 1:
            print("Distance (cm):", TOF.dist_reading) #External Loop
            time.sleep(0.01)
    except KeyboardInterrupt:
        print("Done")
    finally:
        print("END")
