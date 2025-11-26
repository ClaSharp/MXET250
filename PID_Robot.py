from motor_pwm import PWM_Motor 
from PID_Control import PID_Controller
from TOF_Sensor import TOF_Sensor
import time
import csv

class PID_Robot():
    def __init__(self, pid_params, setpoint ):
        self.csvfile = "data.csv"
        self.timeInit = time.time()
        #Inherit TOF Sensor, PWM Control, and PID Classes
        self.tof_sensor = TOF_Sensor(50)  #Delay 50mS
        self.pwm_mot_1 = PWM_Motor(3,2)  #RIGHT WHEEL Set motor_1 pins
        self.pwm_mot_2 = PWM_Motor(1,0)  #LEFT WHEEL Set motor_2 pins
        self.pid_control = PID_Controller(0.050, pid_params[0], pid_params[1],pid_params[2], pid_params[3], pid_params[4])
        self.pid_control.setpoint = setpoint
        
    def start_process(self):
        #Start TOF Sensor Thread
        self.tof_sensor.create_sensor_thread()
        #Wait for TOF Sensor to Return non-None variable for distance reading
        while self.tof_sensor.dist_reading == None: pass
        print("TOF Sensor Data Stream Captured")
        self.pid_control.measured_val = self.tof_sensor.dist_reading
        self.pid_control.create_PID_thread()
    def update_readings(self):
        self.pid_control.measured_val = self.tof_sensor.dist_reading
    def command_actuators(self):
        self.pwm_mot_1.set_motor_duty((self.pid_control.u_out))
        self.pwm_mot_2.set_motor_duty((self.pid_control.u_out))

    def stop_actuators(self):
        self.pwm_mot_1.stop_motor()
        self.pwm_mot_2.stop_motor()

    def writeToCSV(self, dist, timeDist, pwmInput):
        with open(self.csvfile, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile, delimiter=',', quotechar='|', quoting=csv.QUOTE_MINIMAL)
            writer.writerow(timeDist)
            writer.writerow(dist)
            writer.writerow(pwmInput)
        
           
if __name__ == "__main__":
    #time.sleep(5)
    import time
    i = 0
    timeDist = []
    distance = []
    pwmInput = []
    #Define PID Control Gains and Parameters
    kp = 6     #Proportional Gain
    ki = 0.001   #Integral Gain
    kd = 0.00005   #Derivative Gain
    upper = 50 #Upper Control Input Rails: Max duty cycle
    lower = -50 #Lower Control Input Rails: Min duty cycle
    
    #tuple([Time step, KP, Ki, Kd, Upper Limit, Lower Limit)
    PID_params = tuple([ kp, ki, kd, upper, lower])
    
    #Create Robot PID Control Class                   
    setpoint = 20#[cm]    Min distance to change behavior
    robot_control = PID_Robot(PID_params, setpoint)

    #Start PID Control Process
    robot_control.start_process()

    #Start PID Contorl Loop to Proceed to Distance Target
    try:
        while True:

            #Update PID Control Loop w/ Latest Distance Reading
            robot_control.update_readings()    
            #Activate Actuators with Latest Control Input
            robot_control.command_actuators()
            print("TOF Readings:", robot_control.tof_sensor.dist_reading, "Control Input", robot_control.pid_control.u_out) 
            distance.append(robot_control.tof_sensor.dist_reading)
            timeDist.append(i)
            pwmInput.append(robot_control.pid_control.u_out)
            #print(distance)
            #print(timeDist)
            time.sleep(0.025)
            i += 1

    #Kill Process Ctrl+C
    except KeyboardInterrupt:
        #Stop All Actuators
        robot_control.stop_actuators()

    robot_control.writeToCSV(distance, timeDist, pwmInput)
