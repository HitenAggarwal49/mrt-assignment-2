from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    rover_launch = PathJoinSubstitution([FindPackageShare('rover_nav'), 'launch', 'rover.launch.py'])
    config = PathJoinSubstitution([FindPackageShare('rover_nav'), 'config'])

    return LaunchDescription([
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(rover_launch),
            launch_arguments={'namespace': 'r1', 'params_file': PathJoinSubstitution([config, 'r1_params.yaml'])}.items()),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(rover_launch),
            launch_arguments={'namespace': 'r2', 'params_file': PathJoinSubstitution([config, 'r2_params.yaml'])}.items()),
    ])