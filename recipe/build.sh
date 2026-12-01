#!/bin/bash

if [[ "$target_platform" == osx-* ]]; then
    export CXXFLAGS="${CXXFLAGS} -D_LIBCPP_DISABLE_AVAILABILITY"
fi

# TEMPORARY: diagnose GCC running out of memory on api/ints_api.cc. Remove before merging.
if [[ "$target_platform" == linux-* && "$build_platform" == "$target_platform" ]]; then
    grep -E 'MemTotal|MemAvailable' /proc/meminfo
    nproc
    cmake -S . -B _diag ${CMAKE_ARGS} -DSKBUILD=ON -DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
        -DPython_EXECUTABLE="$PYTHON" -Dnanobind_DIR="$($PYTHON -m nanobind --cmake_dir)" \
        > _diag.log 2>&1 || { tail -40 _diag.log; exit 1; }
    $PYTHON "$RECIPE_DIR/oom_diag.py" _diag/compile_commands.json
    exit 1
fi

$PYTHON -m pip install . -vv --no-deps --no-build-isolation
