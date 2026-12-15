# Model and Quantization Strategy

## Primary target: classifier

The first task model should be a binary command-output triage classifier.

Candidate:

- A tiny encoder or embedding-classification model.
- 5–20M parameters initially.
- Sliding windows of 128–512 tokens.
- Binary `error/no-error` with confidence.
- Exact evidence offsets.

False negatives are unacceptable for automatic suppression. Recall-biased calibration should be a required metric.

## Secondary target: constrained generator

The second task model should generate candidates only for domains with verifiers.

Examples:

- Code or patch transformations.
- Shell command fragments.
- Configuration.
- Project DSL.
- Tool calls.

The model does not earn trust by fluent output. The hard gate decides whether an output is accepted.

## Quantization ladder

1. FP32 teacher or local control.
2. FP16/BF16 dense baseline.
3. 4-bit weighted quantization.
4. 2-bit/ternary quantization-aware training.
5. 1-bit/binary only with custom kernels.
6. Vocabulary reduction and embedding sharing.
7. Distillation and pruning.

## Memory planning

For GF119, 512 MiB is the complete VRAM budget. Weight-only size is not enough. Include:

- Weight buffers.
- Activations.
- KV cache.
- Scratch/workspace.
- Quantization tables.
- Driver allocations.
- GPU/CPU synchronization buffers.
- DMA and PCIe staging.

A 100M FP16 model may require roughly 200 MiB for weights alone. A 500M 4-bit model may require roughly 250 MiB for weights, but context and runtime overhead can exceed the remaining budget.

## 1-bit and 2-bit representations

Possible representations:

- Ternary {-1, 0, +1}.
- Binary {-1, +1}.
- Packed binary with XNOR/popcount acceleration.
- Sparse binary or signed ternary.

Binary and ternary models require task-specific training or distillation. Quantization cannot preserve all latent capabilities of a large general model.

## Generate and check

The local model generates candidates; a hard verifier accepts or rejects each candidate. The result is:

```text
accepted_probability = candidate_success_probability per sample
expected_samples = 1 / accepted_probability
```

Optimize for samples-to-pass, median latency, and exact verified correctness, not token quality alone.
