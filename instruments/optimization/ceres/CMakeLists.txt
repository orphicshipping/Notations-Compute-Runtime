cmake_minimum_required(VERSION 3.16)
project(scr_ceres_instrument LANGUAGES CXX)

find_package(Ceres 2.2 REQUIRED)

if(NOT DEFINED SCR_INTERFACE_DIR OR NOT DEFINED SCR_MODEL_DIR)
  message(FATAL_ERROR "Set SCR_INTERFACE_DIR and SCR_MODEL_DIR to generated headers")
endif()

add_library(scr_ceres SHARED fit_exponential.cpp)
target_compile_features(scr_ceres PRIVATE cxx_std_17)
target_include_directories(scr_ceres PRIVATE "${SCR_INTERFACE_DIR}" "${SCR_MODEL_DIR}")
target_link_libraries(scr_ceres PRIVATE Ceres::ceres)
if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
  target_compile_options(scr_ceres PRIVATE -fno-fast-math -ffp-contract=off)
endif()
set_target_properties(scr_ceres PROPERTIES OUTPUT_NAME "scr_ceres")
