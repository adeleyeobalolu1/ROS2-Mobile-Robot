from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    ld = LaunchDescription()
    param_config = os.path.join(get_package_share_directory("my_robot_bringup"),
                                "config", "number_app.yaml")
    
    number_publisher = Node(
        package = "my_py_pkg",
        executable= "number_publisher",
        name= "num",
        remappings= [("/number", "/my_number")],
        #parameters=[
        #    {"num_data": 20},
        #    {"timer_period": 2.0}
        # ]
        parameters=[param_config]        
    )
    
    number_counter = Node(
        package = "my_py_pkg",
        executable = "number_counter",
        name= "counter",
        remappings= [("/number", "/my_number")]
    )
    
    ld.add_action(number_publisher)
    ld.add_action(number_counter)
    
    return ld