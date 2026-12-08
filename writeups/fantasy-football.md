I'm in three ESPN fantasy football leagues of different sizes, and I wanted two things. A draft aid I could use live under a pick clock, and something for the season that helps with start and sit, waivers and trades. I deliberately didn't build my own projection model. I take projections and expert rankings and convert them into decisions for each league's real settings, then try to learn how the other managers behave.

During the season it mostly runs without me. Emails go out around 6:40 each morning from GitHub Actions. There's a gameday newsflash that only sends when games are on, a Monday recap with waivers, Wednesday waivers plus prep, and status checks late on Sunday before kickoffs. If a run fails I get an alert email with the tail of the log.

The Trade Desk is one page for all three leagues. I can shop my players, target theirs, scan for deals and read up on each manager. Offers that would lower my lineup never show up, and a fair trade has to land within 8% on market value.

A lot of this was learning where the data lies to you. ESPN pre-fills the pick slate with placeholder entries, so counting picks said the draft was finished before pick one. The player ID map I started with matched only about 38% of past picks, and ESPN's own endpoint matched all of them. One cached fetch would have stopped the live board on draft night if it failed, so now it falls back to stale data. The trade parser was wrong until the first real trade came through, because ESPN records trades as TRADE_ACCEPT entries and nothing I'd guessed matched that. I also built a playoff weeks schedule strength column and then cut it. Year to year the numbers barely correlated, so it was a confident looking column of noise.

The boring part is matching player IDs across five sources. The fun part is the emails landing every morning without me asking.

The tool is Python with uv, the trade engine is JavaScript with node tests, and it all runs on GitHub Actions. I added a Google Apps Script timer because GitHub's cron starts scheduled runs hours late on this plan. When the season ends in January I run one command to archive this year's trades, since ESPN's log forgets them within weeks.
