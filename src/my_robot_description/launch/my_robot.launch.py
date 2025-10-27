from launch import LaunchDescription
from launch_ros.parameter_descriptions import ParameterValue
from launch.substitutions import Command
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    ld = LaunchDescription()
    urdf_file = os.path.join(get_package_share_directory("my_robot_description"),
                                "urdf", "my_robot.urdf.xacro")
    rviz_path = os.path.join(get_package_share_directory("my_robot_description"),
                                "rviz", "my_urdf_config.rviz") 
    robot_description = ParameterValue(Command(['xacro ', urdf_file]), value_type=str)
    
    robot_state_publisher = Node(
        package = "robot_state_publisher",
        executable= "robot_state_publisher",
        parameters=[{'robot_description': robot_description}]       
    )
    
    joint_state_publisher_gui = Node(
        package = "joint_state_publisher_gui",
        executable = "joint_state_publisher_gui"
    )
    
    rviz2 = Node(
        package = "rviz2",
        executable = "rviz2",
        arguments= ['-d', rviz_path] 
    )
    
    ld.add_action(robot_state_publisher)
    ld.add_action(joint_state_publisher_gui)
    ld.add_action(rviz2)
    
    return ld