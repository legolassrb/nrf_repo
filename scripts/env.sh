# shellcheck shell=bash
# Source this file (do not execute it) from any terminal, bash or zsh:
#
#   source scripts/env.sh
#
# 1. Loads the NCS v3.4.2 toolchain (west, cmake, ninja, arm-zephyr-eabi-gcc)
#    into the current shell, unless it is already loaded (for example inside
#    `nrfutil sdk-manager toolchain launch --ncs-version v3.4.2 --shell`).
# 2. Points west and CMake at this repository's west workspace (ncs/), so
#    `west build|flash|debug|rtt` and `cmake --preset` work from the repo root.
#
# See docs/03-toolchain-setup.md.

NRF_NCS_VERSION="v3.4.2"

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
export NRF_REPO_ROOT NRF_NCS_VERSION

# --- 1. Toolchain ----------------------------------------------------------
# Load unless this shell already has the NCS toolchain: loaded by an earlier
# source of this file, or a `toolchain launch --shell` (its west lives under
# .../ncs/toolchains/). A west from pip or Homebrew does not count: it comes
# without the matching cmake and arm-zephyr-eabi-gcc.
case "$(command -v west 2>/dev/null)" in
  */ncs/toolchains/*) _nrf_tc_on_path=1 ;;
  *) _nrf_tc_on_path= ;;
esac
if [ "${NRF_TOOLCHAIN_LOADED:-}" != "$NRF_NCS_VERSION" ] && [ -z "$_nrf_tc_on_path" ]; then
  _nrf_util="$(command -v nrfutil 2>/dev/null || true)"
  [ -z "$_nrf_util" ] && [ -x "$HOME/bin/nrfutil" ] && _nrf_util="$HOME/bin/nrfutil"
  if [ -z "$_nrf_util" ]; then
    echo "env.sh: nrfutil not found (expected on PATH or in ~/bin). See docs/03, steps 3-5." >&2
  elif _nrf_tc_env="$("$_nrf_util" sdk-manager toolchain env --as-script sh --ncs-version "$NRF_NCS_VERSION" 2>/dev/null)" \
       && [ -n "$_nrf_tc_env" ]; then
    eval "$_nrf_tc_env"
    export NRF_TOOLCHAIN_LOADED="$NRF_NCS_VERSION"
  else
    echo "env.sh: toolchain $NRF_NCS_VERSION not installed. Run:" >&2
    echo "        nrfutil sdk-manager toolchain install --ncs-version $NRF_NCS_VERSION" >&2
  fi
  unset _nrf_util _nrf_tc_env
fi
unset _nrf_tc_on_path

# --- 2. Workspace ----------------------------------------------------------
export ZEPHYR_BASE="$NRF_REPO_ROOT/ncs/zephyr"    # west finds the workspace via ZEPHYR_BASE
export APP_DIR="$NRF_REPO_ROOT/app"               # sysbuild reads app/CMakePresets.json via APP_DIR
export SYSBUILD_DIR="$ZEPHYR_BASE/share/sysbuild" # CMake source dir for `cmake -S ... --preset`

if [ ! -d "$ZEPHYR_BASE" ]; then
  echo "env.sh: $ZEPHYR_BASE not found. Run the workspace setup first (docs/03-toolchain-setup.md, steps 8-9)." >&2
fi

if ! command -v west >/dev/null 2>&1; then
  echo "env.sh: west still not on PATH; build commands will fail." >&2
elif ! command -v arm-zephyr-eabi-gcc >/dev/null 2>&1; then
  echo "env.sh: west found ($(command -v west)) but not the NCS toolchain; builds will fail." >&2
else
  echo "nrf_repo env: toolchain $NRF_NCS_VERSION ($(command -v west))"
fi
echo "              ZEPHYR_BASE=$ZEPHYR_BASE"
echo "              APP_DIR=$APP_DIR"
