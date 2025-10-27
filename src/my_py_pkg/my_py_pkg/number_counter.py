#!/usr/bin/env python3

import rclpy
from rclpy.node import Node 
from example_interfaces.msg import Int64
from example_interfaces.srv import SetBool

class Counter(Node):
    def __init__(self):
        super().__init__("number_counter")
        self.counter_ = 0
        self.subscriber = self.create_subscription(Int64, "number", self.callback_number, 10)
        self.get_logger().info("Subscribing")
        self.publisher_ = self.create_publisher(Int64,"number_count",10)
        self.timer = self.create_timer(0.5, self.publish_data)
        self.get_logger().info("Publisher Started")
        self.service_ = self.create_service(SetBool, "reset_counter", self.callback_reset_counter)
        
    def callback_reset_counter(self,request :SetBool.Request, response :SetBool.Response):
        if request.data is True:
            self.counter_ = 0
            response.success = True
            response.message = "Counter Set to 0"
        else:
            response.success = False
            response.message = "Counter Not Set"
            
        return response
        
        
    def callback_number(self, msg: Int64):
        self.counter_+=msg.data
        self.get_logger().info(str(self.counter_))
        
    def publish_data(self):
        msg = Int64()
        msg.data = int(self.counter_)
        self.publisher_.publish(msg)
        
        
    
        
                
def main(args=None):
    rclpy.init(args = args)
    node = Counter()
    rclpy.spin(node)
    rclpy.shutdown()
    
        
if __name__ == '__main__':
    main()