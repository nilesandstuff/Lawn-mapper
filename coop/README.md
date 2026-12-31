# Co-op maintenance site

Notices, purchases, chores and polls for two houses. Its own Worker, D1 database and R2 bucket, at coop.<home domain>. It shares nothing with Lawn Mapper but the repository.

- `src/` the Worker. Pages are built on the server; `public/site.js` only confirms deletes, copies links and shrinks photos.
- `schema.sql` runs on every deploy. The site has shipped, so a new column on an old table also needs an ALTER, which `tools/prepare.mjs` does not run yet.
- `test/site.test.js` runs before every deploy.
- `.github/workflows/coop-deploy.yml` deploys when `coop/` changes on its branch.
- `first-officer.sha256` is the hash of the link that made the first officer. It does nothing once an officer exists.

This repository is public. House names, people and addresses are typed in on the site and never go in here.
