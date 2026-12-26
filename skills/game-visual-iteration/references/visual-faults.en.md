# Visual faults and asset comparisons

[中文](visual-faults.md) · [Workflow](workflow.en.md)

Use only the matching case. These are proposed checks. Record the build, conditions, observation and missing evidence separately.

## Wrong pick or bad readback?

For a borderless canvas filled by the default WebGL target, normalize against the content box. Reject coordinates outside `[0,1)` before mapping to `floor(u*W), H-1-floor(v*H)` with actual buffer dimensions. Rescale internally and check the same patch and viewport. Remap letterboxing, transforms and custom targets separately.

Reject a point just outside the right edge. If object IDs are correct but rows skew, test a narrow padded image. Copy useful bytes at the actual stride and check channels and orientation. Measure performance separately from readback.

## Color, transparency and material fallback

Trace texture role, decode, working space, postprocessing and output conversion. Compare midgray factors with equivalently encoded textures, then change only postprocessing. Per primitive check default, complete variant, partial variant and reset. Define silhouette and light boundaries for stylized transfer.

Deliberately mislabel a data texture and find the earliest divergence. Verify each unmapped primitive against its own baseline. For fringes check sampling and mip levels, straight or premultiplied alpha, mask threshold, scene blending and page composition on light and dark backgrounds.

## Mirrors disappear or offscreen actions stop

Compare world transforms, winding, culling, normals and tangents before and after mirroring. Toggle at runtime against a fresh instance to expose stale caches. Trace skinned bounds at camera edges, offscreen and on return. Track pose, root displacement and gameplay events separately.

Interrupt a transition and compare event order, planted foot world positions and root motion applications. Matching end poses can hide sliding. After teleport isolate interpolation, motion vectors and temporal accumulation frame by frame before disabling any effect globally.

## Environment seams and generated assets

Follow one asset through high/low silhouettes, baked normals, PBR channels, export and import. Insert a scatter point and compare retained objects by stable ID. Change GLB geometry and texture compression separately. Check module geometry, lightmaps and probes, then terrain landmarks and foliage clearance.

Recheck seams unlit and walk the collision route independently. Distant visual experiments establish appearance only. Keep the same camera route across quality tiers and distinguish pixel provenance from frame duration.

## Effects obscure cues or footage appears to pass

Compare essential feedback alone and with decoration. Trigger and recycle instances repeatedly to expose leftovers. Verify gameplay state before screenshots. Map source input, source frame, sample time, edit frame and player overlays. Report gaps, duplicates and unobserved intervals.

Use a stable loading screen as a wrong capture or shift one input track by a frame. Identify the first mismatch despite stable pixels or equal counts. Edited footage alone cannot establish input latency.
