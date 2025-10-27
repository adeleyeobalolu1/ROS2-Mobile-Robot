#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from my_robot_interfaces.srv import SetLed 
from my_robot_interfaces.msg import LedState

class LedNode(Node):
    def __init__(self):
        super().__init__("led_panel_node")
        self.declare_parameter("led_state", [0,0,0])
        self.led_state_ = self.get_parameter("led_state").value
        self.server_ = self.create_service(SetLed, "set_led", self.callback_set_led)
        self.publish_ = self.create_publisher(LedState, "led_panel_state", 10)
        self.get_logger().info("Set Led Node has Started")
        
    def callback_set_led(self, request: SetLed.Request, response: SetLed.Response):
        msg = LedState()
        if request.led_number in (1, 2, 3) and request.led_state == "on" :
            response.success = True
            self.led_state_[2] = 1
            msg.led_state = self.led_state_
            self.publish_.publish(msg)
            self.get_logger().info("Battery is empty and Led is ON")
        else:
            response.success = False
            self.led_state_[2] = 0
            msg.led_state = self.led_state_
            self.publish_.publish(msg)
            self.get_logger().info("Battery is Full and Led is OFF")
        return response
    
        
            
            
                
def main(args=None):
    rclpy.init(args = args)
    node = LedNode()
    rclpy.spin(node)
    rclpy.shutdown()
    
        
if __name__ == '__main__':
    main()
    