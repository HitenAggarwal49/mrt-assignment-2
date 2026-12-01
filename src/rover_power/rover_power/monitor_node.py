import rclpy
from std_msgs.msg import Float32MultiArray, String
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy

latched_qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE, durability=DurabilityPolicy.TRANSIENT_LOCAL)

class MonitorNode(Node):
    def __init__(self):
        super().__init__('monitor_node')
        self.declare_parameter('publish_hz', 2.0)
        self.publish_hz = self.get_parameter('publish_hz').get_parameter_value().double_value
        self.power_sub = self.create_subscription(Float32MultiArray, 'rover/power', self.power_status, 10)
        self.health_sub = self.create_subscription(String, 'rover/health', self.health_status, latched_qos)
        self.monitor_timer = self.create_timer(1/self.publish_hz, self.monitor)
        self.health = -1
        self.power = -1

    def monitor(self):
        self.time = self.get_clock().now()
        if self.power == -1 or self.health == -1:
            return

        battery, temperature = self.power.data[0], self.power.data[1]
        health = self.health.data

        stale = ""
        if (self.time - self.power_time).nanoseconds/1e9 >= 3/self.publish_hz:
            stale = " STALE"

        self.get_logger().info(f"[ROVER] battery {battery:.1f}%{stale} | temp {temperature:.1f}C{stale} | health {health}")

    def power_status(self, msg):
        self.power_time = self.get_clock().now()
        self.power = msg

    def health_status(self, msg):
        self.health = msg

def main():
    rclpy.init()
    monitor_node = MonitorNode()
    rclpy.spin(monitor_node)

if __name__ == '__main__':
    main()
