#!/usr/bin/env python3

import math
import rclpy
import random
from rclpy.node import Node
from turtlesim.srv import Spawn, Kill
from functools import partial
from my_robot_interfaces.msg import Turtle, TurtleArray
from my_robot_interfaces.srv import TurtleCatch

class TurtleSpawnerNode(Node):
    def __init__(self):
        super().__init__("turtle_spawner")
        self.declare_parameter("turtle_name_prefix", "turtle")
        self.declare_parameter("spawn_time", 0.5)
        self.turtle_prefix_ = self.get_parameter(
            "turtle_name_prefix").value
        self.turtle_counter_ = 0
        self.alive_turtle_ = []
        self.publish_alive_turtles_ = self.create_publisher(
            TurtleArray, "alive_turtle", 10)
        self.kill_turtle_server_ = self.create_service(
            TurtleCatch, "kill_turtle", self.call_kill_service)
        self.request_kill_ = self.create_client(Kill, "/kill")
        self.client_ = self.create_client(Spawn, "/spawn")
        self.timer_ = self.create_timer(
            self.get_parameter("spawn_time").value, self.call_back_timer)
        
    def call_publish_alive_turtles(self):
        msg = TurtleArray()
        msg.turtle_array = self.alive_turtle_
        self.publish_alive_turtles_.publish(msg)
        
    def call_back_timer(self):
        self.turtle_counter_+=1
        turtle_name =  self.turtle_prefix_ + str(self.turtle_counter_)
        x = random.uniform(0.0, 11.0)
        y = random.uniform(0.0, 11.0)
        theta = random.uniform(0.0, 2*math.pi)
        self.call_spawn(turtle_name, x, y, theta)
    
    def call_spawn(self, turtle_name, x, y, theta):
        while not self.client_.wait_for_service(1.0):
            self.get_logger().warn("Waiting for Spawn server....")
        
        request = Spawn.Request()
        request.x = x
        request.y = y
        request.theta = theta
        request.name = turtle_name
        
        future = self.client_.call_async(request)
        future.add_done_callback(
            partial(self.callback_spawn_response, request = request))
        
    def callback_spawn_response(self, future, request):
        response:Spawn.Response = future.result()
        if response.name != "":
            self.get_logger().info("New alive turtle " + response.name)
            alive = Turtle()
            alive.turtle_name = response.name
            alive.x = request.x
            alive.y = request.y
            alive.theta = request.theta
            self.alive_turtle_.append(alive)
            self.call_publish_alive_turtles()
            
    def call_kill_service(self, request: TurtleCatch.Request, response: TurtleCatch.Response):
        name = request.turtle_name
        self.call_request_kill(name)
        response.success = True
        return response
    
    def call_request_kill(self, name):
        while not self.request_kill_.wait_for_service(1.0):
            self.get_logger().warn("Waiting for Kill Server")
        request = Kill.Request()
        request.name = name
        
        future = self.request_kill_.call_async(request)
        future.add_done_callback(
            partial(self.call_turtle_kill, name = name)
        ) 
    
    def call_turtle_kill(self, future, name):
        for (i,turtle) in enumerate(self.alive_turtle_):
            if turtle.turtle_name == name:
                del self.alive_turtle_[i]
                self.call_publish_alive_turtles()
                break
         
            
        
                
def main(args=None):
    rclpy.init(args = args)
    node = TurtleSpawnerNode()
    rclpy.spin(node)
    rclpy.shutdown()
    
        
if __name__ == '__main__':
    main()