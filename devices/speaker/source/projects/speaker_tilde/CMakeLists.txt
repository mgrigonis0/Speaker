cmake_minimum_required(VERSION 3.19)

# Legacy Max SDK scripts (Pshaper's): the folder name "speaker_tilde" becomes the external "speaker~".
include(${MAX_SDK_BASE}/script/max-pretarget.cmake)

include_directories("${C74_INCLUDES}")

add_library(${PROJECT_NAME} MODULE speaker_tilde.cpp ../../core/v2core.h ../../core/preview.h ../../core/version.h)
target_compile_features(${PROJECT_NAME} PRIVATE cxx_std_17)
target_compile_options(${PROJECT_NAME} PRIVATE -O3 -fno-math-errno)

include(${MAX_SDK_BASE}/script/max-posttarget.cmake)
