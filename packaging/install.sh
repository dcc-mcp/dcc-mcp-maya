#!/usr/bin/env bash
set -e

# -- Resolve module directory (this script lives inside it) --
MODULE_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "========================================="
echo " DCC Buddy for Maya Installer"
echo "========================================="
echo

# -- Read version from pre-generated .mod file --
VERSION=$(grep -m1 '^+ MAYAVERSION' "$MODULE_DIR/dcc_mcp_maya.mod" | awk '{print $4}')
VERSION="${VERSION:-unknown}"
echo " Version: ${VERSION}"
echo " Module:  ${MODULE_DIR}"
echo

# -- Determine platform-specific paths --
if [[ "$OSTYPE" == "darwin"* ]]; then
    MOD_DEST="$HOME/Library/Preferences/Autodesk/maya/modules"
    SCRIPTS_DEST="$HOME/Library/Preferences/Autodesk/maya/scripts"
    PLATFORM="mac"
    MAYA_VERSIONS="2023 2024 2025 2026"
else
    MOD_DEST="$HOME/maya/modules"
    SCRIPTS_DEST="$HOME/maya/scripts"
    PLATFORM="linux"
    MAYA_VERSIONS="2022 2023 2024 2025 2026"
fi

# -- Generate .mod with absolute path to Maya modules dir --
mkdir -p "$MOD_DEST"

{
    for year in $MAYA_VERSIONS; do
        echo "+ MAYAVERSION:$year PLATFORM:$PLATFORM dcc_mcp_maya $VERSION $MODULE_DIR"
        if [ "$year" = "2022" ]; then
            echo "PYTHONPATH+:=python37"
        else
            echo "PYTHONPATH+:=python"
        fi
        echo "PLUG_IN_PATH+:=plug-ins"
    done
} > "$MOD_DEST/dcc_mcp_maya.mod"

echo " Generated $MOD_DEST/dcc_mcp_maya.mod"

# -- Deploy userSetup.py --
mkdir -p "$SCRIPTS_DEST"

USERSETUP_DEST="$SCRIPTS_DEST/userSetup.py"
PACKAGED_HOOK="$MODULE_DIR/scripts/userSetup.py"
HOOK_MANAGER="$MODULE_DIR/scripts/manage_user_setup.py"

# Locate an interpreter for the managed-hook updater.  mayapy is preferred on
# macOS, where a system python3 is not guaranteed to be present.
HOOK_PY=""
for candidate in /Applications/Autodesk/maya2026/Maya.app/Contents/bin/mayapy \
                 /Applications/Autodesk/maya2025/Maya.app/Contents/bin/mayapy \
                 /Applications/Autodesk/maya2024/Maya.app/Contents/bin/mayapy \
                 /Applications/Autodesk/maya2023/Maya.app/Contents/bin/mayapy \
                 python3 python; do
    if command -v "$candidate" >/dev/null 2>&1; then
        HOOK_PY="$candidate"
        break
    fi
done

if [ -n "$HOOK_PY" ]; then
    "$HOOK_PY" "$HOOK_MANAGER" --packaged "$PACKAGED_HOOK" --dest "$USERSETUP_DEST" || {
        echo " ERROR: Failed to deploy userSetup.py." >&2
        exit 1
    }
else
    echo " ERROR: No Python interpreter found to deploy userSetup.py." >&2
    echo " Install Python 3 and re-run." >&2
    exit 1
fi

echo
echo "========================================="
echo " Installation complete!"
echo
echo " .mod file:  $MOD_DEST/dcc_mcp_maya.mod"
echo " Module:     $MODULE_DIR"
echo " Plugin:     $MODULE_DIR/plug-ins/dcc_mcp_maya_plugin.py"
echo
echo " The plugin will auto-load when Maya starts."
echo "========================================="
