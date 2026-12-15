# Software Experiments

## Experiment S0 - CPU control

Run a 0.5B model and command classifier with fixed prompts. Record:

- load and decode tokens/s
- total response time
- temperature
- memory
- exact output

## Experiment S1 - CUDA and proprietary driver

Research and test NVIDIA 390.157 plus CUDA 8 only in a reversible environment.

Pass criteria:

- NVS 4200M is visible by CUDA
- vector and dot-product kernels return exact correct results
- kernel repeats without PCIe or Nouveau interference
- VRAM allocation stays within 512 MiB

## Experiment S2 - Proprietary OpenCL

Test a legacy OpenCL runtime and kernels.

Pass criteria:

- named hardware device rather than CPU fallback
- OpenCL C compiler and kernel execution
- exact numerical reference comparison
- allocation and transfer logs

## Experiment S3 - Nouveau/OpenCL

Test available Nouveau/OpenCL/Clover/Rusticl support before custom kernel work.

Pass criteria:

- hardware device exposure
- working kernel launch
- measurable throughput
- repeatable numerical correctness

## Experiment S4 - Tiny classifier

Train or distill a tiny binary classifier on labeled command output.

Pass criteria:

- false-negative target is met
- uncertain output escalates
- streaming and ANSI-truncated chunks work
- CPU and GPU configurations agree

## Experiment S5 - Tiny generate-and-check

Use one constrained domain with a deterministic verifier.

Pass criteria:

- candidate grammar works
- hard gate rejects invalid output
- samples-to-pass and end-to-end latency are measured
- repeated runs are reproducible
