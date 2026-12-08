I want tickets for HYROX New York in 2027, and the sale date isn't announced yet. Every page it reads says tickets aren't released. So I had Claude start building a watcher that tells me the moment that changes. It's still in progress.

The idea is that every ten minutes it checks the official HYROX pages and two third-party ticket trackers. If any of them says tickets are on sale, has a sale date or names a venue, both our phones get a loud alert that repeats until one of us taps acknowledge. A quiet note each morning would tell me it's still alive. The watcher itself only watches and alerts. I'm the one who buys.

What exists so far is the part that reads the pages. Each of the eight sources has its own extractor that pulls out only the lines that matter, and it compares those. A changed timestamp or a new ad never counts as news. There's also code for the alert levels, a small database for what it has already seen, and tests. The test pages are real ones captured the first day, when every source said not released. The "on sale" versions are the real pages with the smallest edit that would flip them.

The first version leaned on the shop's sitemap, and that was wrong. It lists one of the seven events that are live. The full list only shows up once the page runs in a browser, so one source now opens a page in headless Chromium and reads the links from there.

The boring part is writing an extractor per page. The fun part is the alert that won't stop until someone acknowledges it.

It's Python with SQLite, and I haven't decided whether it lives on my Mac or a small server.
