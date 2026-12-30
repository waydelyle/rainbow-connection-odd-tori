#!/bin/sh
set -eu
: "${CADICAL:?Set CADICAL to a built CaDiCaL rel-2.1.3 source directory}"
"${CXX:-c++}" -std=c++20 -O3 -I"$CADICAL/src" verification/search.cpp "$CADICAL/build/libcadical.a" -o verification/search
