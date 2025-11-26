from motor_servo_pwm import Servo, PWM_Motor
from TOF_and_Color_Sensor import Color_Sensor, MULTI_TOF_Sensor, Sensor_Thread
#import mux
import time

def colorEval():
    red=sense.Color_data[0]
    blue=sense.Color_data[1]
    green=sense.Color_data[2]
    light=sense.Color_data[3]
    #improve color detect
    
    if (red<col_sens and red>green and red>blue):#if R>B and R>G, red detected
        color=1
    elif (blue<col_sens and blue>green and blue>red):#if B>R and B>G, blue detected
        color=2
    else: #wall color detected
        color=0
    return color

def wall_distEval():
    front=sense.TOF_dist_readings[2]
    left=sense.TOF_dist_readings[1]
    right=sense.TOF_dist_readings[0]
    color=0 
    mem = 0
    motor1.set_motor_duty(20)
    motor2.set_motor_duty(-20)
    #wall color:(1065-1100,815-850,735-700,2300-2420) or [35,-,-]
    if(front < mindist):#obstacle detected
        colorEval()
        if (color==0):  #color=0, no color detected, obstacle is a wall, determine direction to turn
            if (left < right): #adjust direction to the right
                #print("right turn")
                motor1.set_motor_duty(20)
                motor2.set_motor_duty(7)
                time.sleep(3)
            elif(right < left): #adjust direction to the left
                #print("left turn")
                motor1.set_motor_duty(-7)
                motor2.set_motor_duty(-20)
                time.sleep(3)
        else: #for color blocks and storage
            motor1.set_motor_duty(0)
            motor2.set_motor_duty(0)
            if (block ==False):# if no block in hand, pickup block
                mem = color #remember color of block
                color=0 #reset read color
                while True:
                    motor1.set_motor_duty(0)
                    motor2.set_motor_duty(0)
                    #open hand
                    time.sleep(2) #Wait for 1 Second
                    #close hand
                    #motor3.set_motor_duty(10)
                    motor3.set_motor_duty(20)#pickup
                    time.sleep(2) #Wait for 1 Second
                    motor3.set_motor_duty(10)#raise arm
                    time.sleep(1) #Wait for 1 Second
                    motor3.set_motor_duty(0)
                    block = True
                    return False
            else: #if block is in hand, store block
                if(mem==2):
                    #action for blue store
                    pass
                else:
                    #action for red store
                    pass
    else:   #nothing detected. continue forward
        if (left < center): #adjust direction to the right
            #print("center from left")
            motor1.set_motor_duty(10)
            motor2.set_motor_duty(0)
            #time.sleep(2)
        elif(right < center):#adjust direction to the left
            #print("center from right")
            motor1.set_motor_duty(0)
            motor2.set_motor_duty(-10)

def killSwitch():   #Exception Handle when Ctrl+C Pressed
    #Stop All Motors
    motor1.stop_motor()
    motor2.stop_motor()
    motor3.stop_motor()
    motor4.stop_motor()
    
if __name__== "__main__":
    #Init TOF Sensor and Threads
    TOF = MULTI_TOF_Sensor([1, 2, 3], 200)  #Create TOF Sensor Object, Use Channels [xx,yy,zz] on MUX w/ 200ms Delay
    #Front:0, right 1, left: 2
    COL = Color_Sensor(0) #Create Color Sensor Object, Use Channels [WW] on MUX
    color = 0
    col_sens = 1200 #sensitivity to confidently determine color
    center= 20 #center dist from wall
    mindist=35 #min distance until obstacle detected
    sense = Sensor_Thread(TOF, COL)#Create Sensor Thread
    sense.create_sensor_thread()#Startup Thread
    time.sleep(0.5)
    
    #Init All motor and servo objects according to PCA9865 PIN # !!!!!!!!!
    motor1 = PWM_Motor(1, 0) #Left wheel
    motor2 = PWM_Motor(3, 2) #Right wheel
    motor3 = PWM_Motor(5, 4) #Elbow
    motor4 = PWM_Motor(7, 6) #Wrist
    
    servo1 = Servo(6) #Finger 1
    servo2 = Servo(7) #Finger 2
    servo3 = Servo(8) #Finger 3
    servo4 = Servo(9) #Finger 4
    servo5 = Servo(10) #Finger 5
    
    time.sleep(1) #Wait for 2 Seconds
    #TEST PURPOSES: Collect Sensor Readings and Print to Terminal
    #print("TOF:", sense.TOF_dist_readings, "COLOR:", sense.Color_data, "Color detected:", colorEval()) #Data Is Collected and Updated In Independent Loop
    try:
        while True:
            wall_distEval()
            
            print("TOF:", sense.TOF_dist_readings, "COLOR:", sense.Color_data, "Color detected:", colorEval()) #Data Is Collected and Updated In Independent Loop
    except KeyboardInterrupt:
        killSwitch()