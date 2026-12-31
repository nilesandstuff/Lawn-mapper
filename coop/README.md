# Co-op maintenance site

Notices, purchases, chores, polls, problem reports and a ranked vote on future projects for two houses. Its own Worker, D1 database and R2 bucket, at coop.<home domain>. It shares nothing with Lawn Mapper but the repository.

- `src/` the Worker. Pages are built on the server; `public/site.js` only confirms deletes, copies links and shrinks photos.
- `schema.sql` and then `migrations.sql` run on every deploy. A new column on an old table goes in both.
- `src/mail.js` is all the email, through the Resend account Lawn Mapper signs people in with, so the two share its daily limit. The summary goes out at 7 am Eastern to anyone with something new; high priority posts go out as they are saved.
- `test/site.test.js` runs before every deploy.
- `.github/workflows/coop-deploy.yml` deploys when `coop/` changes on its branch.
- `first-officer.sha256` is the hash of the link that made the first officer. It does nothing once an officer exists.

This repository is public. House names, people and addresses are typed in on the site and never go in here.
