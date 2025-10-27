#!/usr/bin/env python3

import rclpy
from rclpy.node import Node 
from example_interfaces.msg import String

class RobotStationNode(Node):
    def __init__(self):
        super().__init__("robot_news_stadium")
        self.declare_parameter("robot_name", "RoboTAG")
        self.declare_parameter("timer", 0.5)
        self.robot_name_ = self.get_parameter("robot_name").value
        self.timer_period = self.get_parameter("timer").value
        self.publisher_ = self.create_publisher(String, "robot_news", 10)
        self.timer = self.create_timer(self.timer_period, self.publish_data)
        self.get_logger().info("Publsiher Started")
    
    def publish_data(self):
        msg = String()
        msg.data = "Hi, this is " + self.robot_name_ + " from the Robot News Station"
        self.publisher_.publish(msg)
            
                
def main(args=None):
    rclpy.init(args = args)
    node = RobotStationNode()
    rclpy.spin(node)
    rclpy.shutdown()
    
        
if __name__ == '__main__':
    main()