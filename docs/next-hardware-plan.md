# Next Hardware Plan

## Immediate priority

The immediate priority remains the Latitude E6420 and GF119/NVD9 baseline.

1. Repeat real workload runs and record exact evidence.
2. Complete Dell ePSA and memtest86+.
3. Perform the Ethernet-versus-Wi-Fi isolation test.
4. Finish a native dot-product or GEMV kernel on Nouveau/Mesa.
5. Profile VRAM, PCIe, kernel dispatch, and sustained throughput.

Do not change NVIDIA drivers, firmware, BIOS, or clock settings until the
baseline and reversible test environment are recorded.

## Second target: GTX 970

The GeForce GTX 970 is a later Maxwell-era target.

Current state:

- exact card/BIOS/VRAM details are unknown until inventory;
- the existing host has a dead PSU;
- the host is not currently available for safe testing.

Planned gate:

- repair or replace the PSU;
- inventory PCIe, VRAM, BIOS, cooling, and power connectors;
- verify a modern NVIDIA or open-compute stack;
- establish a CPU baseline;
- compare CUDA/OpenCL/Vulkan and GF119 kernels;
- use the 970 only after GF119 custom-kernel success or as an independent
  reference system.

## Final target: Intel integrated graphics

Intel HD Graphics on the newer i7 is a lower-priority shared-memory target.

Planned gate:

- inventory the exact CPU/iGPU generation and memory channels;
- verify OpenCL, SYCL/oneAPI, Vulkan, or Mesa compute independently;
- measure shared-memory bandwidth and CPU/iGPU contention;
- benchmark dot-product, GEMV, classifier, and generate-and-check workloads;
- add iGPU acceleration only if end-to-end speed or operational utility beats
  CPU fallback.

Memory bandwidth is a first-class bottleneck for this stage.

## Cluster utility

The end goal is useful heterogeneous work, not maximum GPU count:

- route independent inference jobs to the most suitable node;
- replicate tiny specialists;
- use GF119 only for kernels that fit and execute correctly;
- use GTX 970 for a modern CUDA baseline;
- use Intel iGPU for optional shared-memory work;
- expose tokens, accepted outcomes, energy, and heat as separate outcomes.
