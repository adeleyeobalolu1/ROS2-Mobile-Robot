#!/usr/bin/env python3

import rclpy
import math
from rclpy.node import Node 
from turtlesim.msg import Pose
from functools import partial
from geometry_msgs.msg import Twist
from my_robot_interfaces.msg import Turtle, TurtleArray
from my_robot_interfaces.srv import TurtleCatch

class TurtleControllerNode(Node):
    def __init__(self):
        super().__init__("turtle_controller")
        self.target_turtles_:Turtle = None
        self.declare_parameter("catch_closest_turtle", True)
        self.catch_closest_turtle = self.get_parameter("catch_closest_turtle").value
        self.pose_: Pose = None
        self.cmd_vel_publisher_ = self.create_publisher(Twist, "/turtle1/cmd_vel",10)
        self.pose_subscriber_ = self.create_subscription(Pose, "/turtle1/pose", 
                                                    self.callback_turtle_pose, 10)
        self.alive_turtle_subscriber_ = self.create_subscription(TurtleArray, 
                                                                 "alive_turtle", self.callback_alive_turtle, 10)
        self.kill_turtle_catch_ = self.create_client(TurtleCatch, "kill_turtle")
        self.control_loop_timer_ = self.create_timer(0.01, self.control_loop)
        
    def callback_turtle_pose(self, msg: Pose):
        self.pose_ = msg
    
    def callback_alive_turtle(self, msg: TurtleArray):
        if len(msg.turtle_array) > 0:
            if self.catch_closest_turtle:
                closest_turtle = None
                closest_distance = None
                
                for turtle in msg.turtle_array:
                    dist_x = turtle.x - self.pose_.x
                    dist_y = turtle.y - self.pose_.y
                    distance = math.sqrt(dist_x*dist_x  + dist_y*dist_y)
                    
                    if closest_turtle == None or distance < closest_distance:
                        closest_turtle = turtle
                        closest_distance = dist_x
                self.target_turtles_ = closest_turtle
            else:
                self.target_turtles_ = msg.turtle_array[0]
            
    def call_kill_turtle(self, turtle_name):
        while not self.kill_turtle_catch_.wait_for_service(1.0):
            self.get_logger().warn("Waiting...")
        
        request = TurtleCatch.Request()
        request.turtle_name = turtle_name
        
        future = self.kill_turtle_catch_.call_async(request)
        future.add_done_callback(
            partial(self.callback_kill, request = request)
        )
        
    def callback_kill(self, future, request):
        response: TurtleCatch.Response = future.result()
        if not response.success:
            self.get_logger().error("Turtle "+ request + " could not be removed")
    
    def control_loop(self):
        if self.pose_ == None or self.target_turtles_ == None:
            return
        
        dist_x = self.target_turtles_.x - self.pose_.x
        dist_y = self.target_turtles_.y - self.pose_.y
        distance = math.sqrt(dist_x*dist_x  + dist_y*dist_y)
        
        
        cmd = Twist()
        
        if distance > 0.5:
            cmd.linear.x = 2*distance
            goal_theta = math.atan2(dist_y, dist_x)
            ang_diff = goal_theta - self.pose_.theta
            if ang_diff > math.pi:
                ang_diff -= 2*math.pi
            elif ang_diff < -math.pi:
                ang_diff += 2*math.pi        
            cmd.angular.z = 6*ang_diff
        else:
            cmd.angular.z = 0.0
            cmd.linear.x = 0.0 
            self.call_kill_turtle(self.target_turtles_.turtle_name)  
            self.target_turtles_ = None
        self.cmd_vel_publisher_.publish(cmd)
        
        
                
def main(args=None):
    rclpy.init(args = args)
    node = TurtleControllerNode()
    rclpy.spin(node)
    rclpy.shutdown()
    
        
if __name__ == '__main__':
    main()
    