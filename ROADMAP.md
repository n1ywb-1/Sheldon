# Sheldon Roadmap

## Phase 0 - Freeze diagnosis and stable baseline

**Goal:** determine which component causes intermittent hard locks.

Work:

- Preserve boot, kernel, thermal, memory, and network telemetry.
- Correlate previous-boot logs with thermal peaks and Wi-Fi activity.
- Run CPU and Wi-Fi stress tests only with explicit limits.
- Isolate Ethernet from Wi-Fi with an A/B test.
- Verify RAM with memtest86+ and Dell ePSA.
- Check fan, heatsink, paste, GPU, and power hardware.

Acceptance gate:

- Reproducible variable with a confidence level.
- No assertion of GPU or Wi-Fi fault until it matches the lock pattern.
- Final thermal baseline includes fan RPM, sensor values, workload, and throttle counters.

## Phase 1 - Hardware identification

**Goal:** determine every available compute path for the first GPU.

Work:

- Record PCI, BAR, DRM, PCIe, VRAM, and IOMMU state.
- Inventory OpenGL, Vulkan, OpenCL, CUDA, Nouveau, and proprietary driver availability.
- Identify exact NVIDIA 390.x and CUDA 8 compatibility.
- Test whether a device is CPU fallback, llvmpipe, or hardware-backed.
- Inspect every available driver route and create a gap matrix:
  - Nouveau kernel/DRM/Mesa implementation.
  - NVIDIA proprietary legacy 390.x.
  - NVIDIA proprietary 470/535 and their supported GPU subset.
  - CUDA 8 and compatible CUDA runtimes/toolchains.
  - Proprietary OpenCL and CUDA interoperability.
  - Mesa/OpenGL compute, EGL/GBM and GLES compute.
  - NVK/Vulkan, Zink, Clover, Rusticl, OpenCL C compatibility.
  - LLVM, Mesa, libdrm, Nouveau, and kernel source revisions.
- Statistically analyze source for:
  - NVD9/GF119 chip coverage.
  - missing compute engines and push-buffer support.
  - OpenCL or compute API blockers.
  - memory, DMA, synchronization, and PCIe implementation gaps.
  - ABI and kernel-compatibility requirements.
- Inspect binary-only proprietary drivers only through safe, read-only or disposable-environment methods.
- Extract or preserve actionable evidence such as supported device IDs, compute capability, driver version, CUDA/OpenCL device names, API tables, firmware paths, and exported symbols.
- Reverse engineer binary drivers only for compatibility analysis or interoperability work that does not bypass licensing, copy protection, or access controls.

## Phase 1A - Binary and source gap analysis

Create a matrix for every candidate implementation.

Columns:

- source type: open source, binary, firmware, shim, or patch.
- license and redistribution constraint.
- target kernel, libc, compiler, and CUDA versions.
- target architecture and compute capability.
- GF119/NVS 4200M device support.
- exposed API and device name.
- memory model and VRAM limit.
- compute shader or kernel execution support.
- DMA and synchronization support.
- PCIe and suspend/resume behavior.
- known lockup or numerical-correctness risk.
- effort to test, patch, port, or wrap.
- value to the Sheldon runtime.

Binary-driver evidence should come from a recoverable snapshot:

1. Package inventory and checksums.
2. ELF headers, dynamic dependencies, symbols, version strings, strings, and notes.
3. Exported OpenCL/CUDA library interfaces.
4. Device IDs and architecture tables.
5. Disassembly around device rejection or API dispatch only when licensed source is unavailable.
6. Compare behavior in a VM, container, older host, or spare boot environment.

No binary patch is applied to the host before it is analyzed in a disposable environment and its licensing/driver ABI is understood.

Acceptance gate:

- Target GPU has a named device and measured VRAM allocation.
- Numerical vector test passes on the hardware device.
- llvmpipe, CPU OpenCL, and simulated devices are explicitly excluded.

## Phase 2 - One correct GPU kernel

**Goal:** implement the smallest useful numerical kernel.

Suggested order:

1. Copy and memory checks.
2. Elementwise add/multiply.
3. Dot product.
4. GEMV.
5. Quantized GEMV.
6. Softmax and residual/norm operations.

Each kernel must include CPU reference output, exact or tolerance-based comparison, allocations, synchronization, throughput, PCIe transfer, and VRAM residency.

Acceptance gate:

- Correct across boundary sizes and multiple invocation patterns.
- GPU result matches CPU within a declared tolerance.
- Kernel works repeatedly without lockups or memory corruption.
- GPU execution is either faster or demonstrably useful for the target architecture.

## Phase 3 - Tiny CPU/GPU operator runtime

**Goal:** build a minimal runtime with CPU fallback.

Work:

- One graph/operation description format.
- Explicit tensors, shapes, dtypes, quantization, offsets, and memory ownership.
- Per-operator GPU/CPU selection.
- PCIe and VRAM streaming policy.
- Numerical test vectors and operator logging.
- Runtime can fall back operator-by-operator.

Acceptance gate:

- Identical input produces identical accepted output across CPU and GPU configurations.
- Failures leave the process alive and no silent fallback occurs.
- Peak VRAM and active-buffer lifetime are logged.

## Phase 4 - Tiny classifier

**Goal:** reduce agent/tool-output token cost.

Target:

- 5–20M-parameter encoder or embedding classifier.
- Binary `error/no-error` plus confidence and evidence offsets.
- Sliding-window input for large command output.
- Recall-biased calibration.
- Low-confidence and disagreement escalation to a supervising agent.

Training data:

- Shell/build/test failures and successes.
- Logs containing error-like words but representing success.
- Tool reports, stack traces, truncated output, and ANSI escapes.
- Per-chunk labels and exact evidence spans.

Acceptance gate:

- False-negative rate meets the predefined supervisor-safety threshold.
- No successful-looking log can be silently suppressed.
- Mixed short and long outputs are handled correctly.
- Output latency and memory usage are measured.

## Phase 5 - Tiny constrained generator

**Goal:** generate valid candidates for hard-verifier domains.

Initial domains:

- Configuration files.
- Project-specific DSL or API calls.
- Shell command fragments.
- Structured code patches.
- Tool-routing arguments.
- Small symbolic expressions.

Architecture:

- Tiny generator.
- Constrained decoder or grammar.
- Hard parser/compiler/test gate.
- Retry budget and confidence tracking.
- Optional supervisor review.

Acceptance gate:

- A hard gate must reject invalid candidates.
- Verified-correct output rate and median samples-to-pass are reported.
- Acceptance probability is task-specific and repeatable.
- The supervisor sees verifier failures and ambiguity.

## Phase 6 - Extreme quantization

**Goal:** fit useful models and kernels into 512 MiB.

Stages:

1. FP32 or FP16 teacher/training baseline.
2. Distill or train a 50–300M task specialist.
3. 4-bit baseline.
4. 2-bit/ternary QAT.
5. 1-bit/binary only if binary or XNOR/popcount kernels pass.
6. Pruning, sparse matrices, shared embeddings, and small vocabularies.

Acceptance gate:

- Weight size is not confused with complete runtime footprint.
- Quantized output remains within task-specific thresholds.
- KV cache, workspace, and OS/driver allocations remain bounded.
- GPU kernels outperform or meaningfully supplement the CPU control.

## Phase 7 - From-scratch and cloud-assisted training

**Goal:** reduce expensive, fragile local training requirements.

Work:

- Hugging Face Transformers/Datasets/Accelerate for training and evaluation.
- Custom tiny Transformer or encoder training.
- Cloud GPU for the teacher, gradient search, distillation, and ablations.
- Local GPU or CPU as validation and deployment control.
- Reproducible seeds, configs, data hashes, and metric tables.

Acceptance gate:

- Cloud and local runs use the same tokenizer and evaluation harness.
- The final artifact contains architecture, weights, calibration, and license metadata.
- No training claim depends on undisclosed hyperparameters or leaks.

## Phase 8 - Heterogeneous cluster

**Goal:** aggregate old GPUs without pretending they are modern accelerators.

Modes:

- Independent-node request routing.
- Replicated tiny specialists.
- CPU-hosted model with GPU GEMM/GEMV offload.
- Expert routing or model sharding if transport remains practical.
- Whole-model local caching and streaming.

Acceptance gate:

- Node failure does not corrupt accepted output.
- Work is attributed to one node and hardware configuration.
- Transfer cost, VRAM, and PCIe bandwidth are visible.
- Cluster uses useful work and thermal shutdown even when idle.

## Future hardware stage - GTX 970

After the GF119/NVD9 baseline is stable, evaluate a GeForce GTX 970.

Current status:

- Maxwell-era GPU.
- Commonly 4 GiB VRAM.
- The existing host has a dead PSU and is not currently under test.
- It is a future cluster node, not a prerequisite for GF119 success.

Test value:

- likely CUDA and Vulkan/OpenCL compatibility;
- substantially more VRAM and compute than GF119;
- modern runtime and quantized-model deployment baseline;
- heterogeneous-node scaling and fallback measurement.

Gate:

- Add the GTX 970 only after the dead PSU is repaired or replaced.
- Inventory its exact PCI ID, VRAM, BIOS, PCIe slot, PSU, cooling, and driver state.
- Establish a CPU and GF119 control before claiming GTX 970 acceleration.
- Benchmark it as a separate architecture before using it to validate GF119 kernels.

## Future hardware stage - newer Intel integrated graphics

A later, lower-priority stage will target Intel HD Graphics on the newer i7 system.

Work:

- Inventory exact CPU, GPU generation, memory configuration, PCIe-independent iGPU mode, driver, and compute APIs.
- Prefer standard OpenCL, SYCL/oneAPI, Vulkan compute, or Mesa GPGPU paths over proprietary assumptions.
- Establish the actual shared-memory bandwidth and allocation behavior.
- Benchmark tiny GEMV, dot-product, classifier, and generate-and-check workloads.
- Compare CPU-only and iGPU operator placement.
- Treat memory bandwidth and shared RAM contention as first-class bottlenecks.

Acceptance gate:

- Hardware compute is confirmed independently of llvmpipe or CPU fallback.
- Correct operator output matches CPU reference output.
- iGPU placement produces a measurable or operationally useful benefit.
- Thermal, memory-pressure, and end-to-end latency are reported.
- The iGPU remains optional; GF119 and GTX 970 cluster nodes are not required to depend on it.

