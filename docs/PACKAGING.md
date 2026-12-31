# Packaging mojo-toml for Mojo Forge

> **Final hand-off for sibling libraries:** [FORGE_MIGRATION_HANDOFF.md](FORGE_MIGRATION_HANDOFF.md)

Concrete recipe used for the Mojo 1.3 + Forge migration. Reuse this for
`mojo-ini`, `mojo-yaml`, `mojo-dotenv`, `mojo-asciichart`, and `mojo-benchsuite`.

## Names

| Layer | Value for this repo | Rule |
| --- | --- | --- |
| Conda / Forge / `pixi add` | `mojo-toml` | Match the GitHub repo / DataBooth `mojo-*` brand |
| Mojo import | `toml` | Keep existing public API |
| Source path | `src/toml` | Directory that contains `__init__.mojo` |

Do **not** use bare `toml` as the conda name (Python ecosystem collision risk).
Do **not** rely on auto-derived Mojo package names: default would become
`mojo_toml` and break `from toml import ...`.

## Prerequisites

1. **Pixi ≥ 0.87** (or whatever provides `pixi-build-api-version >=7,<8`).
   Pixi 0.69 cannot initialise `pixi-build-mojo` 0.3.* — solve fails with
   “no candidates for pixi-build-api-version”. On macOS Homebrew:
   `brew upgrade pixi`.
2. Claim the package name on Forge (human, once per name):
   https://prefix.dev/channels/mojo-forge/claim  
   Bind the claim to this GitHub repo and the publish workflow filename.
3. Mojo 1.3.x available from `https://conda.modular.com/max`.

## Working `pixi.toml` package sections

```toml
[workspace]
channels = [
  "https://conda.modular.com/max",
  "conda-forge",
  "https://forge.mojolang.org",  # last on purpose
]
preview = ["pixi-build"]
version = "0.10.0"
# ... name, license, readme, platforms ...

[package]
name = "mojo-toml"
version = { workspace = true }
description = { workspace = true }
license = { workspace = true }
license-file = "LICENSE"
readme = { workspace = true }
homepage = "https://github.com/DataBooth/mojo-toml"
repository = "https://github.com/DataBooth/mojo-toml"

[package.build]
backend = { name = "pixi-build-mojo", version = "0.3.*", channels = [
  "https://prefix.dev/pixi-build-backends",
  "conda-forge",
] }

# REQUIRED for src/<import_name>/ layouts — auto-discovery only checks
# <root>/<project_name>/ and <root>/src/__init__.mojo
[package.build.config.pkg]
name = "toml"
path = "src/toml"
format = "source"   # ship source, not a compiler-tied .mojoc

[package.run-dependencies]
mojo-compiler = ">=1.3.0,<1.4.0"

[dependencies]
mojo = ">=1.3.0,<1.4.0"
```

### Why `format = "source"`

A precompiled `.mojoc` only loads in the exact compiler that built it.
Source packages work across platforms and every Mojo 1.3.x build (decimo /
linamo pattern). The published artefact is effectively noarch.

### Channel order

Forge last. Forge can host names that collide with unrelated conda-forge
packages; pixi takes the first channel that has the name.

## Auto-discovery deviations

| Expectation | Reality for mojo-toml |
| --- | --- |
| Auto pkg from `<root>/src/` | Needs `src/__init__.mojo` — we have `src/toml/__init__.mojo` |
| Auto pkg name = project name | Would be `mojo_toml`; we force `name = "toml"` |
| Binary from `main.mojo` | None — library only |

Same explicit `pkg.path` / `pkg.name` will be needed for every DataBooth lib
that uses `src/<import>/`.

## Compiler / runtime pin strategy

- Dev and package run dep: `mojo` / `mojo-compiler` **`>=1.3.0,<1.4.0`**.
- Keep them in lockstep. Do not pin a single patch build for the published
  package when shipping source; consumers may use any 1.3.x.
- Legacy `packaging/recipe.yaml` (modular-community) is secondary; Forge is
  the primary distribution path going forward.

## Mojo 1.3 source fixes that appeared here

1. **`alloc` API** — `alloc[T](1)` is gone. Use:
   ```mojo
   var allocation = alloc[TomlValue](Layout[TomlValue](length=1))
   allocation.unsafe_ptr().unsafe_write(value^)
   return allocation^.unsafe_leak()  # -> Pointer[T, MutUntrackedOrigin]
   ```
   Free with existing `unsafe_deinit_pointee()` + `unsafe_free()` in `__deinit__`.
2. **`ord` may raise** — mark helpers `raises` and propagate (`hex_to_int`,
   `escape_string`, `format_string`).
3. **No-op transfers** — `^` on arguments whose parameters are borrowed
   (not `var`) warns under 1.3; drop those transfers.
4. **Docstring policy** — module summary must start with a capital letter.
5. **`mojo package` deprecated** — prefer `mojo precompile` → `.mojoc` for
   local artefacts; Forge publish uses the backend + source format.

## Validation commands (must stay green)

```bash
pixi --version          # need build-api v7 capable pixi
pixi install
pixi run mojo-version   # Mojo 1.3.x
pixi run test-all       # 167 tests at time of writing
pixi run precompile-package
pixi run publish-local  # file:// channel + clean consumer import
```

`publish-local` runs `scripts/publish_local.sh`:

1. `pixi publish --target-channel file://.tmp-forge-channel`
2. Creates `.tmp-consumer` with only the local channel + max + conda-forge
3. `from toml import parse, to_toml` smoke run

## Publish workflow

See `.github/workflows/publish-forge.yml`.

- Trusted publishing (`id-token: write`) — no API key once the Forge claim
  lists this repo + workflow file.
- On tag `v*`: check tag matches `workspace.version` in `pixi.toml`, then
  `pixi publish --target-channel https://prefix.dev/mojo-forge --generate-attestation`.
- On PR touching package tables / workflow: build + local consumer test only.
- **Do not push a release tag until the human has claimed `mojo-toml` on Forge.**

## vs old modular-community / `recipe.yaml` flow

| Old | New (Forge) |
| --- | --- |
| Hand-written `packaging/recipe.yaml` | `[package]` tables in `pixi.toml` |
| PR into modular-community repo | Tag push from this repo |
| `rattler-build` / recipe validation scripts | `pixi publish` + backend |
| Compiler-tied or copied sources via recipe | `format = "source"` via pixi-build-mojo |
| Manual channel approval lag | Claim name once, then self-serve tags |

Keep `packaging/recipe.yaml` updated for a while if dual-publish is desired;
it is no longer required for Forge.

## Version / tag process

1. Land Mojo + packaging changes on a feature branch → PR → main.
2. Set `workspace.version` in `pixi.toml` (e.g. `0.10.0`).
3. Update CHANGELOG + README status line.
4. Confirm Forge name claim.
5. Tag matching workspace version: `git tag v0.10.0 && git push origin v0.10.0`.
6. Watch `Publish to Mojo Forge` workflow.
7. Consumer check:
   ```toml
   channels = [
     "https://conda.modular.com/max",
     "conda-forge",
     "https://forge.mojolang.org",
   ]
   ```
   then `pixi add mojo-toml`.

## Checklist for the next DataBooth library

1. Branch from main; baseline tests on current Mojo.
2. Bump Mojo pin to `>=1.3.0,<1.4.0`; fix compile/test.
3. Add `[package]` + explicit `pkg.path` / `pkg.name` / `format = "source"`.
4. Pixi ≥ build-api v7; `pixi run publish-local` green.
5. Claim Forge name; add publish workflow; tag.
6. Append a short entry to that repo’s packaging notes / blog with any new gotchas.
