import rclpy
import math
from geometry_msgs.msg import Twist
from mars_msgs.msg import RoverOdometry
from rclpy.node import Node

class OdomNode(Node):
    def __init__(self):
        super().__init__('odom_node')
        self.declare_parameter('speed_limit', 2.0)
        self.declare_parameter('rover_id', 940)
        self.declare_parameter('odom_hz', 1.0)
        self.rover_id = self.get_parameter('rover_id').get_parameter_value().integer_value
        self.odom_hz = self.get_parameter('odom_hz').get_parameter_value().double_value
        self.dt = 0.05
        self.x = 0.0
        self.y = 0.0
        self.vel = 0.0
        self.angle = 0.0
        self.heading = 0.0
        self.odom_sub = self.create_subscription(Twist, 'cmd_vel', self.assign, 10)
        self.odom_pub = self.create_publisher(RoverOdometry, 'rover/odom', 10)
        self.timer_calc = self.create_timer(self.dt, self.tick)
        self.timer_pub = self.create_timer(1.0/self.odom_hz, self.publish_odom)

    def assign(self, msg):
        self.vel = msg.linear.x
        self.angle = msg.angular.z

    def tick(self):
        if self.angle == 0:
            self.x += self.vel * math.cos(self.heading) * self.dt
            self.y += self.vel * math.sin(self.heading) * self.dt
            return

        self.x+= self.vel*(math.sin(self.heading + self.angle*self.dt) - math.sin(self.heading))/self.angle
        self.y-= self.vel*(math.cos(self.heading + self.angle*self.dt) - math.cos(self.heading))/self.angle
        self.heading+= self.angle*self.dt
        if self.heading > math.pi:
            self.heading -= 2 * math.pi
        elif self.heading < -math.pi:
            self.heading += 2 * math.pi

    def publish_odom(self):
        self.speed_limit = self.get_parameter('speed_limit').get_parameter_value().double_value
        if self.vel > self.speed_limit:
            self.get_logger().warn(f"Velocity is above {self.speed_limit} m/s!")
        msg = RoverOdometry()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = "odom"
        msg.rover_id = self.rover_id
        msg.x = self.x
        msg.y = self.y
        msg.heading = self.heading
        msg.velocity.linear.x = self.vel
        msg.velocity.angular.z = self.angle
        self.odom_pub.publish(msg)
    
def main():
    rclpy.init()
    node = OdomNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()

if __name__ == '__main__':
    main()