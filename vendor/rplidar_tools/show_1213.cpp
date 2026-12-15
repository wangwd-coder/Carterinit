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

using namespace sl;
using namespace std;
int main(int argc, char **argv)
{
  std::string ip_2 = "192.168.1.2";
  std::string ip_3 = "192.168.1.3";


  std::unique_ptr<IChannel> new_channel_2(*createUdpChannel(ip_2, 8089));
  std::unique_ptr<ILidarDriver> new_lidar_2(*createLidarDriver());
  auto new_res_2 = new_lidar_2->connect(new_channel_2.get());
  if (SL_IS_OK(new_res_2))
  {
    sl_lidar_response_device_info_t device_info;
    new_res_2 = new_lidar_2->getDeviceInfo(device_info);
    if (SL_IS_OK(new_res_2))
    {
      cout << "192.168.1.2 is found, software-version is :" << device_info.firmware_version << endl;
    }
  }

  std::unique_ptr<IChannel> new_channel_3(*createUdpChannel(ip_3, 8089));
  std::unique_ptr<ILidarDriver> new_lidar_3(*createLidarDriver());
  auto new_res_3 = new_lidar_3->connect(new_channel_3.get());
  if (SL_IS_OK(new_res_3))
  {
    sl_lidar_response_device_info_t device_info;
    new_res_3 = new_lidar_3->getDeviceInfo(device_info);
    if (SL_IS_OK(new_res_3))
    {
      cout << "192.168.1.3 is found, software-version is :" << device_info.firmware_version << endl;
    }
  }
}
