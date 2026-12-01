import rclpy
from std_msgs.msg import Float32MultiArray, String
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy

latched_qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE, durability=DurabilityPolicy.TRANSIENT_LOCAL)

class HealthNode(Node):
    def __init__(self):
        super().__init__('health_node')
        self.last_state= ""
        self.sub = self.create_subscription(Float32MultiArray, 'rover/power', self.on_power, 10)
        self.pub = self.create_publisher(String, 'rover/health', latched_qos)

    def on_power(self, msg):
        battery, temperature = msg.data[0], msg.data[1]
        if temperature > 70:
            state = "OVERHEAT"
        elif battery >= 40:
            state = "HEALTHY"
        elif battery >= 15:
            state = "WARNING"
        else:
            state = "CRITICAL"

        if state == "HEALTHY" and (self.last_state == "WARNING" or self.last_state == "CRITICAL") and battery <=43:
            state = "WARNING"
        elif state == "WARNING" and self.last_state == "CRITICAL" and battery <= 18:
            state = "CRITICAL"

        if state != self.last_state:
            health = String()
            health.data = state
            self.pub.publish(health)
        self.last_state = state


def main():
    rclpy.init()

    health_pubsub = HealthNode()

    rclpy.spin(health_pubsub)

if __name__ == '__main__':
    main()
