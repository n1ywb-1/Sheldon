# Sheldon

Sheldon is a research project for making useful AI inference and training run on discarded or legacy GPUs.

The first target is a Dell Latitude E6420 with an NVIDIA GF119M (NVS 4200M), 512 MiB of VRAM, and a 2nd-generation Intel Core i7 CPU. The project is not limited to Ollama or one card: its long-term goal is a collection of small, independently verifiable operators and models that can run across heterogeneous old hardware.

## Mission

Build a hardware-aware stack that turns inexpensive or discarded GPUs into useful local AI systems.

Priority outcomes:

1. Correct, hardware-backed compute kernels on Fermi-era GPUs.
2. Tiny generate-and-check models for constrained tasks.
3. Binary command-output triage models that reduce tool noise.
4. Reproducible model, driver, VRAM, PCIe, thermal, and latency benchmarks.
5. A cluster capable of useful inference and office heat rather than bulk cloud-style chat.

## Current hypotheses

- A proprietary NVIDIA 390.x/CUDA 8/OpenCL route may support GF119 compute.
- Nouveau may support basic graphics but does not currently expose useful compute for this project.
- NVK and stock modern llama.cpp Vulkan paths do not establish Fermi support.
- 1-bit and 2-bit weights are plausible for narrow generate-and-check specialists, not as universal 8B-model replacements.
- A tiny encoder classifier may be more immediately useful than a tiny generator.
- System RAM and PCIe can supplement, but not replace, GPU VRAM.

## Repository map

- `ROADMAP.md` - scoped phases, gates, and work products.
- `docs/architecture.md` - proposed runtime and cluster architecture.
- `docs/model-strategy.md` - model, quantization, training, and evaluation strategy.
- `docs/instrumentation.md` - thermal, kernel, GPU, and benchmark telemetry.
- `hardware/latitudes.md` - Dell Latitude E6420 inventory and hardware findings.
- `software/experiments.md` - reproducible driver and compute experiments.
- `benchmarks/` - benchmark scripts and machine-readable results.
- `scripts/` - small, reviewed utility scripts.

## Hard constraints

- Never claim GPU acceleration until a numerical kernel executes on the target GPU.
- Never silently suppress uncertain classifier decisions.
- Preserve CPU fallback for every operator.
- No firmware, BIOS, overclock, or global driver changes before a reversible baseline is established.
- Record thermal conditions and stop unsafe stress tests.
- Keep experimental software isolated until it passes basic correctness and stability gates.

## Initial hardware

- CPU: Intel Core i7-2640M
- RAM: 16 GiB
- Storage: SATA SSD
- GPU: NVIDIA NVS 4200M GF119M
- GPU VRAM: 512 MiB
- Wi-Fi: Intel Centrino Advanced-N 6250, iwlwifi/iwldvm
- OS: Linux Mint 22.3, Linux 7.0 kernel

## Project workflow

1. Characterize and reproduce.
2. Prove one correct GPU operation.
3. Grow operators and compare CPU/GPU execution.
4. Train or distill one tiny useful model.
5. Integrate generate-and-check or classifier behavior.
6. Add heterogeneous old GPUs only after a single-node runtime is stable.

