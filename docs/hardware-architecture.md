# GF119/NVD9 Hardware Architecture Reference

This document is a source hierarchy and applicability guide for the GF119M
NVS 4200M. It does not claim that GF100-wide or GF104-wide facts apply to
GF119 unless the local Nouveau dispatch or an NVD9-specific implementation
establishes the relationship.

## Identity

The target is:

- PCI vendor/device `10de:1056`
- subsystem `1028:1493`
- chip family GF119
- Nouveau/NVD9 chipset
- compute capability 2.1
- 512 MiB DDR3
- PCIe 16-lane maximum, currently negotiated at Gen1 x16

NVD9 should be read as Nouveau's driver/family name, not as a promise that
the full GF100 architecture map is present.

## Authoritative NVIDIA and public sources

Primary sources:

- NVIDIA Fermi compute architecture whitepaper
- NVIDIA GF100 graphics architecture whitepaper
- CUDA C programming guide for compute capability 2.x
- NVIDIA open-gpu-doc:
  - compute class `cl90c0.h`
  - compute class `cl91c0.h`
  - 3D classes
  - host and DMA-copy classes
  - BIOS Information Table
  - DCB 4.x
  - memory clock table
  - shader program header

The open-gpu-doc files describe object classes and command methods. They are
not complete GF119 BAR0 register maps.

NVIDIA publishes no complete standalone GF119 MMIO PRM in the public register
manual inventory found so far. Fermi GPU behavior must therefore be split
between public architecture/class information and reverse-engineered
implementations.

## Reverse-engineered implementation

### Nouveau/NVK/Nouveau kernel

Nouveau's NVD9 dispatch is decisive for identifying which GF family
implementation the kernel uses. The GF119 device table combines GF119,
GF100, GF106, GF100-MMU, GF119-PMU, GF119-GR, GF119-DMA, GF119-clock,
GF119-thermal and GF119-context implementations.

This proves implementation reuse, not register identity. Each register or
engine must be checked against GF119-specific source or a real probe.

GF119-specific local source coverage includes:

- graphics engine `gf119.c`
- graphics context `ctxgf119.c`
- DMA and user DMA
- PMU
- clock and thermal support
- GPIO/I2C
- bus/disp support

The GF119 copy-engine issue should be separated from graphics compute:

- the kernel can initialize a GF119 graphics context;
- the kernel reports a copy-engine channel creation failure;
- the fallback is M2MF buffer copies;
- this is relevant to transfer throughput but does not invalidate GLES
  compute dispatch.

### Envytools/rnndb

Envytools/rnndb provides the best open register-oriented reference:

- GF100 VM/PTE/PDE layouts
- PFIFO and channel/fault state
- PCOPY/copy-engine layout
- GF100 shader/compute methods
- GPU clock and power references
- Fermi graphics and memory-controller material

The database is incomplete. Clock, VM, and architecture notes contain
TODO items or measured guesses. Register presence and width must be validated
against GF119 behavior.

### MMU and addressing

The Fermi-style GPU MMU maps GPU virtual addresses through PDE/PTE structures.
GF100-family small and large page layouts are implemented in Nouveau.

Important future measurements:

- GPU virtual address range.
- small and large page size.
- PTE target and storage type bits.
- page-table location and permissions.
- BAR/VRAM/GART mapping.
- DMA and IOMMU behavior.
- VM faults and channel state.

Do not infer the GF119 MMU is identical to GF100.

### FIFO, DMA and copy engine

Relevant engines:

- PFIFO/channel management.
- DMA push buffers.
- PGRAPH/GR graphics engine.
- copy engine/PCOPY/M2MF fallback.
- MMU fault reporting.
- CE synchronization and fences.

The kernel reports only GF119 CE channel initialization failure. This is
potential evidence for an unavailable/unsupported copy engine path, not
proof that all compute or DMA is broken.

### Graphics and compute

GF100-family public architecture provides the SM, warp, CTA, shared-memory,
cache, scheduler, and instruction concepts.

GF119 is Fermi:

- compute capability 2.1;
- SM design is GF100/GF104-family Fermi, not modern Hopper or Ampere;
- CUDA 8 is the last toolkit path for SM 2.x support;
- CUDA 9 removed Fermi toolkit support;
- proprietary 390.157 is the relevant legacy NVIDIA branch;
- modern Mesa NVK is not a supported GF119 compute route;
- EGL/GLES on Nouveau is currently a successful hardware compute bridge.

## BIOS and firmware

Available public sources include:

- BIOS Information Table.
- DCB 4.x.
- memory-clock tables.
- DCB output, memory, fan, and power-table material.

The actual Dell ROM must be inventoried before applying these formats.

Safe facts:

- the GPU ROM is 512 KiB;
- the local BIOS reports Dell/NVS 4200M;
- Nouveau detects BIOS version `75.19.6a.01.01`;
- the ROM has not been dumped or written.

Unsafe steps:

- writing to the ROM selector.
- extracting via a vendor utility that writes PRAMIN.
- changing BIOS tables or firmware.
- scanning unknown BAR0 registers.
- resetting or overclocking clocks.

## Clock and thermal details

Nouveau has GF100-family clock logic and GF119 thermal/PMU implementations.
The exact clock reference and PLL state must remain hardware-specific.

The sysfs hwmon exposes:

- GPU core voltage range;
- temperature max/critical/emergency thresholds;
- fan/PWM-related attributes.

Temperatures were not exposed by the local NVD9 hwmon in the baseline pass,
so they should not be assumed absent.

## Source hierarchy

Use sources in this order:

1. GF119-specific Nouveau implementation.
2. GF119-specific NVIDIA public class/BIOS data.
3. GF100/GF104 Fermi architecture whitepapers and public CUDA classes.
4. Envytools/rnndb GF100-family register maps.
5. Third-party hardware probes and matching-architecture measurements.

A GF100 fact is valid for GF119 only if one of these is true:

- NVD9 dispatch explicitly shares the implementation;
- the register group is marked GF119-specific;
- an NVD9 probe confirms behavior;
- a matching GF119 binary/source implementation establishes compatibility.

## Reference links

Public or archived architecture and implementation sources:

- NVIDIA Fermi compute architecture whitepaper:
  https://www.nvidia.com/content/PDF/fermi_white_papers/NVIDIA_Fermi_Compute_Architecture_Whitepaper.pdf
- GF100 graphics architecture whitepaper:
  https://update.vgamuseum.info/images/doc/nvidia/gf100_whitepaper.pdf
- NVIDIA open-gpu-doc:
  https://github.com/NVIDIA/open-gpu-doc
- Nouveau Linux kernel implementation:
  https://github.com/torvalds/linux/tree/master/drivers/gpu/drm/nouveau
- Envytools register database:
  https://github.com/envytools/envytools
- Envytools `rnndb`:
  https://github.com/envytools/envytools/tree/master/rnndb
- Nouveau GF119 graphics engine:
  https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/nouveau/nvkm/engine/gr/gf119.c
- Nouveau GF119 graphics context:
  https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/nouveau/nvkm/engine/gr/ctxgf119.c
- Nouveau GF119 PMU:
  https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/nouveau/nvkm/subdev/pmu/gf119.c
- Nouveau GF119 thermal:
  https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/nouveau/nvkm/subdev/therm/gf119.c
- Nouveau GF119 FIFO/graphics dispatch:
  https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/nouveau/nvkm/engine/device/base.c
- NVIDIA 390.157 supported GF119 chips:
  https://download.nvidia.com/XFree86/Linux-x86_64/390.157/README/supportedchips.html
- NVIDIA legacy GPU support policy:
  https://nvidia.custhelp.com/app/answers/detail/a_id/3142/
- CUDA 8 toolkit release notes:
  https://docs.nvidia.com/cuda/archive/8.0/cuda-toolkit-release-notes/
- CUDA 9 toolkit release notes:
  https://docs.nvidia.com/cuda/archive/9.0/cuda-toolkit-release-notes/

## Safe first probe set

Read-only/non-destructive:

1. PCI identity and subsystem IDs.
2. BAR addresses and sizes.
3. PCIe negotiated speed and width.
4. runtime power state.
5. DRM/Nouveau device state.
6. EGL/OpenGL renderer and extensions.
7. hwmon voltage/temperature attributes.
8. kernel logs and existing driver error state.
9. PCIe interrupt count.

Stop before:

- BAR mappings with a writable userspace handle;
- ROM selection or ROM reads;
- unknown register writes;
- reset and clock changes;
- PMU/PLL writes;
- firmware loading;
- proprietary driver installation on the live host.
