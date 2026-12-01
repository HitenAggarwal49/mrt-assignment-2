import random
import rclpy
from geometry_msgs.msg import Twist
from std_msgs.msg import String
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy
from mars_msgs.srv import SetMode

latched_qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE, durability=DurabilityPolicy.TRANSIENT_LOCAL)

class DriveNode(Node):
    def __init__(self):
        super().__init__('drive_node')
        self.mult = 1.0
        self.mode = "AUTO"
        self.linear_x = 0.0
        self.angular_z = 0.0
        self.declare_parameter('max_speed', 3.0)
        self.max_speed = self.get_parameter('max_speed').get_parameter_value().double_value
        self.calc()
        self.srv = self.create_service(SetMode, 'rover/set_mode', self.decide)
        self.pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.pub_mode = self.create_publisher(String, 'rover/mode', latched_qos)
        self.health_sub = self.create_subscription(String, 'rover/health', self.hp, latched_qos)
        self.timer_calc = self.create_timer(3, self.calc)
        self.timer_pub = self.create_timer(0.1, self.tick)

    def decide(self, request, response):
        mode = request.mode
        publish_string = String()
        publish_string.data = mode
        if mode == "AUTO":
            response.accepted = True
            response.reason = ""
            self.pub_mode.publish(publish_string)
            self.mode = "AUTO"
            self.calc()
        elif mode == "HOLD":
            response.accepted = True
            response.reason = ""
            self.pub_mode.publish(publish_string)
            self.mode = "HOLD"
            self.calc()
        elif mode == "MISSION":
            if self.mult == 0.0:
                response.accepted = False
                response.reason = self.status
            else:
                response.accepted = True
                response.reason = ""
                self.pub.publish(Twist()) #To get rid of the old latched data
                self.pub_mode.publish(publish_string)
                self.mode = "MISSION"
        else:
            response.accepted = False
            response.reason = "Unknown Mode"

        return response


    def calc(self):
        if self.mode == "MISSION":
            return
        elif self.mode == "AUTO":
            self.linear_x = round(random.uniform(0.0, self.max_speed), 2)
            self.angular_z = round(random.uniform(-0.5, 0.5), 3)
        elif self.mode == "HOLD":
            self.linear_x = 0.0
            self.angular_z = 0.0


    def tick(self):
        msg = Twist()
        msg.linear.x = self.linear_x*self.mult
        msg.angular.z = self.angular_z
        if self.mode != "MISSION":
            self.pub.publish(msg)

    def hp(self, msg):
        self.status = msg.data
        if self.status == "HEALTHY":
            self.mult = 1.0
        elif self.status == "WARNING":
            self.mult = 0.5
        else:
            self.mult = 0.0


def main():
    rclpy.init()
    node = DriveNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()

if __name__ == '__main__':
    main()