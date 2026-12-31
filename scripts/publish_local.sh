#!/usr/bin/env bash
# Build mojo-toml into a local file:// channel and smoke-test a clean consumer.
# Mirrors the Forge CI path without uploading.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CHANNEL="${ROOT}/.tmp-forge-channel"
PROJECT="${ROOT}/.tmp-consumer"

rm -rf "${CHANNEL}" "${PROJECT}"
mkdir -p "${CHANNEL}" "${PROJECT}"

echo "==> Publishing mojo-toml to file://${CHANNEL}"
(
  cd "${ROOT}"
  pixi publish --target-channel "file://${CHANNEL}"
)

cat > "${PROJECT}/pixi.toml" <<EOF
[workspace]
name = "mojo-toml-consumer"
channels = [
  "file://${CHANNEL}",
  "https://conda.modular.com/max",
  "conda-forge",
]
platforms = ["osx-arm64", "linux-64", "linux-aarch64"]

[dependencies]
mojo-toml = "*"
mojo = ">=1.3.0,<1.4.0"
EOF

cat > "${PROJECT}/main.mojo" <<'EOF'
from toml import parse, to_toml


def main() raises:
    var data = parse('name = "mojo-toml"\nversion = "0.10.0"\n')
    print(data["name"].as_string())
    print(data["version"].as_string())
    print(to_toml(data))
EOF

echo "==> Installing consumer and running smoke import"
(
  cd "${PROJECT}"
  pixi install
  pixi run mojo run main.mojo
)

echo "==> Local publish + consumer smoke test OK"
