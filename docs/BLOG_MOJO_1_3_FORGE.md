# From Mojo 1.0 baseline to Mojo Forge: the next migration wave

**Status:** draft for review · **Date:** 2026-12-31  
**Tags:** Mojo 🔥, Mojo 1.3, Mojo Forge, Packaging, Release engineering, Open source

> **This is a direct follow-on** to  
> [Mojo 1.0 migration wave: what changed, what worked, and what’s next](https://www.databooth.com.au/posts/mojo/mojo-1-0-migration-wave/)  
> (16 Aug 2026).

That post closed the **1.0 baseline** work: six libraries on a shared **`0.9.1`** line, consistent ops, and a *provisional* distribution stance (pin hard, wait for packaging to settle).

This post is the **“what happens next”** that piece deferred: **Mojo 1.3**, **Mojo Forge** as the real package channel, and **`0.10.0`** as the public install line.

Operator recipes: [FORGE_MIGRATION_HANDOFF.md](FORGE_MIGRATION_HANDOFF.md) · [PACKAGING.md](PACKAGING.md)

---

## Executive summary

| 1.0 wave (Aug 2026) | This wave (Dec 2026) |
| --- | --- |
| Mojo **1.0.0** pin | Mojo **`>=1.3.0,<1.4.0`** |
| Shared version **`0.9.1`** | Shared Forge version **`0.10.0`** |
| Distribution still “settling” | **Mojo Forge** + `pixi-build-mojo` |
| Prefer DataBooth channel / careful pins | `pixi add mojo-*` from Forge |
| Six libs aligned in git | **All six** on Forge at **0.10.0** |

**On Forge (live consumer-checked):** `mojo-toml`, `mojo-ini`, `mojo-dotenv`, `mojo-yaml`, `mojo-asciichart`, [`mojo-benchsuite`](https://prefix.dev/channels/mojo-forge/packages/mojo-benchsuite)

Same agentic pattern as the 1.0 wave: human judgement on naming and release policy; agents for cross-repo mechanics.

---

## How this answers the 1.0 post

### What that post left open

From *What happens next* and *Distribution stance*:

- support the `0.9.1` line cleanly  
- keep release mechanics repeatable  
- **revisit packaging once the ecosystem settles**  
- Option 1 was a placeholder DataBooth conda channel; Option 2 was git submodules  

### What settled

In late December 2026, **[Mojo Forge](https://forum.modular.com/t/new-package-manager-beta-mojo-forge/3805)** shipped: claim a name, bind GitHub OIDC, `pixi publish` on tag. That is the packaging strategy the 1.0 wave was waiting for.

### What we did

1. Lift public libs Mojo 1.0 → **1.3**.  
2. Add Forge `[package]` tables (`format = "source"` → noarch).  
3. First public Forge line = **`0.10.0`** (deliberate bump from `0.9.1`).  
4. Prove install with a **clean live Forge consumer**, not only `file://`.  
5. Document the path for benchsuite and any future `mojo-*` repo.

---

## Consumer install (replaces 1.0 Appendix F for this phase)

```toml
[workspace]
channels = [
  "https://conda.modular.com/max",
  "conda-forge",
  "https://forge.mojolang.org",  # last on purpose
]

[dependencies]
mojo = ">=1.3.0,<1.4.0"
mojo-toml = "0.10.0.*"
mojo-ini = "0.10.0.*"
mojo-yaml = "0.10.0.*"
mojo-dotenv = "0.10.0.*"
mojo-asciichart = "0.10.0.*"
mojo-benchsuite = "0.10.0.*"
```

**Import names stay short** (`toml`, `ini`, `yaml`, `dotenv`, `asciichart`, `benchsuite`).  
**Conda names stay branded** (`mojo-*`).

---

## Themes (scars worth keeping)

### Naming is a product decision

Explicit `[package.build.config.pkg]` with `name` + `path` + `format = "source"`. Auto-discovery does not see `src/<import>/__init__.mojo`.

### Mojo 1.3 language hits

| Theme | Libraries |
| --- | --- |
| `alloc` + `Layout` + `unsafe_leak` | toml, yaml |
| `ord` raises | toml |
| String prepend aliasing | asciichart |
| Scope / `.get()` / List append smokes | yaml, asciichart |
| Docstring footguns | dotenv |
| `inout` → `mut` | benchsuite |
| Quiet upgrades | ini |

### Release ritual

Merge → claim (`publish-forge.yml`, empty Environment) → tag only on `origin/main` → live smoke.  
Claim-before-merge fails. Divergent local `main` tags the wrong commit.

### Tooling floor

Pixi ≥ 0.87 · `checkout@v5` · trusted publish (`id-token: write`)

### Benchsuite positioning

Not a sixth parser. It is the **standard suite-level benchmark convention** (discovery, percentiles, baselines, CI gates). No strong Forge peer. 0.10.0 work adds drop-in template + stable CLI contract + EnvironmentInfo fix — not a large feature bomb.

---

## Per-library one-liners

| Lib | This wave |
| --- | --- |
| **toml** | Pathfinder for Forge + 1.3 boxing/`ord` |
| **ini** | Quiet 1.3; claim-after-merge |
| **dotenv** | Forge + docstring regression lesson |
| **yaml** | Boxing + tag discipline |
| **asciichart** | Aliasing + interop dep + List smoke |
| **benchsuite** | 1.3 + Forge; `docs/CLI.md`; `templates/drop-in/`; EnvironmentInfo shows real Mojo version |

---

## Bonus: Marimo showcase

```bash
cd docs/forge_showcase && pixi install && pixi run notebook
```

Real Mojo against the five Forge packages, source beside stdout.

---

## What happens next

1. Optionally wire **mojo-benchsuite** into CI where regressions matter.  
2. Keep the Forge ritual for any new `mojo-*` repo.  
3. Retire “wait for packaging to settle” — Forge is the default install story.  
4. Polish Marimo showcase / site post when ready.

---

## Status

| Wave | Closed? |
| --- | --- |
| Mojo **1.0** baseline (`0.9.1`) | Yes — [prior post](https://www.databooth.com.au/posts/mojo/mojo-1-0-migration-wave/) |
| Mojo **1.3** + **Forge** (`0.10.0`) five installable libs | **Yes** |
| Benchsuite on Forge + standard-benchmark docs | **Yes** — [package](https://prefix.dev/channels/mojo-forge/packages/mojo-benchsuite) · [publish CI](https://github.com/DataBooth/mojo-benchsuite/actions/runs/52962627943) |

This post is the public bridge: same family, same release discipline, finally a real `pixi add` story.
