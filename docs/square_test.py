import math

def main():
    frequency = 1
    side = 2
    speed = 0.5
    corner_speed = 0.0
    dt = 1/frequency
    simple_x = 0.0
    simple_y = 0.0
    arc_x = 0.0
    arc_y = 0.0
    simple_theta = 0.0
    arc_theta = 0.0
    t = 0.0
    turn_rate = 0.5
    side_time = side/speed
    corner_time = (math.pi/2)/turn_rate
    cycle = side_time + corner_time
    while (t < 4*cycle):
        if (t + 1e-9) % cycle >= side_time: #This just means it's time to turn
            v, w = corner_speed, turn_rate
        else:
            v, w = speed, 0.0

        if w == 0:
            arc_x += v*math.cos(arc_theta)*dt
            arc_y += v*math.sin(arc_theta)*dt
        else:
            arc_x += (v/w)*(math.sin(arc_theta + w*dt) - math.sin(arc_theta))
            arc_y -= (v/w)*(math.cos(arc_theta + w*dt) - math.cos(arc_theta))
        arc_theta += w*dt

        simple_x += v*math.cos(simple_theta)*dt
        simple_y += v*math.sin(simple_theta)*dt
        simple_theta += w*dt

        t += dt

    simple_error = math.sqrt(simple_x*simple_x + simple_y*simple_y)
    arc_error = math.sqrt(arc_x*arc_x + arc_y*arc_y)

    print(simple_x, simple_y, f"Simple Error:- {simple_error}")
    print(arc_x, arc_y, f"Arc Error:- {arc_error}")

if __name__ == '__main__':
    main()