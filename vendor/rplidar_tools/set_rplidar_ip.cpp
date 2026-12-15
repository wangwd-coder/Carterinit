/*
Copyright (c) 2023, NVIDIA CORPORATION. All rights reserved.

NVIDIA CORPORATION and its licensors retain all intellectual property
and proprietary rights in and to this software, related documentation
and any modifications thereto. Any use, reproduction, disclosure or
distribution of this software and related documentation without an express
license agreement from NVIDIA CORPORATION is strictly prohibited.
*/
#include <iostream>
#include "sl_lidar.h"
#include "sl_lidar_driver.h"
#include <memory>
#include <sstream>

using namespace sl;
using namespace std;
int main(int argc, char** argv) {
  auto ip = argv[1];
  auto new_ip = argv[2];
  cout << ip << "   " << new_ip << endl;
  // Check if new lidar exists and exit if so
  std::unique_ptr<IChannel> new_channel(*createUdpChannel(new_ip, 8089));
  std::unique_ptr<ILidarDriver> new_lidar(*createLidarDriver());
  auto new_res = new_lidar->connect(new_channel.get());
  if (SL_IS_OK(new_res)) {
    sl_lidar_response_device_info_t device_info;
    new_res = new_lidar->getDeviceInfo(device_info);
    if (SL_IS_OK(new_res)) {
      cout << new_ip << "is already used, exiting..." << endl;
      exit(1);
    }
  }
  // Change lidar IP by connecting and sending command
  std::unique_ptr<IChannel> channel(*createUdpChannel(ip, 8089));
  std::unique_ptr<ILidarDriver> lidar(*createLidarDriver());
  auto res = lidar->connect(channel.get());
  if (SL_IS_OK(res)) {
    // Check if communication is possible before setting
    sl_lidar_response_device_info_t device_info;
    res = lidar->getDeviceInfo(device_info);
    if (!SL_IS_OK(res)) {
      
      cout << ip << "won't communicate, exiting..." << endl;
      exit(1);
    }
    // Set IP
    std::stringstream ss(new_ip);
    std::string token;
    sl_lidar_ip_conf_t conf = {{192, 168, 11, 2}, {255, 255, 255, 0}, {192, 168, 11, 2}};
    uint index = 0;
    while (getline(ss, token, '.')) {
      if (index >= 4) {
        break;
      } else if (index == 3) {
        conf.ip_addr[index] = std::stoi(token);
        conf.gw[index] = 1;
      } else {
        conf.ip_addr[index] = std::stoi(token);
        conf.gw[index] = std::stoi(token);
      }
      index++;
    }
    if (index != 4) {
      cout << "Expected 4 from IP" << endl;
      exit(1);
    }
    res = lidar->setLidarIpConf(conf);
    if (SL_IS_OK(res)) {
      cout << "Set lidar IP address to" << new_ip <<endl;

      lidar->reset();
    } else {
      cout << "fail to set ip" << endl;
      exit(1);
    }
  } else {
    cout << "fail to conect lidar" << endl;
    exit(1);
  }
}
