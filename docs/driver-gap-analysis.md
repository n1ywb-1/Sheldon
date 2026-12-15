# Driver and Compute Gap Analysis

## Hardware

- NVIDIA GF119M, PCI ID `10de:1056`, subsystem `1028:1493`.
- 512 MiB DDR3, PCIe max Gen2 x16, current Gen1 x16.
- Optimus/vga_switcheroo is detected.
- Nouveau runtime state exposes D0/active and suspended/auto states.
- Nouveau initializes `NVD9`, reports VRAM and GART, and has a 512 KiB ROM exposure.
- GPU is on render node `renderD129`.

## Working route

**Nouveau + Mesa 25.2.8 + EGL/GLES 3.1**

Status:

- Hardware-backed NVD9 OpenGL ES 3.1 device.
- OpenGL core 4.3 is also exposed.
- GLES compute shader compiled and linked.
- 1,024-element SSBO elementwise kernel passed exact CPU comparison.
- Twenty consecutive native-C runs passed.
- Python ctypes initially gave a false negative due buffer marshalling.

Value:

- This is the best immediately available open-source compute proof.
- It provides memory allocation, shader dispatch, synchronization, and readback paths.
- It is a suitable bridge for custom dot-product, GEMV, and quantized GEMV kernels.

Unknown:

- Peak compute throughput.
- Compute-engine versus graphics/GPGPU scheduling efficiency.
- Long-run stability.
- Thermal and clock behavior under sustained dispatch.
- Kernel support for quantized or integer-heavy shaders.

## Nouveau kernel/DRM

The Ubuntu Linux 7.0 kernel headers include Nouveau GF119 coverage for:

- graphics engine
- graphics context
- display
- DMA and user DMA
- PMU
- GPIO/I2C
- PM/clock/thermal
- MMU, BAR, FB/RAM

The header-only package contains Kbuild references for GF119/Fermi, but not a complete source tree for deeper static tracing.

Observed gap:

- The copy-engine channel initialization reports failure in the kernel log.
- Nouveau falls back to M2MF buffer copies.
- This may affect bulk transfers and compute throughput but did not block 1,024-element GLES dispatch.
- GPU memory transfer benchmarks are still required.

## Mesa/NVK

Mesa exposes the NVD9 through `Nouveau` on OpenGL/GLES.

Mesa NVK is not a useful CUDA/Vulkan route for GF119:

- NVK is documented to start at Kepler.
- Vulkan enumerates only llvmpipe after explicit Nouveau selection in this environment.
- Zink/NVK would not establish Fermi hardware compute.

Potential value:

- Mesa OpenGL/GLES compute can serve as a runtime and debugger.
- Vulkan is a lower priority until it is independently demonstrated on GF119.

## Proprietary NVIDIA

### 390.157 branch

Likely final Fermi-supporting proprietary stack:

- NVIDIA-supported NVS 4200M.
- OpenCL support is prior-art credible.
- CUDA 8 is the last toolkit with SM 2.x support.
- Modern Linux kernel, libc, GCC, X.org, and Ubuntu 24.04 compatibility are unknown.
- A disposable VM/container or old OS snapshot is required before host installation.

Potential value:

- CUDA and PTX can give a more direct compute API.
- CUDA 8 is still the strongest path for Fermi-native kernels.
- Proprietary OpenCL may expose broader compute support than Nouveau.

### 470/535 and newer

Not viable for GF119:

- GF119 is outside the maintained Fermi branch.
- These packages may coexist but should not be presented as usable GPU acceleration.

## CUDA/OpenCL tools

Packages available or absent:

- No `nvidia-smi`.
- No CUDA runtime/library installed.
- No `clinfo`.
- No current proprietary NVIDIA ICD.
- `mesa-opencl-icd` and `pocl-opencl-icd` are available but not evidence of hardware support.
- The Fermi-specific OpenCL and CUDA prior art has been reproduced on other GF119/Fermi hardware, not this exact laptop.

## Binary reverse-engineering policy

If a proprietary 390.x package is examined:

1. Preserve checksums and package metadata.
2. Preserve ELF headers, dependencies, exported symbols, device tables, and strings.
3. Extract device IDs and OpenCL/CUDA feature names.
4. Compare against open-source Nouveau/Mesa behavior.
5. Use static disassembly only for compatibility or interoperability analysis.
6. Respect NVIDIA license, copy protection, access controls, and redistribution limits.
7. Test only in a disposable or recoverable environment.

Do not modify GPU firmware or proprietary binaries in-place on the current laptop.

## Current recommendation

The next work should be:

1. Native GLES dot-product/GEMV kernels on NVD9.
2. CPU/GPU throughput and PCIe/VRAM transfer characterization.
3. Proprietary 390.x/OpenCL test in a disposable environment.
4. Static Mesa/Nouveau source gap analysis.
5. Tiny classifier or ternary/GEMV runtime only after dot-product and GEMV are stable.
