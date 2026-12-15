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
  std::string ip_1 = "192.168.11.2";

  std::unique_ptr<IChannel> new_channel(*createUdpChannel(ip_1, 8089));
  std::unique_ptr<ILidarDriver> new_lidar(*createLidarDriver());
  auto new_res = new_lidar->connect(new_channel.get());
  if (SL_IS_OK(new_res))
  {
    sl_lidar_response_device_info_t device_info;
    new_res = new_lidar->getDeviceInfo(device_info);
    if (SL_IS_OK(new_res))
    {
      cout << "192.168.11.2 is found, software-version is :" << device_info.firmware_version << endl;
    }
  }

}
