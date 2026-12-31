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

### Still blocked on human

1. Claim `mojo-toml` on Forge and bind `DataBooth/mojo-toml` + `publish-forge.yml`.
2. Merge branch / PR.
3. Tag `v0.10.0` (must match `workspace.version`) to trigger real publish.

Do **not** push the tag before the claim.
