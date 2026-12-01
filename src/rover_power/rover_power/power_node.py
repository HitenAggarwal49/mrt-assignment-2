import random
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import Float32MultiArray


class PowerNode(Node):
    def __init__(self):
        super().__init__('power_node')
        self.drain_rate = 0.05
        self.vel = 0
        self.prev_time = self.get_clock().now()
        self.declare_parameter('publish_hz', 2.0)
        self.declare_parameter('drain_coeff', 0.7)
        self.drain_coeff = self.get_parameter('drain_coeff').get_parameter_value().double_value
        self.publish_hz = self.get_parameter('publish_hz').get_parameter_value().double_value
        self.power_pub = self.create_publisher(Float32MultiArray, 'rover/power', 10)
        self.vel_sub = self.create_subscription(Twist, 'cmd_vel', self.assign, 10)
        self.timer_power = self.create_timer(1/self.publish_hz, self.tick)
        self.timer_drain = self.create_timer(1, self.drain_calc)
        self.battery = 100.0
        self.temperature = 20.0

    def tick(self):
        now = self.get_clock().now()
        self.battery = max(0.0, self.battery - self.drain_rate*((now-self.prev_time).nanoseconds/1e9))
        self.temperature += random.uniform(-0.5, 0.5)
        self.temperature = max(-20.0, min(80.0, self.temperature))
        msg = Float32MultiArray()
        msg.data = [self.battery, self.temperature, self.drain_rate]
        self.power_pub.publish(msg)
        self.get_logger().info(f'battery={self.battery:.1f}% temp={self.temperature:.1f}C drain_rate={self.drain_rate:.1f}%/s')
        self.prev_time = now

    def assign(self, msg):
        self.vel = msg.linear.x

    def drain_calc(self):
        self.drain_rate = 0.05 + self.drain_coeff*abs(self.vel)
        if not(0<=self.temperature<=60):
            self.drain_rate = 1.5*self.drain_rate
    

def main():
    rclpy.init()
    node = PowerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
