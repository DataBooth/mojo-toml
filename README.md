# mojo-toml 🔥

**Native TOML 1.0 parser and writer for Mojo**

[![CodeQL](https://github.com/DataBooth/mojo-toml/workflows/CodeQL/badge.svg)](https://github.com/DataBooth/mojo-toml/actions/workflows/codeql.yml)

> **Status:** 🚀 **v0.10.0** - Mojo 1.3 + Mojo Forge packaging (167 tests passing)

## Overview

`mojo-toml` enables native TOML parsing in Mojo without Python dependencies. Parse configuration files, project settings, and structured data with a clean, type-safe API.

**Key features:**

- ✅ **TOML 1.0 compliant** - full specification support
- ✅ **Array of tables** - `[[section]]` syntax for repeated table arrays
- ✅ **Alternative number bases** - hex (`0xDEAD`), octal (`0o755`), binary (`0b1101`)
- ✅ **TOML writer** - serialize Dict back to TOML format with round-trip fidelity
- ✅ **Nested structures** - dotted keys and table headers
- ✅ **167 comprehensive tests** - full suite green on Mojo 1.3
- ✅ **Zero Python dependencies** - pure native Mojo implementation
- ✅ **Mojo Forge package** - `pixi add mojo-toml` ([Forge](https://prefix.dev/channels/mojo-forge/packages/mojo-toml))

## Quickstart

Create a TOML file (e.g `examples/quickstart.toml`):

```toml
# Application configuration
[app]
name = "QuickStart"
version = "1.0.0"
debug = false

[database]
host = "localhost"
port = 5432
timeout = 30.5

[features]
enabled = ["auth", "logging", "metrics"]
```

### Reading TOML

Parse it with mojo-toml:

```mojo
from toml import parse

fn main() raises:
    # Read TOML file
    var content: String
    with open("examples/quickstart.toml", "r") as f:
        content = f.read()
    
    # Parse and access values
    var config = parse(content)
    
    # Access nested tables
    var app = config["app"].as_table()
    print("App:", app["name"].as_string())
    print("Version:", app["version"].as_string())
    
    var db = config["database"].as_table()
    print("Database:", db["host"].as_string(), ":", db["port"].as_int())
    print("Timeout:", db["timeout"].as_float())
    
    # Access arrays
    var features = config["features"].as_table()["enabled"].as_array()
    print("Features enabled:", len(features))
```

### Writing TOML

Create configuration programmatically and write to TOML:

```mojo
from toml import to_toml, TomlValue

fn main() raises:
    # Build configuration using Dict and TomlValue
    var config = Dict[String, TomlValue]()
    
    # Create app section
    var app = Dict[String, TomlValue]()
    app["name"] = TomlValue("QuickStart")
    app["version"] = TomlValue("2.0.0")
    app["debug"] = TomlValue(True)
    config["app"] = TomlValue(app^)
    
    # Create database section
    var db = Dict[String, TomlValue]()
    db["host"] = TomlValue("localhost")
    db["port"] = TomlValue(5432)
    db["timeout"] = TomlValue(30.5)
    config["database"] = TomlValue(db^)
    
    # Create features array
    var enabled = List[TomlValue]()
    enabled.append(TomlValue("auth"))
    enabled.append(TomlValue("logging"))
    enabled.append(TomlValue("metrics"))
    var features = Dict[String, TomlValue]()
    features["enabled"] = TomlValue(enabled^)
    config["features"] = TomlValue(features^)
    
    # Convert to TOML and write to file
    var toml_str = to_toml(config)
    with open("output.toml", "w") as f:
        f.write(toml_str)
    
    print("Configuration written to output.toml")
```

**Note for Python users:** Unlike Python's `tomli` where you access values directly (`config["app"]["name"]`), mojo-toml requires explicit type conversions (`.as_table()`, `.as_string()`, etc.) because Mojo is statically typed. This provides type safety and clear error messages at the cost of slightly more verbose code.

**Try it yourself:** This example is available as `examples/quickstart.mojo`. Run it with:
```bash
pixi run example-quickstart
```

### Future: Type-Safe Configs 🎯

We're tracking Mojo's reflection capabilities for automatic struct serialisation:

```mojo
// Future API (v0.8.0+)
struct Config:
    var name: String
    var port: Int
    var debug: Bool

var config = from_toml[Config]("config.toml")  // No .as_*() needed!
print(config.name)  // Direct field access
```

This will eliminate all the `.as_string()`, `.as_int()` boilerplate. Blocked on runtime field access in Mojo's reflection module. See [REFLECTION_SERIALIZATION.md](docs/planning/REFLECTION_SERIALIZATION.md) for details.

## Installation

Choose the installation method that best fits your workflow:

### Option 1: Git Submodule (Recommended)

Best for version-controlled projects with easy updates.

```bash
# Add to your project
cd your-project
git submodule add https://github.com/databooth/mojo-toml vendor/mojo-toml

# Use in your code
mojo -I vendor/mojo-toml/src your_app.mojo

# Update to latest version
git submodule update --remote vendor/mojo-toml
```

### Option 2: Direct Copy

Simplest method for quick projects.

```bash
# Clone and copy source
git clone https://github.com/databooth/mojo-toml
cp -r mojo-toml/src/toml your-project/lib/toml

# Use in your code
mojo -I your-project/lib your_app.mojo
```

### Option 3: pixi / Mojo Forge (recommended)

```toml
# pixi.toml
[workspace]
channels = [
  "https://conda.modular.com/max",
  "conda-forge",
  "https://forge.mojolang.org",  # last on purpose
]
```

```bash
pixi add mojo-toml
# then: from toml import parse, to_toml
```

Requires Mojo `>=1.3.0,<1.4.0`. See [docs/PACKAGING.md](docs/PACKAGING.md).

## TOML Specification Compliance

### ✅ TOML 1.0 - Fully Compliant

**mojo-toml implements the complete TOML 1.0 specification** (https://toml.io/en/v1.0.0):

- **Basic types**: strings, integers, floats, booleans
- **Strings**: basic, literal, multiline (both basic and literal)
- **Numbers**: integers, floats, underscores, special values (inf, nan)
- **Alternative number bases**: hex (`0xDEAD`), octal (`0o755`), binary (`0b1101`) ✨ *v0.5.0*
- **Arrays**: `[1, 2, 3]` with nesting and mixed types
- **Inline tables**: `{name = "value"}` with nesting
- **Table headers**: `[section]` with proper nesting
- **Array of tables**: `[[section]]` for repeated table arrays ✨ *v0.5.0*
- **Dotted keys**: `a.b.c = "value"` creating nested structures
- **Duplicate detection**: validates and rejects duplicate keys
- **Error messages**: precise line and column context
- **TOML writer**: serialize `Dict[String, TomlValue]` to TOML format
- **Round-trip support**: parse → modify → write → parse preserves semantic equality

**Date/Time values:** Parsed and validated according to TOML 1.0, returned as ISO 8601 strings. Native Mojo datetime objects are not yet used due to ongoing standard library development. This does not affect TOML parsing correctness or round-trip fidelity.

### 🔮 TOML 1.1 (Partial Support)

TOML 1.1 features implemented:

- ✅ `\\xHH` escape sequences for codepoints 0-255 (e.g., `\\x00`, `\\x61`)
- ✅ `\\e` escape for escape character (U+001B)

TOML 1.1 features not yet implemented:

- Multiline inline tables with trailing commas
- Optional seconds in datetime/time values

See [ROADMAP.md](docs/planning/ROADMAP.md) for development timeline.

## Development

### Prerequisites
- Mojo 1.3.x (via pixi)
- Pixi ≥ 0.87 (for local Forge package builds; build-api v7)
- Python 3.11+ (for test runner and benchmarks)

### Setup
```bash
# Clone repository
git clone https://github.com/databooth/mojo-toml
cd mojo-toml

# Install dependencies
pixi install

# Run tests
pixi run test-all

# Run examples
pixi run example-simple
pixi run example-pixi
```

### Project Structure

```
mojo-toml/
├── src/toml/           # Source code
│   ├── __init__.mojo   # Public API: parse(), to_toml()
│   ├── lexer.mojo      # Tokenisation
│   ├── parser.mojo     # TOML parsing
│   └── writer.mojo     # TOML serialisation
├── tests/              # Test suite (168 tests)
├── examples/           # Usage examples
├── benchmarks/         # Performance benchmarks
├── fixtures/           # Test TOML files
├── docs/               # Documentation
│   ├── PERFORMANCE.md  # Performance characteristics
│   └── planning/       # Planning and historical docs
└── packaging/          # Conda packaging files
```

### Benchmarks

Run performance benchmarks with full system reporting:

```bash
# Mojo benchmark (mojo-toml performance)
pixi run benchmark-mojo

# Python baseline (tomllib/tomli_w comparison)
pixi run benchmark-python
```

Both benchmarks generate markdown reports in `benchmarks/reports/` with:

- System specifications (OS, CPU, GPU, RAM, Mojo/Python versions)
- Performance tables with throughput and latency
- Timestamp and machine configuration

See [PERFORMANCE.md](docs/PERFORMANCE.md) for detailed results and analysis.

## Roadmap

**Shipped baseline — package line `0.10.0` (Mojo 1.3 + Mojo Forge):** install with `pixi add mojo-toml` from [`https://forge.mojolang.org`](https://forge.mojolang.org) (list the Forge channel **last**). Import as `toml`.
- Public API: `from toml import parse, to_toml`.
- Detailed timeline: [docs/planning/ROADMAP.md](docs/planning/ROADMAP.md) and [ROADMAP.md](ROADMAP.md).

### Near term
- Finish remaining **TOML 1.1** items (multiline inline tables with trailing commas; optional seconds in datetime/time).
- Keep round-trip fidelity green as Mojo collections/string APIs evolve.
- Optional: wire **mojo-benchsuite** into CI for parse/write microbenches.

### Later
- Trait-based type-safe config mapping (`Deserializable` / `Serializable`) while reflection matures.
- Automatic struct (de)serialisation once Mojo reflection supports stable runtime field access (see [REFLECTION_SERIALIZATION.md](docs/planning/REFLECTION_SERIALIZATION.md)).
- Broader TOML spec compliance corpus / fuzzing if demand warrants it.

### Ownership & stdlib
- Revisit Layout / `Allocation` / `unsafe_leak` boxing patterns when Mojo ownership ergonomics improve.
- Treat datetime values as ISO-8601 strings until native datetime interop is settled.

### Maintenance (shared family practice)
- Keep Mojo `>=1.3.0,<1.4.0` and Pixi **≥ 0.87** for local/CI Forge builds (build-api v7).
- Prefer `actions/checkout@v5` in GitHub workflows.
- Release ritual: merge packaging to default branch → bind trusted publisher to `publish-forge.yml` → tag **only** from `origin/main` (tag must match `workspace.version`).
- After each tag, smoke-test a **live** Forge install (not only `file://`).
- Dual-publish to modular-community only if existing consumers still need it; Forge is the primary channel.
## Documentation

- [PERFORMANCE.md](docs/PERFORMANCE.md) - Performance benchmarks and characteristics
- [CHANGELOG.md](CHANGELOG.md) - Version history and changes
- [docs/planning/](docs/planning/) - Development roadmap, design docs, and project history

## Contributing

Contributions welcome! This project is open source (Apache 2.0 License).

**How to contribute:**
1. Fork the repository
2. Create a feature branch
3. Make your changes with tests
4. Run `pixi run test-all` to ensure tests pass
5. Submit a pull request

See [ROADMAP.md](docs/planning/ROADMAP.md) for areas where contributions would be most valuable.

## Related Projects

**Other Mojo Config Libraries:**

- **[mojo-ini](https://github.com/databooth/mojo-ini)** - INI file parser with Python configparser compatibility
- **[mojo-dotenv](https://github.com/databooth/mojo-dotenv)** - Load environment variables from .env files

**Other TOML Parsers in Mojo:**

- **[decimojo/tomlmojo](https://github.com/forfudan/decimojo/tree/main/src/tomlmojo)** - Lightweight TOML parser (~900 LOC, parser-only) embedded in the decimojo library. Good choice if you only need basic config reading for tests and don't need a standalone package or TOML 1.0 features.

## Acknowledgements

Special thanks to:

- **[DataBooth](https://www.databooth.com.au/posts/mojo)** - Project sponsor, building high-performance data and AI services with Mojo
- **[Python tomli](https://github.com/hukkin/tomli)** - Reference implementation for validation
- **[TOML Specification](https://toml.io/en/v1.0.0)** - Tom Preston-Werner's excellent config format
- **Modular Team** - For creating the Mojo programming language

## License

Apache 2.0 License - See [LICENSE](LICENSE) for details.

## Links

- [GitHub Repository](https://github.com/databooth/mojo-toml)
- [Latest Release](https://github.com/databooth/mojo-toml/releases)
- [TOML 1.0 Spec](https://toml.io/en/v1.0.0)
- [TOML Implementations List](https://github.com/toml-lang/toml/wiki)
- [Mojo Documentation](https://docs.modular.com/mojo/)
