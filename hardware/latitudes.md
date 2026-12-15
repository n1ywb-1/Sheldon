# Latitude E6420 Findings

## CPU

- Intel Core i7-2640M
- 2 cores / 4 threads
- 2.80 GHz nominal
- Test stress loaded all cores and stabilized near 92–93°C
- No observed thermal-throttle counter change during the bounded test

## Memory

- 16 GiB total
- No MCE/MACHINE CHECK evidence found in sampled logs
- Memtest86+ remains a required hardware gate

## GPU

- NVIDIA GF119M NVS 4200M
- 512 MiB DDR3
- Current driver: Nouveau
- PCIe uses a discrete PCIe device BAR; the GPU is not unified RAM
- No CUDA/OpenCL/Vulkan hardware-backed compute was exposed in the initial inventory
- PCIe negotiated 2.5 GT/s (Gen1) at 16 lanes
- GPU runtime power state can suspend; EGL wake changes it to `active`
- NVD9 OpenGL 4.3/ES 3.1 renderer is exposed through EGL/Nouveau
- An initial GLES 3.1 compute shader compiled and linked on NVD9
- The first Python ctypes probe dispatched and returned `GL_INVALID_OPERATION (0x502)` after a buffer-marshalling issue
- A native C EGL/GLES 3.1 probe with explicit DRI_PRIME selection passed on NVD9
- The native probe compared 1,024 values with exact CPU reference values
- Twenty consecutive native probe runs passed
- This proves hardware-backed NVD9 execution, but not yet efficient GEMV or LLM kernels

## Wi-Fi

- Intel Centrino Advanced-N 6250
- iwlwifi/iwldvm
- Sustained bidirectional test reached about 17 MB/s receive throughput
- No iwlwifi kernel error or reconnect was captured during that test

## Thermal

- Fan reached roughly 4.2k RPM during all-core stress
- 86°C is the high/threshold sensor reading
- 100°C is the critical sensor reading
- 95°C and 5-minute test limits were used for bounded tests

## Required experiments

1. Dell ePSA hardware test.
2. memtest86+.
3. Ethernet-only versus Wi-Fi A/B period.
4. Nouveau/OpenCL/CUDA exposure test.
5. One correct GPU numerical kernel.
