The plan I gave Claude for this one was to build an NBA player projection engine and prove it beats naive baselines in a leak free backtest. The README puts it better than I would. The value is in the machinery, a pipeline that can't cheat, measured against baselines that are hard to beat.

It projects points, rebounds, assists and made threes for every NBA player, assuming they play. Every morning at 10 a launchd job refreshes the current season, re-scores everyone and writes a dated report. A local dashboard I call the film room stays up on my Mac all the time, with drill downs for games, teams and players. Injury report capture runs inside that same daily loop now.

The first version went in as 36 commits in a single day. Most of what I learned after that was what doesn't work, and the README keeps that list honest. Shrinking player rates toward a league average made every stat worse. Skipping blowout games when learning minutes made projections worse. A pace adjustment was a wash. The one I keep thinking about is redistributing minutes when a player is out. It failed in all three seasons, and the README's conclusion is that real injury report data has to come first. That's why the capture is running before the model uses it. Each of those cost real hours.

The rules are strict. Every feature only uses what was known entering the game, the backtest walks forward through three full seasons, and the model doesn't ship unless it beats the season average and last 10 game baselines. It does, on mean absolute error, for all four stats in all three seasons. The margins are a couple percent over a season average. The README also admits I picked the settings on that same window, so the live season is the real test.

The boring part is the leak checking, shifting every feature back a game for each player so nothing sees the future. The fun part is a fresh report waiting for me that I didn't touch.

It's Python with uv and pandas, and it runs on my Mac under launchd, not in the cloud. The README notes the stats site blocks most cloud IPs. Next is a minutes model that reads the injury reports, which is the reason the capture is already going.
