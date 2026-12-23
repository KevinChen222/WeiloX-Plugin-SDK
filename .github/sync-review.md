Review the upstream commit in sdk-manifest.json and inspect the generated diff. The SDK reads upstream Git objects without executing them during synchronization.

- [ ] List added, deprecated, removed or changed fields. Check parser, sandbox, ADB and test protocol changes against the source commit.
- [ ] Review each affected template and migration path. Update compatibility.json, topic versions, source notices, changelog and SDK version before release. Reset unsupported evidence.
- [ ] Review the upstream build code, then run the validation workflow on this branch. Check every matrix result and artifact hash.
- [ ] Attach separate authorized device evidence before claiming support. Keep the last known good release if any required check fails.
