# Blog: mojo-toml → Mojo 1.3 and Mojo Forge

Running notes while upgrading `DataBooth/mojo-toml` from Mojo 1.0 / modular-community packaging to Mojo 1.3 and the Mojo Forge channel. Written so the same path can be repeated for `mojo-ini`, `mojo-yaml`, `mojo-dotenv`, `mojo-asciichart`, and `mojo-benchsuite`.

## 2026-12-31 — Day 0: baseline and naming

### Where we started

- Branch: `upgrade/mojo-1.3-and-forge` from `origin/main` (`eaf9759`, Mojo 1.0 baseline).
- Package version on main: **0.9.1**, Mojo pin `==1.0.0`.
- Layout already ideal for a library: `src/toml/__init__.mojo` (+ lexer/parser/writer).
- Dev workflow: `pixi run test-all` → 16 suites, all green on Mojo 1.0.0.
- Known noise on 1.0: deprecation warning on `alloc[TomlValue](1)` in `parser.mojo` (prefer Layout-based alloc / `unsafe_alloc`).

### Naming decision (conda vs import)

| Layer | Name | Rationale |
| --- | --- | --- |
| Forge / conda / `pixi add` | **`mojo-toml`** | Matches repo and DataBooth `mojo-*` family; avoids bare `toml` clashing with Python ecosystem names on mixed channels |
| Mojo import | **`toml`** | Existing public API (`from toml import parse, to_toml`) must not break |
| Built package path | `src/toml` | Explicit `[package.build.config.pkg]` |

**Gotcha:** if you only set `[package] name = "mojo-toml"` and let auto-derive pick the Mojo package name, you likely get import `mojo_toml`. Always set:

```toml
[package.build.config.pkg]
name = "toml"
path = "src/toml"
format = "source"
```

`format = "source"` (pattern from decimo/linamo): ship source instead of a precompiled `.mojoc`, so one noarch-style artefact works across platforms and every compiler in the 1.3.x band. Precompiled artefacts are tied to the exact compiler that built them.

### Channel order

```toml
channels = [
  "https://conda.modular.com/max",
  "conda-forge",
  "https://forge.mojolang.org",  # last on purpose
]
```

Forge last: it can host names that collide with unrelated conda-forge packages; pixi resolves from the first channel that has the name.

### Reference packages that already forged successfully

- [decimo](https://github.com/forfudan/decimo) — `pixi-build-mojo` `0.3.*`, source pkg, `mojo-compiler >=1.3,<1.4`, trusted-publish workflow.
- [linamo](https://github.com/mojomath/linamo) — same pattern; `src/linamo` + explicit pkg path/name.
- Official announcement: [Mojo Forge beta](https://forum.modular.com/t/new-package-manager-beta-mojo-forge/3805) (23 Dec 2026).
- Backend docs: [pixi-build-mojo](https://pixi.prefix.dev/latest/build/backends/pixi-build-mojo/).

### Auto-discovery caveat for our layout

Backend searches for `__init__.mojo` in:

1. `<project_root>/<project_name>/` → would be `mojo-toml/` (we do not have this)
2. `<project_root>/src/` → wants `src/__init__.mojo` (we have `src/toml/__init__.mojo`)

So **explicit `pkg.path` / `pkg.name` is mandatory** for mojo-toml. Same will apply to other DataBooth libs that use `src/<import_name>/`.

### Next

1. Bump workspace to Mojo `>=1.3.0,<1.4.0` and install.
2. Fix compile/test breaks (alloc deprecation first).
3. Local `pixi publish` to a `file://` channel and consumer smoke test.
4. Add publish workflow (do not tag until Forge name is claimed).

## 2026-12-31 — Day 0 continued: config land

- Target library version for this work: **0.10.0** (Mojo 1.3 + Forge packaging).
- Human still needs to claim `mojo-toml` at https://prefix.dev/channels/mojo-forge/claim before a real publish.
- Publish workflow will mirror decimo’s trusted-publishing flow (no API key; `id-token: write`), not the minimal three-liner from the announcement alone — the local `file://` build + clean consumer project test is worth keeping.

## 2026-12-31 — Day 0 evening: Mojo 1.3 green + local Forge package

### Language fixes that actually bit us

1. **`alloc[TomlValue](1)` → Layout / Allocation / leak**
   ```mojo
   var allocation = alloc[TomlValue](Layout[TomlValue](length=1))
   allocation.unsafe_ptr().unsafe_write(value^)
   return allocation^.unsafe_leak()
   ```
   `unsafe_leak()` returns `Pointer[T, MutUntrackedOrigin]` — matches our existing boxed recursive storage. Transfer must be `allocation^.unsafe_leak()`, not `.unsafe_leak()^`.
2. **`ord` is raising** — `hex_to_int`, `escape_string`, `format_string` marked `raises`.
3. **Borrowed-arg `^` warnings** — removed transfers into non-`var` Dict parameters.
4. Module docstring must start with a capital letter under the no-warnings policy.

### Test result

- `pixi run test-all` → **167 passed**, 0 failed on Mojo 1.3.0 (`421b1046`).
- `mojo precompile src/toml` succeeds (prefer over deprecated `mojo package`).

### Packaging gotcha: Pixi version

- Pixi **0.69** cannot initialise `pixi-build-mojo` 0.3.* (`pixi-build-api-version >=7,<8` missing).
- Homebrew: `brew upgrade pixi` → **0.87.0** fixed it. Documented in PACKAGING.md.

### Local publish proof

```text
pixi publish --target-channel file://.tmp-forge-channel
# -> mojo-toml-0.10.0-h4616a5c_0.conda (noarch)

# clean consumer:
from toml import parse, to_toml
# prints: mojo-toml / 0.10.0 and round-tripped TOML
```

Naming confirmed in the wild: conda package `mojo-toml`, import `toml`.

### Then blocked on human (resolved below)

1. Claim `mojo-toml` on Forge and bind `DataBooth/mojo-toml` + `publish-forge.yml`.
2. Merge branch / PR.
3. Tag `v0.10.0` (must match `workspace.version`) to trigger real publish.

Do **not** push the tag before the claim.

## 2026-12-31 — Ship it: claim, merge, tag, live on Forge

### Forge claim UI (step-by-step that worked)

1. Open https://prefix.dev/channels/mojo-forge/claim (signed in).
2. **Claim a name** once: package name `mojo-toml`.
3. **Connect a workflow** (form defaults to `prefix-dev` / `rattler-build` / `release.yml` — **overwrite**):

| Field | Value |
| --- | --- |
| Owner | `DataBooth` |
| Repository | `mojo-toml` |
| Workflow file | `publish-forge.yml` (filename only, not path) |
| Environment | leave **empty** (Any environment) |

4. **Connect workflow**. Result under “Your package claims”:
   - `mojo-toml` · 1 workflow · Claimed Dec 31, 2026
   - `DataBooth / mojo-toml` · `publish-forge.yml` · Any environment · Repository ID pinned

Re-opening the claim page with the same name is fine: “You already hold this name. Claiming it again connects another workflow.”

### PR and release

- PR: https://github.com/DataBooth/mojo-toml/pull/9 — merged to `main`.
- Annotated tag on `main`:
  ```bash
  git checkout main && git pull origin main
  git tag -a v0.10.0 -m "mojo-toml 0.10.0: Mojo 1.3 + Mojo Forge"
  git push origin v0.10.0
  ```
- Tag **must** equal `v` + `workspace.version` in `pixi.toml` (workflow fails otherwise).

### CI result

- Workflow run: https://github.com/DataBooth/mojo-toml/actions/runs/52886107369
- Job **Build, test and publish**: success
  - Clean consumer build/test from `file://` channel
  - `pixi publish --target-channel https://prefix.dev/mojo-forge --generate-attestation`
- Harmless warning: `actions/checkout@v4` Node 20 deprecation (can bump later).

### Live package

- Page: https://prefix.dev/channels/mojo-forge/packages/mojo-toml
- Version **v0.10.0**, platform **noarch**, artefact `mojo-toml-0.10.0-h4616a5c_0.conda` (~20 KB)
- Description, license Apache-2.0, homepage/repo links all present

Consumer install (Forge last, or `--prepend` as the site suggests):

```toml
[workspace]
channels = [
  "https://conda.modular.com/max",
  "conda-forge",
  "https://forge.mojolang.org",
]
```

```bash
pixi add mojo-toml
# from toml import parse, to_toml
```

### What to copy for the next five libraries

Full checklist lives in [PACKAGING.md](PACKAGING.md). Short version:

1. Mojo `>=1.3.0,<1.4.0` + Pixi ≥ 0.87 (build-api v7).
2. Explicit `[package.build.config.pkg]` with import name + `src/<import>/` + `format = "source"`.
3. Conda name `mojo-*`; keep import name stable.
4. Claim name → connect `Owner` / `Repository` / `publish-forge.yml` → empty environment.
5. `pixi run publish-local` green → PR → tag `vX.Y.Z` matching `workspace.version`.

### Open follow-ups (optional polish, not blockers)

- Bump `actions/checkout` when convenient (Node 20 warning).
- Dual-publish to modular-community only if still needed; Forge is primary now.

**Status (mojo-toml): complete — v0.10.0 on Mojo Forge.**

---

## 2026-12-31 — Rolling the pattern to sibling libraries

**Policy:** every DataBooth Mojo lib’s **first Forge release is `0.10.0`** (same Mojo 1.3 line as mojo-toml).  
**Hand-off doc:** [FORGE_MIGRATION_HANDOFF.md](FORGE_MIGRATION_HANDOFF.md).

### Scoreboard

| Library | Mojo 1.3 | Forge claim | Tag `v0.10.0` | Live on Forge | Live consumer test |
| --- | --- | --- | --- | --- | --- |
| mojo-toml | done | done | done | [yes](https://prefix.dev/channels/mojo-forge/packages/mojo-toml) | yes |
| mojo-ini | done | done | done | [yes](https://prefix.dev/channels/mojo-forge/packages/mojo-ini) | yes |
| mojo-dotenv | done | done | done | [yes](https://prefix.dev/channels/mojo-forge/packages/mojo-dotenv) | yes |
| mojo-yaml | in progress | — | — | — | — |
| mojo-asciichart | queued | — | — | — | — |
| mojo-benchsuite | later | — | — | — | — |

### mojo-ini (second ship)

- Branch `upgrade/mojo-1.3-and-forge`; 46 tests green on Mojo 1.3 with almost no language fixes (no recursive `alloc` / `ord` pain).
- Conda name `mojo-ini`, import `ini`, `src/ini`, `format = source`, version **0.10.0**.
- **Claim gotcha:** prefix.dev checks the workflow on the **default branch**. Claiming before merge failed with “Workflow file not found in repository”. Order that works: **merge PR → claim → tag**.
- PR: https://github.com/DataBooth/mojo-ini/pull/2 (merged).
- CI publish: https://github.com/DataBooth/mojo-ini/actions/runs/52887962753 (success).
- Live install: `mojo-ini 0.10.0` from `forge.mojolang.org`, `from ini import parse, to_ini` OK.

### mojo-dotenv (third ship)

- Baseline: Mojo 1.0.0, **49 tests / 11 suites** green; upgrade largely mechanical.
- Conda `mojo-dotenv`, import `dotenv`, `src/dotenv`, source format, version **0.10.0**.
- PR: https://github.com/DataBooth/mojo-dotenv/pull/4 (merged); claim after merge.
- CI publish: https://github.com/DataBooth/mojo-dotenv/actions/runs/52889026355 (success).
- Live install: `mojo-dotenv 0.10.0` from Forge; `dotenv_values` + `${VAR}` expansion OK.
- Follow-up: https://github.com/DataBooth/mojo-dotenv/pull/5 restored mangled `test_phase3plus` docstring and bumped `actions/checkout@v5` (merged).

### mojo-yaml (fourth — in progress)

- Baseline on `origin/main`: Mojo 1.0, **15 test suites** green (with `alloc` deprecation on `YamlValue`).
- Branch `upgrade/mojo-1.3-and-forge`: Mojo 1.3 pin, Forge package tables, Layout/`unsafe_leak` boxing (same pattern as mojo-toml).
- Working tree mid-flight: packaging files present; need green full suite on 1.3, local publish, PR, claim, tag.

### CI hygiene (Node 20 deprecation)

- Bumped `actions/checkout` **v4 → v5** on mojo-toml (#12), mojo-ini (#3), mojo-dotenv (#5) — merged.
- New Forge workflows use `@v5` from the start (yaml/asciichart too when they land).

### Process refinements from round two

1. First Forge version is always **0.10.0** across the family.
2. Merge packaging PR **before** connecting the Forge workflow file.
3. Clear Environment on the claim form (leave blank).
4. Always run a **live** Forge consumer after the tag, not only `file://`.
5. Prefer `actions/checkout@v5+` (Node 24) to avoid GHA Node 20 deprecation noise.
6. Do not “fix” docstring punctuation with naive string edits — easy to break `"""` closers (dotenv phase3plus lesson).
