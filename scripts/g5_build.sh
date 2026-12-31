#!/usr/bin/env bash
set -euo pipefail
# The checkout is a disposable, pinned external opponent. Only change I/O and RNG seeding.
cp scripts/AcpcPipe.cs opponent/src/G5.Acpc/AcpcMain.cs
cd opponent
test "$(git rev-parse HEAD)" = cc51e81ceaf3e61887e84cabdc94f9be9b5792d8
sed -i 's/new Random();/new Random(int.Parse(Environment.GetEnvironmentVariable("G5_SEED")));/' src/G5.Logic/{BotGameState,OpponentModeling}.cs
sed -i 's/PokerClient.Acpc));/PokerClient.Acpc), loadPreFlopCharts: false);/' src/G5.Acpc/AcpcGame.cs
# Avoid reapplying the previous hand's actions when an empty new preflop state arrives.
sed -i '/^                startNewHand(matchState.heroHoleCards(), matchState.handNumber);/i\                _prevMatchState = null;' src/G5.Acpc/AcpcGame.cs
dotnet build src/G5.Acpc/G5.Acpc.csproj -c Release -o ../g5out
cp redist/{PreFlopEquities.txt,full_stats_list_hu.bin} ../g5out/
make -C src/DecisionMaking -j3 OPT_FLAGS="-O3 -msse4.2 -std=c++17 -DNDEBUG -include cassert -include cstdint -include cstring -include cmath -include algorithm"
cp src/DecisionMaking/libdec_making.so ../g5out/DecisionMaking.dll
cd ../g5out
echo 'MATCHSTATE:1:1::|AdAh' | G5_SEED=92 dotnet G5.Acpc.dll | tee smoke.log
grep -E '^ACK (c|r[0-9]+|f)$' smoke.log
