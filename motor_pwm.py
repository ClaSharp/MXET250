
from board import SCL, SDA
import busio 
from adafruit_pca9685 import PCA9685

class PWM_Motor():
    def __init__(self, motor_channel_FWD, motor_channel_RV):
        """
            Inputs: Input Motor FWD Pin on PCA9685 (int)
                  Input Motor RV Pin on PCA9685 (int)
        """
        i2c_bus = busio.I2C(SCL, SDA)               #Interface with I2C Bus (SCL, SDA)
        self.pca = PCA9685(i2c_bus, address= 0x40)  #Interface with Adafruit 16 Channel PWM Hat (Chip is Called PCA9685)

        self.pca.frequency = 500                    #(Hz) Reference Pulse Frequency
        self.motor_channel_FWD = motor_channel_FWD  #Motor Channel FWD
        self.motor_channel_RV = motor_channel_RV    #Motor Channel RV

    def converttoHex(self, duty_cycle):
        decimal = duty_cycle/100                  #Convert Duty (0 to 100) to decimal
        maxDuty = int(0xFFFF)                     #Convert HEX to Int
        conversionInt = round(decimal * maxDuty)  #HEX Values must be Integers
        conversionHex = int(hex(conversionInt),16)
        return conversionHex
    
    def set_motor_duty(self,duty):
        """
            Sets Respective Pins to Duty Cycle Value

            Input: Motor PWM Value from -100 to 100
            
        """
        if duty >= 0 and duty <=100:
            #FWD and RV cannot Be activated at Same Time (I.e. Atleast on must be 0)
            self.pca.channels[self.motor_channel_RV].duty_cycle = self.converttoHex(0) #Set Reverse to 0
            self.pca.channels[self.motor_channel_FWD].duty_cycle = self.converttoHex(duty)
        elif duty < 0 and duty >=-100:
            #FWD and RV cannot Be activated at Same Time (I.e. Atleast on must be 0)
            self.pca.channels[self.motor_channel_FWD].duty_cycle = self.converttoHex(0) #Set Forward to 0 
            #PCA9685 Cannot Interpret Negative Values.
            self.pca.channels[self.motor_channel_RV].duty_cycle = self.converttoHex(-1*duty)
        else:
            print("***ERROR***:")
            print("*Out of Range Value*")

    def stop_motor(self):
        """
            Stops Motors within instance of PWM_Motor() Class
        """
        self.pca.channels[self.motor_channel_FWD].duty_cycle = self.converttoHex(0)
        self.pca.channels[self.motor_channel_RV].duty_cycle = self.converttoHex(0)

if __name__ == "__main__":

    #Set Motor FWD and RV to PWM Hat Pins 0 and 1 Respectively
    motor = PWM_Motor(0, 1)  
    motor2 = PWM_Motor(2, 3)
    try:
        #Loop Continously
        while True:
            #Set to 10% (FWD) Duty Cycle
            motor.set_motor_duty(10)
            motor2.set_motor_duty(10)
            #Try w/ -10% (RV)
            #motor.set_motor_duty(-25)
            #motor2.set_motor_duty(-25)

    #Kill Motor When (CTRL+C) Pressed (aka KeyboardInterrupt)
    except KeyboardInterrupt:
        motor.stop_motor()
        motor2.stop_motor()
    finally:
        motor.stop_motor()
        motor2.stop_motor()