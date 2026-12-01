from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    namespace = LaunchConfiguration('namespace')
    params_file = LaunchConfiguration('params_file')

    return LaunchDescription([
        DeclareLaunchArgument('namespace', default_value=''),
        DeclareLaunchArgument(
            'params_file',
            default_value=PathJoinSubstitution([FindPackageShare('rover_nav'), 'config', 'rover_params.yaml'])),
        Node(package='rover_power', executable='power_node', name='power_node', namespace=namespace, parameters=[params_file], output='screen',),
        Node(package='rover_power', executable='health_node', name='health_node', namespace=namespace, parameters=[params_file], output='screen',),
        Node(package='rover_power', executable='monitor_node', name='monitor_node', namespace=namespace, parameters=[params_file], output='screen',),
        Node(package='rover_nav', executable='odom_node', name='odom_node', namespace=namespace, parameters=[params_file], output='screen',),
        Node(package='rover_nav', executable='drive_node', name='drive_node', namespace=namespace, parameters=[params_file], output='screen',),
        Node(package='rover_nav', executable='navigator_node', name='navigator_node', namespace=namespace, parameters=[params_file], output='screen',),
    ])
