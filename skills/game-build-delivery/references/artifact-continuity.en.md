# Artifact inventory and version continuity

[中文](artifact-continuity.md) · [Workflow](workflow.en.md)

Use only the matching case. These are proposed checks. Record the build, conditions, observation and missing evidence separately.

## An updated entry still ships retired assets

Keep the previous working package. Generate a candidate in a fresh directory. Compare the expected and actual relative paths, types and key hashes recursively. List missing, extra and changed items separately. Launch the same inspected candidate and record its entry point and dependencies.

In a disposable fixture let A contain a retired texture and B replace the entry and omit that texture. Compare an overlay copy with a fresh output. Detect the extra file even if both launch. Preserve original directories and report the difference.

## Only an existing browser session fails after an update

In an authorized update fixture keep an A tab open, stage B, request an unloaded level in A and start B in a new session. Record page version, controlling service worker when applicable, URL, returned asset identity and cache source. Check the agreed continuation or reload behavior.

Serve incompatible B content at an A asset URL in the fixture. Check version pairing and state recovery even after a successful response. Separate stale output from cache skew and handover policy. Preserve rollback assets and avoid global cache clearing.

## The editor shows a texture missing from the build

List original, compressed source, transcoder and runtime companions. Check shipped files, path case, device support and the selected source.

Omit a format in isolation. Accept degradation only with an allowed, working fallback. A default white material remains a missing texture.
