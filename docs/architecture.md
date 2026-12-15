# Proposed Architecture

## Layers

1. **Hardware probe**
   - PCI identity
   - driver
   - VRAM
   - PCIe link
   - thermal state
   - numerical capability

2. **Compute backend**
   - CUDA 8/390.x for Fermi when functional
   - legacy OpenCL
   - custom vendor kernels
   - CPU fallback

3. **Tensor runtime**
   - tensor shape, dtype, quantization, storage, offsets
   - allocation ownership
   - CPU/GPU transfer tracking
   - synchronization
   - operator fallback

4. **Task runtime**
   - classifier
   - generator
   - constrained decoder
   - verifier
   - supervisor escalation

5. **Cluster coordinator**
   - node inventory
   - model placement
   - request routing
   - health and thermal reporting
   - graceful degradation

## Hardware tier

1. GF119/NVD9: compatibility and custom-kernel baseline.
2. GTX 970: stronger modern CUDA/classic discrete-GPU stage after PSU repair.
3. Intel integrated graphics: optional final shared-memory compute stage on the newer i7.

## Initial control loop

```text
Input
  -> normalize/tokenize
  -> GPU or CPU operator graph
  -> candidate or classifier result
  -> hard verifier when applicable
  -> supervisor escalation on uncertainty
  -> accepted output
```

## Failure policy

- GPU numerical mismatch: fall back to CPU.
- GPU allocation failure: free operators from VRAM or use CPU fallback.
- Lockup or PCIe instability: stop GPU backend, capture logs, and mark device unsafe.
- Low classifier confidence: preserve evidence and route to supervisor.
- Missing or inaccessible hard gate: do not present a stochastic result as proven.

