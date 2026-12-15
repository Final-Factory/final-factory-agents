---
name: validate-a-vulkan-repro-before-filing-a-driver-bug
description: "Before a raw Vulkan repro goes to a GPU vendor as a driver bug, run it under the Khronos validation layer with sync and best practices on, and destroy every object at exit; on a Windows PC with no Vulkan SDK the Khronos nightly zip works through environment variables."
metadata:
  type: project
---

# Validate a Vulkan repro before filing a driver bug (w9216, 2026-12-14)

w9216 (Intel Arc Vulkan swapchain leak) built a ~500-line raw Vulkan repro (Rust, ash, winit) for Intel's IGCIT tracker (filed as IGCIT#1672). lothsahn asked us to prove it was not our code. The first validation run found a real bug in the repro itself: 421 SYNC-HAZARD-WRITE-AFTER-READ errors a run, because the layout barrier's srcStage was TOP_OF_PIPE while the acquire semaphore was waited at TRANSFER, so the transition was not chained after the acquire. With srcStage TRANSFER the repro ran clean and the leak was unchanged, so the report stood, but a vendor would have bounced it on sight.

**Rule:** a repro we hand a vendor runs clean under VK_LAYER_KHRONOS_validation with Synchronization and Best Practices on, and it destroys every object at exit (device wait idle, then each handle, device, surface, instance) so the object tracker can show nothing is left alive. Say so in the report, with the layer version.

**Getting the layer with no SDK installed** (no registry keys, nothing on C:): download the Khronos nightly `Validation_Layers_Windows_64.zip` (KhronosGroup/Vulkan-ValidationLayers releases) into `$TMPDIR`, unzip, and set:

```
VK_LAYER_PATH=<folder holding VkLayer_khronos_validation.json>
VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation
VK_KHRONOS_VALIDATION_VALIDATE_SYNC=true
VK_KHRONOS_VALIDATION_VALIDATE_BEST_PRACTICES=true
VK_KHRONOS_VALIDATION_REPORT_FLAGS=error,warn,perf,info
VK_KHRONOS_VALIDATION_DEBUG_ACTION=VK_DBG_LAYER_ACTION_LOG_MSG
VK_KHRONOS_VALIDATION_ENABLE_MESSAGE_LIMIT=false
```

The layer's startup banner lists the enabled checks; confirm Synchronization and Best Practices are in it. Also cite what the library does (wgpu 31 unconfigures before configure: the old swapchain is destroyed after vkDeviceWaitIdle and the new one created with oldSwapchain null), and run the same app on another API (D3D12 stayed flat) to separate driver from app.
