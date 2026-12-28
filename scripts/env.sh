# Depuis la racine du dépôt, exécuter « source scripts/env.sh ».
if [ ! -f "$PWD/mod/Valbois.csproj" ]; then
    printf '%s\n' "Place-toi dans le dossier Emberburrow-Triforge." >&2
    return 1
fi
export TMPDIR="$PWD/.work/tmp"
export XDG_CACHE_HOME="$PWD/.work/cache"
export PYTHONPYCACHEPREFIX="$XDG_CACHE_HOME/py"
export DOTNET_CLI_HOME="$PWD/.work/sdkhome"
export DOTNET_CLI_TELEMETRY_OPTOUT=1
export DOTNET_GENERATE_ASPNET_CERTIFICATE=false
export DOTNET_NOLOGO=1
export NUGET_PACKAGES="$PWD/.work/nuget"
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME" "$PYTHONPYCACHEPREFIX" "$NUGET_PACKAGES" "$DOTNET_CLI_HOME"
if [ -x "$PWD/.work/dotnet/dotnet" ]; then
    export DOTNET_ROOT="$PWD/.work/dotnet"
    export PATH="$DOTNET_ROOT:$PATH"
fi
