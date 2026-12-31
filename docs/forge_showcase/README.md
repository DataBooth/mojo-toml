# DataBooth Mojo Forge showcase (Marimo)

Companion notebook for the Mojo 1.3 + Forge migration blog.

## Setup

```bash
cd docs/forge_showcase
pixi install
```

This environment pulls **Mojo 1.3** and the five Forge packages
(`mojo-toml`, `mojo-ini`, `mojo-dotenv`, `mojo-yaml`, `mojo-asciichart`)
plus **Marimo**.

## Run

```bash
pixi run notebook      # interactive edit
pixi run run           # app / presentation mode
pixi run export-html   # static HTML (optional)
```

Each panel compiles and executes real Mojo via `pixi run mojo` on a temp file,
so output is not faked.
