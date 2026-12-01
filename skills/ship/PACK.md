# Ship pack

What the ship step loads on demand, never at startup. `kit <skill>` loads a catalog skill. A campus adds
its deploy and release tools with `[pack.ship]` in its `guardrail.toml`.

```csv
load,when
addy-osmani:git-workflow-and-versioning,"a merge, rebase or tag needs care"
addy-osmani:shipping-and-launch,the push brief prepares a release
addy-osmani:ci-cd-and-automation,the gate or CI fails on push
```
