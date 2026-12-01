import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from rclpy.signals import SignalHandlerOptions
from mars_msgs.srv import SetMode
from mars_msgs.action import DriveTo

class MissionClient(Node):
    def __init__(self):
        super().__init__('mission_client')
        self.declare_parameter('shelter_x', -2.0)
        self.declare_parameter('shelter_y', 0.0)
        self.declare_parameter('tolerance', 0.3)
        self.shelter_x = self.get_parameter('shelter_x').get_parameter_value().double_value
        self.shelter_y = self.get_parameter('shelter_y').get_parameter_value().double_value
        self.tolerance = self.get_parameter('tolerance').get_parameter_value().double_value
        self.mode_client = self.create_client(SetMode, 'rover/set_mode')
        self.action_client = ActionClient(self, DriveTo, 'rover/drive_to')
        self.goal_handle = None

    def set_mission(self):
        while not self.mode_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Service not available, waiting...')
        request = SetMode.Request()
        request.mode = "MISSION"
        future = self.mode_client.call_async(request)
        rclpy.spin_until_future_complete(self, future)
        return future.result()

    def send_goal(self):
        goal = DriveTo.Goal()
        goal.x = self.shelter_x
        goal.y = self.shelter_y
        goal.tolerance = self.tolerance
        self.action_client.wait_for_server()
        self.goal_future = self.action_client.send_goal_async(goal, feedback_callback=self.feedback_status)
        self.goal_future.add_done_callback(self.goal_status)

    def goal_status(self, future):
        self.goal_handle = future.result()
        if not self.goal_handle.accepted:
            self.get_logger().info('Goal denied')
            rclpy.shutdown()
            return
        self.get_logger().info('Goal accepted')
        self.result_future = self.goal_handle.get_result_async()
        self.result_future.add_done_callback(self.result_status)

    def feedback_status(self, feedback_msg):
        feedback = feedback_msg.feedback
        self.get_logger().info(f'Distance remaining {feedback.distance_remaining:.2f} m | battery {feedback.battery_pct:.1f}%')

    def result_status(self, future):
        result = future.result().result
        self.get_logger().info(f'Reached: {result.reached}, error: {result.final_error:.2f} m, battery used: {result.battery_used:.2f}%')
        rclpy.shutdown()


def main():
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    node = MissionClient()
    response = node.set_mission()
    if not response.accepted:
        node.get_logger().info(f'Mission refused: {response.reason}')
    else:
        node.send_goal()
        try:
            rclpy.spin(node)
        except KeyboardInterrupt:
            if node.goal_handle is not None:
                node.get_logger().info('Canceling goal')
                node.goal_handle.cancel_goal_async()
                rclpy.spin(node)
    node.destroy_node()
    rclpy.try_shutdown()

if __name__ == '__main__':
    main()