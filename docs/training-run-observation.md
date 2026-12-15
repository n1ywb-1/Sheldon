# Backup Laptop Training-Run Observation

## Observation

On 2026-12-14, the backup Latitude E6420 completed a real Ollama training run
without an observed hard lock.

This is a positive first data point:

- it is only one completed run;
- it does not establish thermal safety;
- it does not diagnose or dismiss Wi-Fi;
- it does not establish RAM or storage reliability;
- it does not replace Dell ePSA or memtest86+;
- a later freeze would still be a critical evidence event.

No conclusion about a thermal, Wi-Fi, GPU, RAM, or software root cause should
be drawn from this observation alone.

## Evidence ledger requirements

The next real training runs should record:

- start and end UTC timestamps;
- training or generation workload;
- model and configuration;
- dataset slice or prompt source;
- batch, sequence, and thread settings;
- CPU package/core temperatures;
- fan RPM;
- thermal-throttle counters;
- memory available and swap use;
- GPU state and PCIe state;
- Wi-Fi link, RX/TX, errors, and dropped counters;
- process exit status;
- kernel and previous-boot journal tails.

The ledger belongs to the Sheldon hardware project. It must not be copied into
the UCBLogo shellback plans or host harness as a hardware diagnosis.

## Stability gate

Promote the backup laptop only after:

- repeated real training runs meet a human-defined crash-free threshold;
- each run has complete telemetry;
- no lock occurs under the matched workload;
- unresolved lock evidence is reproduced or bounded.

The stability gate should be reported as a count of completed runs and wall time
before a lock, not as a claim that the hardware is proven stable.
