# Scene commits and replay divergence

[中文](transition-traces.md) · [Workflow](workflow.en.md)

Use only the matching case. These are proposed checks. Record the build, conditions, observation and missing evidence separately.

## Did stale A write before the final B frame?

Record target, sequence, receiver lifetime, completion, commit or rejection, ownership transfer and side effects. Establish queue or latest-wins policy. Recheck ownership at the write site because cancellation can race delivery.

For latest-wins, first finish A before requesting B. Then deliver B before stale A and try duplicate callbacks and re-entry. Flag even transient writes to controls, audio or saves. Release only owned resources with no remaining consumers.

## Is the first frame playable?

Track asset readiness, shader completion, successful linking, first draw with the intended material, input handoff and the first effective action as applicable. Separate cold and warm starts.

Compare a normal load with a delayed material or failed link in isolation. Check success and error records after completion. Judge placeholder readiness against product requirements and verify actual input ownership.

## Identical inputs diverge

Fix the starting snapshot, generator version, random stream state, input order and step size. At first divergence compare real elapsed time, simulation ticks, gameplay time and state.

Inject an extra random call or a background pause separately. After teleport compare authoritative position, prior sample, interpolated output and visual history. Handle discontinuities through supported engine mechanisms before adjusting physics.
