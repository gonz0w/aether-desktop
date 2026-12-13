# GPL-2.0-or-later
# Private Linux ARM64 control only. See the #182 verification report.
cmake_minimum_required(VERSION 3.20)
project(fvwm_sample LANGUAGES C)
enable_testing()
find_package(PkgConfig REQUIRED)
find_program(GO go REQUIRED)
find_program(PYTHON python3 REQUIRED)
set(CMAKE_C_STANDARD 11)
set(CMAKE_C_EXTENSIONS OFF)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)
set(CMAKE_SKIP_RPATH ON)

pkg_check_modules(NATIVE REQUIRED IMPORTED_TARGET
    fontconfig ice libevent>=2.0 x11 xft xrandr>=1.5 xt xtrans xext
    freetype2 fribidi libpng>=1.6.59 librsvg-2.0>=2.52
    cairo sm xcursor xfixes xpm xrender)
include(CheckCSourceCompiles)
set(CMAKE_REQUIRED_LIBRARIES PkgConfig::NATIVE)
check_c_source_compiles([=[
#include <X11/XKBlib.h>
int main(void) {
    return XkbKeycodeToKeysym((Display *)0, 0, 0, 0) == NoSymbol;
}
]=] XKB)
if(NOT XKB)
    message(FATAL_ERROR "Xlib XKB key translation is required")
endif()
set(PREFIX "${CMAKE_INSTALL_PREFIX}")
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS
    src/.current-version library.txt core.txt buttons.txt)
file(STRINGS src/.current-version VERSION LIMIT_COUNT 1)
configure_file(config.h.in config.h @ONLY)

add_compile_options(-O2 -g -UNDEBUG -fno-common -fstack-protector-strong
    -fstack-clash-protection -Werror=implicit-function-declaration
    -Werror=incompatible-pointer-types)
add_compile_definitions(_FORTIFY_SOURCE=3 _FILE_OFFSET_BITS=64)
add_link_options(-pie -Wl,-z,relro,-z,now,-z,noexecstack -Wl,--as-needed)
include_directories("${CMAKE_CURRENT_BINARY_DIR}" src src/fvwm)
file(STRINGS library.txt COMMON)
file(STRINGS core.txt CORE)
file(STRINGS buttons.txt BUTTONS)
add_library(common STATIC ${COMMON})
target_include_directories(common PRIVATE src/libs)
target_link_libraries(common PUBLIC PkgConfig::NATIVE m)
add_library(accessibility STATIC src/libs/module_accessibility.c)
target_link_libraries(accessibility PUBLIC common)
add_executable(fvwm3 ${CORE})
target_link_libraries(fvwm3 PRIVATE common)
add_executable(FvwmButtons ${BUTTONS})
target_include_directories(FvwmButtons PRIVATE src/modules/FvwmButtons)
target_link_libraries(FvwmButtons PRIVATE accessibility common)
install(TARGETS fvwm3 RUNTIME DESTINATION bin)
install(TARGETS FvwmButtons RUNTIME DESTINATION libexec/fvwm3/${VERSION})

set(PROMPT "${CMAKE_CURRENT_SOURCE_DIR}/src/bin/FvwmPrompt")
file(GLOB_RECURSE GO_SOURCES CONFIGURE_DEPENDS "${PROMPT}/*.go")
set(CLIENT "${CMAKE_CURRENT_BINARY_DIR}/FvwmCommand")
add_custom_command(OUTPUT "${CLIENT}"
    COMMAND "${CMAKE_COMMAND}" -E env
        "GOCACHE=${CMAKE_CURRENT_BINARY_DIR}/go-cache"
        GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off
        "${GO}" build -C "${PROMPT}" -mod=vendor
        -ldflags "-X main.version=${VERSION}-released"
        -o "${CLIENT}" ./cmd/fvwmcommand
    DEPENDS ${GO_SOURCES} "${PROMPT}/go.mod" "${PROMPT}/go.sum"
        "${PROMPT}/internal/commandmeta/commands.json"
    VERBATIM)
add_custom_target(client ALL DEPENDS "${CLIENT}")
install(PROGRAMS "${CLIENT}" DESTINATION bin)

add_executable(test-graphics-eval-policy src/tests/test_graphics_eval_policy.c
    src/libs/graphics_eval_policy.c)
target_include_directories(test-graphics-eval-policy PRIVATE src/tests)
add_test(NAME graphics-eval-policy COMMAND test-graphics-eval-policy)
add_test(NAME command-client COMMAND "${PYTHON}"
    "${CMAKE_CURRENT_SOURCE_DIR}/src/tests/test_command_client.py"
    --command "${CLIENT}")
set_tests_properties(command-client PROPERTIES TIMEOUT 90 RUN_SERIAL TRUE)
