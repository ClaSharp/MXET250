from motor_servo_pwm import Servo, PWM_Motor
from TOF_and_Color_Sensor import Color_Sensor, MULTI_TOF_Sensor, Sensor_Thread

import time
"""
    Use Program to Test Motor Test Stand:
        Program Can Control 6 Motors, Multiple TOF Sensors, and 1 Color Sensor
    **NOTE**: Turing ALL 6 Motors On at Once at greater than 10% will cause a DC power line trip 
"""

#Init All motor and servo objects according to PCA9865 PIN #
motor1 = PWM_Motor(1, 0)
motor2 = PWM_Motor(3, 2)  
motor3 = PWM_Motor(5, 4)#wrist
motor4 = PWM_Motor(13, 12)  
#motor5 = PWM_Motor(11, 10)
#motor6 = PWM_Motor(15, 14)  
servo1 = Servo(6) 
servo2 = Servo(7) 
servo3 = Servo(8) 
servo4 = Servo(9) 
servo5 = Servo(10)

#Init TOF Sensor and Threads
#Create TOF Sensor Object
TOF = MULTI_TOF_Sensor([1, 2, 3], 200)  #Use Channels [xx,yy,zz] on MUX w/ 200ms Delay
#Create Color Sensor Object
COL = Color_Sensor(0)                 #Use Channels [WW] on MUX
#Create Sensor Thread
sense = Sensor_Thread(TOF, COL)
#Startup Thread
sense.create_sensor_thread()
time.sleep(0.5)
#Returns int(R, G, B, light intensity)
# Try Exception used to Operate the Motors Continously. Exception is keyboard interrupt (Ctrl+C) which will force motors to shutdown
try: 
    while True:
        #Set Motor to Desired Duty Cycle
        motor1.set_motor_duty(5)
        motor2.set_motor_duty(5)
        motor3.set_motor_duty(5)
        motor4.set_motor_duty(5)
        #motor5.set_motor_duty(5)
        #motor6.set_motor_duty(5)
        #Set Servo to Desired Angle
        servo1.angle = 100
        servo2.angle = 100
        servo3.angle = 100
        servo4.angle = 100
        servo5.angle = 100
        #Wait for 2 Seconds
        time.sleep(2)
        #Collect Sensor Readings and Print to Terminal
        print("TOF:", sense.TOF_dist_readings, "COLOR:", sense.Color_data) #Data Is Collected and Updated In Independent Loop
        
        #Set Motor to Desired Duty Cycle
        motor1.set_motor_duty(-5)
        motor2.set_motor_duty(-5)
        motor3.set_motor_duty(-5)
        motor4.set_motor_duty(-5)
        #motor5.set_motor_duty(-5)
        #motor6.set_motor_duty(-5)
        #Set Servo to Desired Angle
        servo1.angle = 0
        servo2.angle = 0
        servo3.angle = 0
        servo4.angle = 0
        servo5.angle = 0
        #Wait for 2 Seconds
        time.sleep(2)
        #Collect Sensor Readings and Print to Terminal
        print("TOF:", sense.TOF_dist_readings, "COLOR:", sense.Color_data) #Data Is Collected and Updated In Independent Loop
        #COLOR: [RED,GREEN,BLUE,LIGHT]
#Exception Handle when Ctrl+C Pressed
except KeyboardInterrupt:
    #Stop All Motors
    motor1.stop_motor()
    motor2.stop_motor()
    motor3.stop_motor()
    motor4.stop_motor()
    #motor5.stop_motor()
    #motor6.stop_motor()
