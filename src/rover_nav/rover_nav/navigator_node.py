import math
import time
import rclpy
from geometry_msgs.msg import Twist
from std_msgs.msg import String, Float32MultiArray
from mars_msgs.msg import RoverOdometry
from mars_msgs.action import DriveTo
from rclpy.node import Node
from rclpy.action import ActionServer, GoalResponse, CancelResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy

latched_qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE, durability=DurabilityPolicy.TRANSIENT_LOCAL)

class NavigatorNode(Node):
    def __init__(self):
        super().__init__('navigator_node')
        self.x = 0.0
        self.y = 0.0
        self.heading = 0.0
        self.battery = 100.0
        self.status = ""
        self.mode = ""
        self.pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.odom_sub = self.create_subscription(RoverOdometry, 'rover/odom', self.odom_status, 10)
        self.power_sub = self.create_subscription(Float32MultiArray, 'rover/power', self.power_status, 10)
        self.health_sub = self.create_subscription(String, 'rover/health', self.health_status, latched_qos)
        self.mode_sub = self.create_subscription(String, 'rover/mode', self.mode_status, latched_qos)
        self.srv = ActionServer(self, DriveTo, 'rover/drive_to', self.execute, goal_callback=self.decide_goal, cancel_callback=self.decide_cancel, callback_group=ReentrantCallbackGroup())

    def odom_status(self, msg):
        self.x = msg.x
        self.y = msg.y
        self.heading = msg.heading

    def power_status(self, msg):
        self.battery = msg.data[0]

    def health_status(self, msg):
        self.status = msg.data

    def mode_status(self, msg):
        self.mode = msg.data

    def decide_goal(self, goal):
        if self.mode != "MISSION":
            return GoalResponse.REJECT
        return GoalResponse.ACCEPT

    def decide_cancel(self, goal_handle):
        return CancelResponse.ACCEPT

    def execute(self, goal_handle):
        goal = goal_handle.request
        start_battery = self.battery
        last_feedback = self.get_clock().now()
        result = DriveTo.Result()

        while True:
            dx = goal.x - self.x
            dy = goal.y - self.y
            distance = math.hypot(dx, dy)
            result.final_error = distance
            result.battery_used = start_battery - self.battery

            if goal_handle.is_cancel_requested:
                self.pub.publish(Twist())
                goal_handle.canceled()
                result.reached = False
                return result

            if self.status == "CRITICAL":
                self.pub.publish(Twist())
                goal_handle.abort()
                result.reached = False
                return result

            if distance < goal.tolerance:
                self.pub.publish(Twist())
                goal_handle.succeed()
                result.reached = True
                return result

            error = math.atan2(dy, dx) - self.heading
            error = math.atan2(math.sin(error), math.cos(error))
            msg = Twist()
            if abs(error) > 0.3:
                msg.angular.z = 0.5 if error > 0 else -0.5
            else:
                msg.linear.x = min(0.5, distance)
                msg.angular.z = 0.8*error
            self.pub.publish(msg)

            now = self.get_clock().now()
            if (now - last_feedback).nanoseconds/1e9 >= 0.5:
                feedback = DriveTo.Feedback()
                feedback.distance_remaining = distance
                feedback.battery_pct = self.battery
                goal_handle.publish_feedback(feedback)
                last_feedback = now

            time.sleep(0.05)


def main():
    rclpy.init()
    node = NavigatorNode()
    executor = MultiThreadedExecutor()
    executor.add_node(node)
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()

if __name__ == '__main__':
    main()