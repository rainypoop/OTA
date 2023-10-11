#!/bin/sh
# Fetch only the SKY130 primitive models this project needs (about 30 MB)
git clone --depth 1 --filter=blob:none --sparse https://github.com/google/skywater-pdk-libs-sky130_fd_pr.git sky130_fd_pr
cd sky130_fd_pr && git sparse-checkout set models cells/nfet_01v8 cells/pfet_01v8
