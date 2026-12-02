cmake_minimum_required(VERSION 3.19)
project(speaker)

# Path to a checkout of https://github.com/Cycling74/max-sdk-base (CI: commit c03a292, as Pshaper)
set(MAX_SDK_BASE "${CMAKE_SOURCE_DIR}/max-sdk-base" CACHE PATH "max-sdk-base checkout")

set(AUTHOR_DOMAIN "com.mgrigonis0")
set(BUNDLE_IDENTIFIER "speaker-tilde")
set(GIT_VERSION_TAG "0.1.0")
set(GIT_VERSION_MAJ 0)
set(GIT_VERSION_MIN 1)
set(GIT_VERSION_SUB 0)

add_subdirectory(source/projects/speaker_tilde)
