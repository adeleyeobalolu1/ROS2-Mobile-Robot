#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from my_robot_interfaces.msg import BatteryState
from my_robot_interfaces.srv import SetLed
from functools import partial


class BatteryNode(Node):
    def __init__(self):
        super().__init__("battery_node")
        self.battery_state_ = "Full"
        self.last_time_battery_state_changed_ = self.get_current_time_seconds()
        self.client_ = self.create_client(SetLed, "set_led")
        self.battery_timer_ = self.create_timer(0.1, self.check_battery_timer)
        self.get_logger().info("Battery Node Started")
        
    def get_current_time_seconds(self):
        seconds  , nanoseconds = self.get_clock().now().seconds_nanoseconds()
        return seconds + nanoseconds / 1000000000.0
    
    def check_battery_timer(self):
        time_now = self.get_current_time_seconds()
        if self.battery_state_ == "Full":
            if time_now - self.last_time_battery_state_changed_ > 4.0:
                self.battery_state_ = "Empty"
                self.get_logger().info("Battery is Empty! Charging...")
                self.last_time_battery_state_changed_ = time_now
                self.call_set_led(2, "on")
        if self.battery_state_ == "Empty":
            if time_now - self.last_time_battery_state_changed_ > 6.0:
                self.battery_state_ = "Full"
                self.get_logger().info("Battery is now Full")
                self.last_time_battery_state_changed_ = time_now
                self.call_set_led(0, "off")
      
        
    def call_set_led(self, led_number, led_state):
        while not self.client_.wait_for_service(1.0):
            self.get_logger().warn("Waiting for Set Led Service")
            
        request = SetLed.Request()
        request.led_number = led_number
        request.led_state = led_state
        
        future = self.client_.call_async(request)
        future.add_done_callback(self.callback_set_led)
        
    def callback_set_led(self, future):
        response: SetLed.Response = future.result()
        if response.success:
            self.get_logger().info("Led is ON")
        else:
            self.get_logger().info("Led is OFF")
            
        
            
                
def main(args=None):
    rclpy.init(args = args)
    node = BatteryNode()
    rclpy.spin(node)
    rclpy.shutdown()
    
        
if __name__ == '__main__':
    main()
    