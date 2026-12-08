I wanted one place where two people could plan the week's dinners and end up with a grocery list. So I had Claude build a meal planner we could both open.

Each of us writes down what we feel like eating that week. Claude reads both lists, plus the recipes we already have and whatever is already planned, and suggests five to seven dinners. It leans on Trader Joe's, since that's where we shop. Each suggestion comes back as a full recipe with times, macros and ingredients. Once the meals are picked, the app adds up the ingredients into one shopping list with checkboxes.

Two small things went wrong. I told Claude to return only JSON, and it wrapped the JSON in code fences anyway, so there's a bit of code that strips them off. And when two recipes list the same ingredient in different units, the shopping list just keeps the first one. We never fixed that.

The boring part is the recipe and ingredient tables. The fun part is a suggestion landing as a finished recipe I can drop into the week.

It's FastAPI and SQLite under a React front end, and it ran on my laptop. It's a single commit from March 2026 and it stopped there.
