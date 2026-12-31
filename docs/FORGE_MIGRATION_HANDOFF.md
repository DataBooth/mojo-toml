# Hand-off: Mojo 1.3 + Mojo Forge packaging

**Reference implementation:** `DataBooth/mojo-toml` **v0.10.0**  
**Live package:** https://prefix.dev/channels/mojo-forge/packages/mojo-toml  
**Status:** Complete for the planned set (toml, ini, dotenv, yaml, asciichart) — each at v0.10.0 on Forge with live consumer checks (31 Dec 2026). Benchsuite deferred.

Use this document to migrate the remaining DataBooth Mojo libraries with minimal re-discovery:

| Library | Suggested conda name | Typical import / path |
| --- | --- | --- |
| mojo-ini | `mojo-ini` | `ini` ← `src/ini` (confirm in repo) |
| mojo-yaml | `mojo-yaml` | `yaml` ← `src/yaml` |
| mojo-dotenv | `mojo-dotenv` | `dotenv` ← `src/dotenv` |
| mojo-asciichart | `mojo-asciichart` | confirm import dir |
| mojo-benchsuite | `mojo-benchsuite` | confirm import dir |

Deeper day-by-day notes: [BLOG_MOJO_1_3_FORGE.md](BLOG_MOJO_1_3_FORGE.md).  
Config snippets also in [PACKAGING.md](PACKAGING.md).

---

## 1. What we shipped (mojo-toml)

| Item | Result |
| --- | --- |
| Mojo | `>=1.3.0,<1.4.0` (tested on 1.3.0) |
| Library version | **0.10.0** |
| Tests | 16 suites / **167** green |
| Conda / Forge name | **`mojo-toml`** |
| Mojo import | **`toml`** (`from toml import parse, to_toml`) |
| Package format | **source** → noarch `.conda` (~20 KB) |
| CI publish | Tag `v0.10.0` → workflow success |
| Live install | Clean project: Forge channel + `pixi add mojo-toml` + parse/round-trip OK |

Primary distribution is **Mojo Forge**. Legacy `packaging/recipe.yaml` (modular-community) is secondary.

---

## 2. Naming rules (do not skip)

| Layer | Rule | mojo-toml example |
| --- | --- | --- |
| GitHub repo / brand | `mojo-*` | `mojo-toml` |
| Conda / `pixi add` | Same as brand | `mojo-toml` |
| Mojo import | Keep existing public API | `toml` |
| Source tree | Dir with `__init__.mojo` | `src/toml` |

**Why not bare `toml` as conda name?** Collides mentally (and on mixed channels) with Python ecosystem packages.

**Why explicit `pkg.name`?** Auto-derive from conda name `mojo-toml` would yield import **`mojo_toml`** and break all existing users.

```toml
[package.build.config.pkg]
name = "toml"       # import name
path = "src/toml"   # path to package root
format = "source"   # not a precompiled .mojoc
```

---

## 3. Prerequisites

1. **Pixi ≥ 0.87** (provides `pixi-build-api-version >=7,<8`).  
   Pixi **0.69** cannot resolve `pixi-build-mojo` 0.3.* — fails with missing build-api.  
   macOS: `brew upgrade pixi`.
2. **Mojo 1.3.x** from `https://conda.modular.com/max`.
3. **Forge name claim** (human, once per package):  
   https://prefix.dev/channels/mojo-forge/claim
4. GitHub Actions with `id-token: write` (trusted publishing — no API key).

---

## 4. Exact `pixi.toml` package skeleton

Adapt names/paths; keep structure.

```toml
[workspace]
authors = ["…"]
# Forge last: avoids shadowing unrelated conda-forge names
channels = [
  "https://conda.modular.com/max",
  "conda-forge",
  "https://forge.mojolang.org",
]
description = "…"
license = "Apache-2.0"
name = "mojo-EXAMPLE"
platforms = ["osx-arm64", "linux-64", "linux-aarch64"]
preview = ["pixi-build"]
readme = "README.md"
version = "0.1.0"   # bump per release; tag must be v + this

[package]
name = "mojo-EXAMPLE"
version = { workspace = true }
description = { workspace = true }
license = { workspace = true }
license-file = "LICENSE"
readme = { workspace = true }
homepage = "https://github.com/DataBooth/mojo-EXAMPLE"
repository = "https://github.com/DataBooth/mojo-EXAMPLE"
documentation = "https://github.com/DataBooth/mojo-EXAMPLE#readme"

[package.build]
backend = { name = "pixi-build-mojo", version = "0.3.*", channels = [
  "https://prefix.dev/pixi-build-backends",
  "conda-forge",
] }

# REQUIRED when layout is src/<import>/ (not src/__init__.mojo or <name>/)
[package.build.config.pkg]
name = "IMPORT_NAME"
path = "src/IMPORT_NAME"
format = "source"

[package.run-dependencies]
mojo-compiler = ">=1.3.0,<1.4.0"

[dependencies]
mojo = ">=1.3.0,<1.4.0"
# plus whatever the project already needs for tests
```

### Auto-discovery limits

Backend only auto-finds packages at:

1. `<root>/<project_name>/__init__.mojo`
2. `<root>/src/__init__.mojo`

DataBooth layout is almost always **`src/<import>/__init__.mojo`** → **always set `pkg.path` / `pkg.name`**.

### Why `format = "source"`

Precompiled `.mojoc` is tied to the exact compiler build. Source packages are effectively **noarch** and work across platforms and every Mojo 1.3.x.

---

## 5. Mojo 1.3 language fixes seen on mojo-toml

Apply only if the sibling library hits the same patterns.

### 5.1 Boxed recursive values (`alloc`)

```mojo
from std.memory import alloc, Layout

# Mojo 1.3
var allocation = alloc[T](Layout[T](length=1))
allocation.unsafe_ptr().unsafe_write(value^)
return allocation^.unsafe_leak()   # Pointer[T, MutUntrackedOrigin]
# free later: ptr.unsafe_deinit_pointee(); ptr.unsafe_free()
```

Transfer syntax is **`allocation^.unsafe_leak()`**, not `.unsafe_leak()^`.

### 5.2 `ord` may raise

Mark call chains `raises` (e.g. hex helpers, string escape/format).

### 5.3 No-op transfers

`^` on arguments whose parameters are **borrowed** (not `var`) warns under 1.3 — remove those transfers.

### 5.4 Docstrings / packaging CLI

- Module summary docstring should start with a capital letter.
- Prefer `mojo precompile … -o foo.mojoc` over deprecated `mojo package` for local artefacts.

---

## 6. Local validation (before any tag)

```bash
pixi --version                 # expect ≥ 0.87
pixi install
pixi run mojo-version          # Mojo 1.3.x
pixi run test-all              # or project equivalent
pixi run publish-local         # if you copy scripts/publish_local.sh
```

**`publish-local` pattern** (must stay green):

1. `pixi publish --target-channel file://$PWD/.tmp-forge-channel`
2. Fresh project with channels = `[file://…, max, conda-forge]`
3. Depend on `mojo-EXAMPLE = "*"` + `mojo`
4. `mojo run` a tiny file that imports the **public** package name

Ignore `.tmp-forge-channel/` and `.tmp-consumer/` in `.gitignore`.

---

## 7. Forge claim + trusted publisher

### Claim name (once)

https://prefix.dev/channels/mojo-forge/claim → package name e.g. `mojo-yaml`.

### Connect workflow (overwrite form defaults)

The UI defaults to `prefix-dev` / `rattler-build` / `release.yml`. **Replace with:**

| Field | Value |
| --- | --- |
| Owner | `DataBooth` |
| Repository | `mojo-EXAMPLE` |
| Workflow file | `publish-forge.yml` (**filename only**) |
| Environment | **empty** (Any environment) |

Then **Connect workflow**. Confirm under “Your package claims”: repo, `publish-forge.yml`, Any environment, Repository ID pinned.

OIDC matches the workflow **file name**, not the YAML `name:` display string.

---

## 8. CI workflow

Copy `.github/workflows/publish-forge.yml` from mojo-toml and replace:

- package name in consumer `pixi.toml`
- import smoke test (`from IMPORT import …`)
- paths in `pull_request.paths` if needed

Behaviour that worked:

- **PR** (paths touch packaging): build to `file://` + clean consumer test; **no** upload.
- **Tag `v*`**: assert `TAG == v` + `workspace.version`, then  
  `pixi publish --target-channel https://prefix.dev/mojo-forge --generate-attestation`
- Permissions: `id-token: write`, `contents: read`
- setup-pixi: `v0.11.3+` with `run-install: false` is enough for publish

Optional later: bump `actions/checkout@v4` (Node 20 deprecation warning only).

---

## 9. Release process

1. Feature branch → Mojo upgrade + packaging + tests green.
2. Set `workspace.version` (e.g. `0.10.0`); update CHANGELOG / README.
3. PR → merge to `main`.
4. Confirm Forge claim + workflow binding.
5. Tag and push (names must match):
   ```bash
   git checkout main && git pull
   git tag -a v0.10.0 -m "mojo-EXAMPLE 0.10.0: Mojo 1.3 + Mojo Forge"
   git push origin v0.10.0
   ```
6. Watch **Publish to Mojo Forge** on GitHub Actions.
7. Confirm package page on Forge.
8. **Live consumer check** (do not skip — we nearly only had `file://` proof until we ran this):
   ```toml
   channels = [
     "https://conda.modular.com/max",
     "conda-forge",
     "https://forge.mojolang.org",
   ]
   ```
   ```bash
   pixi add mojo-EXAMPLE
   pixi run mojo run smoke.mojo
   ```

---

## 10. Consumer install (document in each README)

```toml
[workspace]
channels = [
  "https://conda.modular.com/max",
  "conda-forge",
  "https://forge.mojolang.org",  # last on purpose
]
```

```bash
pixi add mojo-EXAMPLE
```

Forge’s UI may suggest `pixi workspace channel add --prepend https://prefix.dev/mojo-forge`; either Forge URL works. Prefer **Forge last** in multi-channel workspaces so conda-forge names are not accidentally taken from Forge.

---

## 11. Old modular-community flow vs Forge

| modular-community / recipe.yaml | Mojo Forge |
| --- | --- |
| Hand-written recipe + rattler-build | `[package]` in `pixi.toml` + `pixi-build-mojo` |
| PR into external community repo | Tag push from **this** repo |
| Approval lag | Claim once, then self-serve tags |
| Often compiler-tied or copy scripts | `format = "source"` noarch |

Keep `recipe.yaml` only if dual-publish is still required.

---

## 12. Per-library checklist

Copy and tick:

- [ ] Branch from main; baseline tests on current Mojo
- [ ] Pin `mojo` / `mojo-compiler` to `>=1.3.0,<1.4.0`
- [ ] Fix 1.3 compile/test issues (alloc / ord / transfers as needed)
- [ ] `preview = ["pixi-build"]` + full `[package]` block
- [ ] Explicit `pkg.name` / `pkg.path` / `format = "source"`
- [ ] Pixi ≥ 0.87; `test-all` green
- [ ] `publish-local` (file:// + clean import) green
- [ ] Claim Forge name; connect `DataBooth` / repo / `publish-forge.yml`
- [ ] Add workflow; README install section; CHANGELOG
- [ ] PR merge
- [ ] Tag `vX.Y.Z` matching `workspace.version`
- [ ] CI publish green
- [ ] **Live** Forge install + smoke import on a clean machine/project
- [ ] Note any new gotchas back into this hand-off or the blog

---

## 13. Reference links

| Resource | URL |
| --- | --- |
| mojo-toml on Forge | https://prefix.dev/channels/mojo-forge/packages/mojo-toml |
| Claim UI | https://prefix.dev/channels/mojo-forge/claim |
| Forge channel | https://forge.mojolang.org / https://prefix.dev/mojo-forge |
| Announce | https://forum.modular.com/t/new-package-manager-beta-mojo-forge/3805 |
| pixi-build-mojo | https://pixi.prefix.dev/latest/build/backends/pixi-build-mojo/ |
| Successful publish CI | https://github.com/DataBooth/mojo-toml/actions/runs/52886107369 |
| Upgrade PR | https://github.com/DataBooth/mojo-toml/pull/9 |

---

## 14. Proven outcomes (mojo-toml)

- Local `file://` publish + consumer: pass  
- CI `file://` + Forge upload on `v0.10.0`: pass  
- Live Forge install (`mojo-toml 0.10.0` from `forge.mojolang.org`) + nested parse + `to_toml` round-trip: **pass**

That third check is the one that proves end users can `pixi add` successfully. Run it for every library after the first tag.
