# rplidar_tools — Slamtec 2D lidar helpers used by `carterinit rplidar`.
#
# Build (on the Jetson):
#   cmake -S vendor/rplidar_tools -B build && cmake --build build -j
# If rplidar_sdk is already cloned (ENABLE_LIDAR clones it to DESKTOP_DIR/rplidar_sdk)
# point the build at it and skip the download:
#   cmake -DRPLIDAR_SDK_DIR=/home/nvidia/Desktop/rplidar_sdk ...
cmake_minimum_required(VERSION 3.11)
project(rplidar_tools CXX)
set(CMAKE_CXX_STANDARD 11)

find_package(Threads REQUIRED)
set(THREADS_PREFER_PTHREAD_FLAG ON)

if(NOT DEFINED RPLIDAR_SDK_DIR)
  include(FetchContent)
  FetchContent_Declare(rplidar_sdk
    GIT_REPOSITORY https://github.com/Slamtec/rplidar_sdk.git
    GIT_TAG        master)
  FetchContent_MakeAvailable(rplidar_sdk)
  set(RPLIDAR_SDK_DIR ${rplidar_sdk_SOURCE_DIR})
endif()

# The SDK's own CMake builds the static library target `sl_lidar_sdk`.
add_subdirectory(${RPLIDAR_SDK_DIR}/sdk rplidar_sdk_build EXCLUDE_FROM_ALL)

foreach(tool show_112 show_1213 set_rplidar_ip)
  add_executable(${tool} ${tool}.cpp)
  target_link_libraries(${tool} PRIVATE sl_lidar_sdk Threads::Threads)
endforeach()
