import board 
import adafruit_vl53l4cd
from threading import Thread
from mux import TCA9548A
from color import APDS9960

class _mux():
    """
        -Base Class for I2C Based ADPS9960
        -TCA9548A Object can be shared w/ multiple I2C Sensors. 
        -The TCA9548A Object Emulates an board.I2C() [commonly used in most python libraries]
         This object however its unique to the specific MUX Address, thus allowing for I2C devices of same address to be controlled.   
    """
    def __init__(self):
        #Initilize I2C Bus 
        i2c = board.I2C()
        #Create TCA9548A Object. Default Address is 0x70 but can be changed.
        self.tca = TCA9548A(i2c)

class MULTI_TOF_Sensor(_mux):
    """
        -Class Inherits TCA9548A Object (_mux) to Create I2C Object for Each MUX Channel
        -Params:
            - channel_num: list of MUX Channel Numbers {Example [0, 3, 8]} 
            - refresh_rate: sensor reshresh rate. Default 50 but limited to 200ms
    """
    def __init__(self, channel_num, refresh_rate = 50):
        #Inherit MUX base Class 
        super(MULTI_TOF_Sensor, self).__init__()
        self.vl53= []
        #Init Parameters for Each VL52L4CD Sensor on Specified MUX Channel
        for i in range(len(channel_num)):
            #Create MUX and TOF Sensor Object. Use TCA9548A[channel] for Each Specific MUX Channel
            self.vl53.append(adafruit_vl53l4cd.VL53L4CD(self.tca[channel_num[i]]))  
            #Init VL5313CD Control Parameters
            self.vl53[i].inter_measurement = 0         # 0 by Default
            self.vl53[i].timing_budget = refresh_rate  # ms Sensor Refresh Rate
            self.vl53[i].start_ranging()               # Begin Sensor Ranging

class Color_Sensor(_mux):
    """
        -Class Inherits TCA9548A Object (_mux) to Create I2C Object for Each MUX Channel
        -Params:
            - channel_num: list of MUX Channel Numbers {Example: 2} 
    """
    def __init__(self, channel_num):
        #Inherit MUX Base Class 
        super(Color_Sensor, self).__init__()
        #Create APDS9960 Color Sensor Object Desired MUX Channel
        self.apds = APDS9960(self.tca[channel_num])
        self.apds.enable_color = True

class Sensor_Thread():
    """
        - Its Desirable to Collect All the Sensor Data in an Independent Thread. However, 
          individual threads limited because of non-synchronized clocks between sensors.
        - Params: 
            - TOF_Sensor_Obj: Object Created for All TOF Sensors Connected to the MUX
            - Color_Sensor_Obj: Object Creatd for All Color Sensors Connected to the MUX  
    """
    def __init__(self, TOF_Sensor_Obj, Color_Sensor_Obj):
        #Inherit TOF and Color Sensor Object 
        self.TOF_Sensor = TOF_Sensor_Obj
        self.Color_Sensor = Color_Sensor_Obj

        #Create Logging Data Variables for Distance Data
        self.TOF_dist_readings = [0 for i in range(len(self.TOF_Sensor.vl53))] # [TOF1, TOF2, ..., TOFn],  Distance Reading in [cm]
        self.Color_data = [None, None, None, None]                             # [r, g, b, c]
    def create_sensor_thread(self):
        #Create Thread to Collect All Sensor Readings Independent from Other Processes
        #Executing _read_data() function as thread to parse and log data
        self.thread = Thread(target = self._read_data)
        self.start_sensor_thread()
    def start_sensor_thread(self):
        self.thread.start() #Start Threaded Object
    def kill_sensor_thread(self):
        self.thread.join()  #OPTIONAL: Use If Threaded Process Must be Killed or Restarted
    def _read_data(self):
        #While Loop to Collect All Sensor Data. This will Run as a Thread
        while True:
            #Only Need to Wait for One Data Register to Pass Data 
            #For Simplicity Assume all sensors synchronized if set to same delay.
            while not self.TOF_Sensor.vl53[0].data_ready: #Delay is Specific to Delay Set by Refresh Rate
                pass
            #Read Data for Each Sensor on Mux with Specified Channel
            for x in range(len(self.TOF_Sensor.vl53)):
                self.TOF_Sensor.vl53[x].clear_interrupt()
                self.TOF_dist_readings[x] = self.TOF_Sensor.vl53[x].distance #Update and Log Data Parameter to Global List
            #Log Color Sensor Data
            self.Color_data = self.Color_Sensor.apds.color_data

# ---------------------------------------------------------------------------------------------------------------------------
# All Code Below 'if __name__== "__main__" will NOT execute when the classes above are imported to another file (ex: from xxxx import xxxxx). 
# The code below will thereby only run when the file is run directly (ex: python3 xxxxx.py)
# The code below is used to individually test the color and TOF sensors.
# ---------------------------------------------------------------------------------------------------------------------------
if __name__ == "__main__":

    import time
    #Create TOF Sensor Object
    TOF = MULTI_TOF_Sensor([1, 2, 3], 200)  #Use Channels [xx,yy,zz] on MUX w/ 200ms Delay
    #Create Color Sensor Object
    COL = Color_Sensor(0)                 #Use Channels [WW] on MUX
    #Create Sensor Thread
    sense = Sensor_Thread(TOF, COL)
    #Startup Thread
    sense.create_sensor_thread()
    try:
        while 1:
            print("TOF:", sense.TOF_dist_readings, "COLOR:", sense.Color_data)
            time.sleep(0.01)
    except KeyboardInterrupt:
        print("Done")
