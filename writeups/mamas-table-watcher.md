Tables at Mama's Fish House were all taken for the days of our trip when I looked. So I had Claude build a watcher that tells me the moment one opens.

It checks each night of the trip for a table for two, and both our phones get a push when one shows up. I ranked a few windows, starting with a farewell dinner on the last night. A table in one of those gets a loud alert. Anything else in the range gets a quiet one. The alert link opens the booking page on the right date, and I tap the time myself. The README says it plainly: alert-only, never books. It never signs in and holds no card.

Once a day it sends a quiet note saying it's still watching. If three checks in a row fail, it tells me that too.

Claude started by capturing what the restaurant's booking page actually asks for, and the first guess at the request was wrong. Asking for five days at once got an error, so it goes a day at a time. The first alert link also just opened the booking page. We redid it so the link carries the date and party size and centers on the time in the alert. Checkout can't be linked at all. The live test broke once too, because it assumed messages arrive in the order they were sent.

The boring part is the config file with the dates and windows. The fun part is testing it and hearing both phones buzz at once.

It runs on GitHub Actions, so my laptop can be closed, and it's plain Python with push alerts. When the trip is over I delete it.
