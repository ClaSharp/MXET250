
from threading import Thread
import time

class PID_Controller():
    def __init__(self, Ts, kp, ki, kd, umax, umin):
        """
            Discrete Signal PID Method:
                Continous: u[s] = Kp + Ki/s + Kd*s
                Discrete:  u[z] = Kp*e + Ki*[ 1/(1-z^-1)] + Kd*[1 - z^-1], where e is Error from Setpoint e = y_sp - y_output

         """
        #Initialization Parameters for Simple Discrete PID Controller
        # PID K Constants
        self.kp = kp  # Proportional gain
        self.ki = ki  # Integral gain
        self.kd = kd  # Derivative gain
        #Estimated Loop Sample Period
        self.Ts = Ts  # Sampling period (s)
        #Upper/Lower Control Output Bounds
        self.umax = umax  # Upper output saturation limit
        self.umin = umin  # Lower output saturation limit

        #Save/Update Previous and Current Error Values for each Loop iteration
        self.e_previous = [0, 0]    # [0,0] at Startup e[n-1], e[n-2] (i.e. No Errors at Startup for n-1, n-2)
        self.u_previous = 0         # Previous controller output u[n-1]
        self.u_dfiltprev = 0        # Previous derivative term filtered value

        #********  Create Internal Control value (updated on each thread loop)  **********
        self.u_out = 0               #Initial Contorl Value 0
        self.setpoint = None         #Update Setpoint as Desired
        self.measured_val = None     #Update Measured Val as Desired

    def create_PID_thread(self):
        self.thread = Thread(target = self._calc_u)
        self.start_PID_thread()
    def start_PID_thread(self):
        self.thread.start()
    def kill_PID_thread(self):
        self.thread.join()
    def _calc_u(self):
        """
            setpoint = Control Output to Meet
            measurted_val = Measured Output (used to determine control input)
        """
        while True:
            loop_start = time.time()
            ysp = self.setpoint
            y = self.measured_val
            uff = 0
            # Calculate Current Error e[n]
            e = ysp - y
            # Calculating Proportional Gain Control Input
            up = self.kp * (e - self.e_previous[0])
            # Calculating Integral Gain Control Input: Forward Euler Method
            ui = self.ki*self.Ts * e
            #Check if Integral Gain Control Surpass Control Bounds
            if (self.u_previous+uff >= self.umax) or (self.u_previous+uff <= self.umin):
                ui = 0
            # Calculating Derivativ Gain Control Input: Backward Euler Method
            ud = self.kd/self.Ts * (e - 2*self.e_previous[0] + self.e_previous[1])
            # Calculating PID controller output u[n] by Summing P + I + D inputs U
            u = self.u_previous + up + ui + ud + uff
            # Update previous time step errors e[n-1], e[n-2]
            self.e_previous[1] = self.e_previous[0]
            self.e_previous[0] = e
            # Updating previous time step control value u[n-1]
            self.u_previous = u - uff
            # Updating previous time step derivative term filtered value
            self.u_dfiltprev = ud
            # Limiting  to MAX or MIN Controls
            if u < self.umin:
                u = self.umin
            elif u > self.umax:
                u = self.umax
            self.u_out = u
            end_loop = time.time()
            time_dur = loop_start - end_loop
            time.sleep(self.Ts - time_dur)
            