# shellcheck shell=bash
# Source this file (do not execute it) inside the NCS toolchain shell:
#
#   nrfutil sdk-manager toolchain launch --ncs-version v3.4.2 --shell
#   source scripts/env.sh
#
# It points west and CMake at this repository's west workspace (ncs/), so
# `west build|flash|debug` and `cmake --preset` work from the repo root.
# See docs/03-toolchain-setup.md.

if [ -n "${BASH_SOURCE:-}" ]; then
  _nrf_env_src="${BASH_SOURCE[0]}"
elif [ -n "${ZSH_VERSION:-}" ]; then
  # shellcheck disable=SC2296  # zsh-only parameter expansion
  _nrf_env_src="${(%):-%x}"
else
  _nrf_env_src="$0"
fi

NRF_REPO_ROOT="$(cd "$(dirname "$_nrf_env_src")/.." && pwd)"
unset _nrf_env_src

export NRF_REPO_ROOT
export ZEPHYR_BASE="$NRF_REPO_ROOT/ncs/zephyr"   # west finds the workspace via ZEPHYR_BASE
export APP_DIR="$NRF_REPO_ROOT/app"              # sysbuild reads app/CMakePresets.json via APP_DIR
export SYSBUILD_DIR="$ZEPHYR_BASE/share/sysbuild" # CMake source dir for `cmake -S ... --preset`

if [ ! -d "$ZEPHYR_BASE" ]; then
  echo "env.sh: $ZEPHYR_BASE not found. Run the workspace setup first (docs/03-toolchain-setup.md, steps 8-9)." >&2
fi
if ! command -v west >/dev/null 2>&1; then
  echo "env.sh: west not on PATH. Enter the toolchain shell first:" >&2
  echo "        nrfutil sdk-manager toolchain launch --ncs-version v3.4.2 --shell" >&2
fi

echo "nrf_repo env: ZEPHYR_BASE=$ZEPHYR_BASE"
echo "              APP_DIR=$APP_DIR"
