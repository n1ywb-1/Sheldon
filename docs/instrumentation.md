# Instrumentation

## Freeze diagnostics

Capture, after every boot:

- kernel journal
- boot ID and uptime
- CPU package/core temperatures
- fan RPM
- thermal throttle counters
- memory available/free
- load average
- Wi-Fi RX/TX and error/drop counters
- Wi-Fi quality and RSSI
- GPU temperatures and DRM state if available

The existing sampling services write health and kernel logs under `~/.local/share/freeze-diagnostics/`.

## GPU probes

For every GPU:

- PCI vendor/device/subsystem IDs
- revision
- VRAM
- PCIe link speed and width
- kernel/DRM driver
- proprietary or open-source userspace stack
- OpenCL platform and device
- Vulkan device
- CUDA toolkit/runtime
- numerical vector test
- allocation and transfer benchmark

## Benchmark format

Store machine-readable records containing:

- date and git revision
- OS and kernel
- GPU and driver
- model and quantization
- context length
- batch size
- prompt and response
- GPU/CPU operator placement
- tokens generated
- total, prefill, and decode durations
- peak VRAM
- thermal data
- accepted/false-negative results

## Safety

Use explicit temperature, runtime, and failure limits. Never leave an unmonitored stress test running. Record all stops and distinguish stopped-by-safety-limit from a crash.
