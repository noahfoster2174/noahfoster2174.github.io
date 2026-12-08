My inbox had about 8,000 messages in it and roughly 1,000 of them were unread. It grew every day. I didn't want to fix it with discipline, so I had Claude help me build something that sorts mail for me and asks before it does anything I can't undo.

Every unread message now runs through an ordered set of checks, and the first one that claims it wins. Senders on my keep list stay in the inbox. Blocked senders go to the trash, which holds them for 30 days. Terms and privacy notices get filed away. Mail from senders I actually read stays put, and mail I never open gets archived. Nothing is hard deleted. Unsubscribing is its own step. The scheduled run only builds the list, and a separate command asks me before it sends anything. If a run fails, it opens a GitHub issue so I find out.

It didn't start that way. The first version was a routing table I kept by hand, 300 plus senders, with filters at delivery and automatic unsubscribes. It was wrong in ways I only noticed later. It hid a newsletter I read about 40% of the time because the table said skip the inbox. It sent unsubscribe requests to three editions of that same newsletter. And for months it processed one mailbox twice while I thought it was handling two. So we redid the approach. Decisions now come from what I actually open, and the table is one gate among several.

That version had its own bug, and it was a good one. The archive pass marked mail as read, so the tool's own actions counted as me engaging with it. We fixed that with an audit table that records what the robot did, so it can't count itself.

The boring part is the keep list and the routing table. The fun part is the daily run quietly emptying my inbox of things I never wanted.

It started as a launchd job on my Mac. Since December it runs on a GitHub Actions schedule, daily instead of weekly, and I published a cleaned up copy of the code that month. It's mostly Python, with SQLite and the Gmail API underneath. I still read my mail the same way. There's just a lot less of it.
