# Blog: DataBooth Mojo libs → 1.3 + Mojo Forge

A themed field journal from shipping the DataBooth Mojo library family onto
**Mojo 1.3** and the **Mojo Forge** channel (31 Dec 2026).

Operational checklist (copy-paste recipe): [FORGE_MIGRATION_HANDOFF.md](FORGE_MIGRATION_HANDOFF.md)  
Config notes: [PACKAGING.md](PACKAGING.md)

---

## 1. Outcome

Five libraries are on Forge at **v0.10.0**, each installable with `pixi add`
and a stable Mojo import name.

| Library | Import | Forge | Live consumer |
| --- | --- | --- | --- |
| [mojo-toml](https://prefix.dev/channels/mojo-forge/packages/mojo-toml) | `toml` | yes | yes |
| [mojo-ini](https://prefix.dev/channels/mojo-forge/packages/mojo-ini) | `ini` | yes | yes |
| [mojo-dotenv](https://prefix.dev/channels/mojo-forge/packages/mojo-dotenv) | `dotenv` | yes | yes |
| [mojo-yaml](https://prefix.dev/channels/mojo-forge/packages/mojo-yaml) | `yaml` | yes | yes |
| [mojo-asciichart](https://prefix.dev/channels/mojo-forge/packages/mojo-asciichart) | `asciichart` | yes | yes |
| mojo-benchsuite | — | later | — |

**Policy:** first Forge line for every library is **`0.10.0`** (Mojo `>=1.3.0,<1.4.0`).

Consumer channels (Forge **last**):

```toml
channels = [
  "https://conda.modular.com/max",
  "conda-forge",
  "https://forge.mojolang.org",
]
```

```bash
pixi add mojo-toml   # or mojo-ini / mojo-dotenv / mojo-yaml / mojo-asciichart
```

---

## 2. Why we moved

| From | To |
| --- | --- |
| Mojo **1.0.0** pin | Mojo **1.3.x** band |
| modular-community / hand `recipe.yaml` | **Mojo Forge** + `pixi-build-mojo` |
| Git submodule / copy-paste install | `pixi add mojo-*` |
| Compiler-tied `.mojopkg` habits | **`format = "source"`** (noarch) |

References that shaped the packaging shape: [decimo](https://github.com/forfudan/decimo),
[linamo](https://github.com/mojomath/linamo),
[Forge announcement](https://forum.modular.com/t/new-package-manager-beta-mojo-forge/3805),
[pixi-build-mojo](https://pixi.prefix.dev/latest/build/backends/pixi-build-mojo/).

---

## 3. Naming: two identities, one package

Every DataBooth lib has **two** names. Mixing them up breaks either discovery or imports.

| Layer | Rule | Example |
| --- | --- | --- |
| Conda / Forge / `pixi add` | `mojo-*` brand | `mojo-toml` |
| Mojo import | Keep existing API | `toml` |
| Source tree | `src/<import>/` | `src/toml` |

```toml
[package]
name = "mojo-toml"          # conda

[package.build.config.pkg]
name = "toml"               # import
path = "src/toml"
format = "source"
```

**Why explicit `pkg`?** Auto-discovery only looks for `<root>/<project_name>/` or
`<root>/src/__init__.mojo`. We use `src/<import>/__init__.mojo`. Default name
from `mojo-toml` would be `mojo_toml` and break `from toml import …`.

**Why Forge last in channels?** Forge can host names that collide with unrelated
conda-forge packages; pixi takes the first channel that has the name.

---

## 4. Language: Mojo 1.3 fixes that actually hit

Not every library needed every fix. Pattern by theme:

### Recursive boxing (`alloc`)

Hit **toml** and **yaml** (`TomlValue` / `YamlValue`).

```mojo
from std.memory import alloc, Layout

var allocation = alloc[T](Layout[T](length=1))
allocation.unsafe_ptr().unsafe_write(value^)
return allocation^.unsafe_leak()   # Pointer[T, MutUntrackedOrigin]
```

Transfer is **`allocation^.unsafe_leak()`**, not `.unsafe_leak()^`.

### `ord` may raise

Hit **toml** (lexer/writer). Mark helpers `raises` and propagate
(`hex_to_int`, `escape_string`, `format_string`).

### String prepend aliasing

Hit **asciichart** (`format_float`):

```mojo
# bad in 1.3: result = "-" + result
var with_sign = "-" + result
result = with_sign^
```

### Scope / `var` discipline

- **yaml** debug test: `kind_str` declared inside each `if` branch was invisible after the chain — declare once, assign in branches.
- **yaml** consumer smoke: `parse()` returns `YamlValue`, use `.get("key")`, not `data["key"]`.
- **asciichart** consumer smoke: `List[Float64](1.0, 2.0, …)` is not valid — `append` in a loop.

### Docstrings

- Module summary: capital letter; avoid naive "add a period" edits that smash `"""` closers (**dotenv** `test_phase3plus` lesson).
- Prefer real sections (`Args` / `Returns`) over free-form headers that confuse the doc checker.

### Quiet libs

**ini** and most of **dotenv** upgraded with almost no language drama once the pin moved.

---

## 5. Tooling: Pixi, backend, CI

| Tool | Lesson |
| --- | --- |
| **Pixi ≥ 0.87** | 0.69 cannot resolve `pixi-build-mojo` 0.3.* (`pixi-build-api-version >=7` missing). `brew upgrade pixi`. |
| **pixi-build-mojo `0.3.*`** | Backend from `pixi-build-backends` + conda-forge. |
| **`format = "source"`** | One noarch `.conda` (~10–20 KB) for all platforms / 1.3.x compilers. |
| **`actions/checkout@v5`** | Clears Node 20 deprecation on GHA (Node 24). Applied family-wide. |
| **setup-pixi `v0.11.3`** | `run-install: false` is enough for publish jobs. |
| **Trusted publish** | `permissions: id-token: write` — no API key once the claim is bound. |

Local dry-run that must stay green:

```bash
pixi publish --target-channel file://$PWD/.tmp-forge-channel
# fresh project: file:// + max + conda-forge → import smoke
```

---

## 6. Release ritual (human + agent)

Order that works every time:

1. **PR** with Mojo pin, packaging tables, workflow, tests green.
2. **Merge to `main`** (so `publish-forge.yml` exists on the default branch).
3. **Claim** at https://prefix.dev/channels/mojo-forge/claim

| Field | Value |
| --- | --- |
| Package name | `mojo-EXAMPLE` |
| Owner | `DataBooth` |
| Repository | `mojo-EXAMPLE` |
| Workflow file | `publish-forge.yml` (filename only) |
| Environment | **empty** |

Form defaults (`prefix-dev` / `rattler-build` / `release.yml`) are traps — overwrite them.  
Claiming **before** merge fails with "Workflow file not found in repository".

4. **Tag from `origin/main` only** (hard-reset local main first — **yaml** taught us a divergent local main tags the wrong commit):

```bash
git fetch origin
git checkout main && git reset --hard origin/main
# confirm: version = "0.10.0" and publish-forge.yml present
git tag -a v0.10.0 -m "mojo-EXAMPLE 0.10.0: Mojo 1.3 + Mojo Forge"
git push origin v0.10.0
```

Tag must equal `v` + `workspace.version` or CI stops.

5. **Live consumer** after green CI — not only `file://`. That is the real end-user proof.

---

## 7. Per-library notes (short)

### mojo-toml (pathfinder)

- Heaviest language work: recursive `alloc`, `ord` raises, transfer warnings.
- 167 tests; established the packaging skeleton and hand-off docs.
- CI: [publish run](https://github.com/DataBooth/mojo-toml/actions/runs/52886107369) · PR [#9](https://github.com/DataBooth/mojo-toml/pull/9)

### mojo-ini

- Quiet upgrade; 46 tests. Proved claim-after-merge.
- CI: [publish](https://github.com/DataBooth/mojo-ini/actions/runs/52887962753) · PR [#2](https://github.com/DataBooth/mojo-ini/pull/2)

### mojo-dotenv

- 49 tests; mechanical pin + packaging.
- Regression: mangled module docstring in `test_phase3plus` — fixed in [#5](https://github.com/DataBooth/mojo-dotenv/pull/5).
- CI: [publish](https://github.com/DataBooth/mojo-dotenv/actions/runs/52889026355) · PR [#4](https://github.com/DataBooth/mojo-dotenv/pull/4)

### mojo-yaml

- Same boxing pattern as toml; fixed `kind_str` scope and `.get()` smoke API.
- Bad first tag on divergent local main — deleted and retagged `origin/main`.
- CI: [publish](https://github.com/DataBooth/mojo-yaml/actions/runs/52892486970) · PR [#7](https://github.com/DataBooth/mojo-yaml/pull/7)

### mojo-asciichart

- String aliasing in `format_float`; restore `asciichartpy` for interop tests; List built with `append` in smokes.
- CI: [publish](https://github.com/DataBooth/mojo-asciichart/actions/runs/52893274567) · PR [#2](https://github.com/DataBooth/mojo-asciichart/pull/2)
- Live: `mojo-asciichart 0.10.0` from Forge + `plot` smoke OK.

### mojo-benchsuite

Deferred on purpose (heavier / different product shape). Reuse the same themes when ready.

---

## 8. Anti-patterns (wall of shame, useful)

1. Claim workflow before it exists on `main`.
2. Tag whatever local `main` is without `reset --hard origin/main`.
3. Trust only `file://` publish — always live-install once.
4. Leave Environment = `release` on the claim form.
5. Assume `List[T](a, b, c)` or `dict[key]` APIs from muscle memory.
6. Pixi 0.69 + modern `pixi-build-mojo`.
7. "Quick" docstring punctuation edits.
8. Dropping test-only Python deps (`asciichartpy`) because the runtime package does not need them.

---

## 9. What we kept vs dropped

| Kept | Primary now |
| --- | --- |
| `packaging/recipe.yaml` (optional dual path) | Forge `[package]` tables |
| Dev tasks (`test-all`, examples) | + `publish-local`, `publish-forge.yml` |
| Australian English docs | unchanged |
| Feature branch → PR → main | + claim → tag → live smoke |

---

## 10. Timeline (compressed)

All on **2026-12-31**, one library at a time, confirm before the next:

1. **toml** — invent the pattern, ship Forge
2. **ini** — replicate, learn claim order
3. **dotenv** — replicate, learn docstring footgun + checkout@v5
4. **yaml** — boxing again, tag discipline
5. **asciichart** — aliasing + interop dep + List smoke
6. Blog refactored into themes (this file)

---



---

## 12. Bonus: Marimo live showcase

A companion Marimo notebook runs **real Mojo** against the five Forge packages
and shows source beside stdout:

```bash
cd docs/forge_showcase
pixi install
pixi run notebook
```

See [docs/forge_showcase/README.md](forge_showcase/README.md) (PR alongside this blog).

## 11. Status

**Family migration (planned set): complete.**  
Benchsuite remains optional follow-on.  
Hand-off for the next agent or human: start at [FORGE_MIGRATION_HANDOFF.md](FORGE_MIGRATION_HANDOFF.md); treat this blog as the *why* and the scars.
