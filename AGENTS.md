# AGENTS.md

Data files that the rotki app downloads at runtime. `main` is what released apps and the
website show. `develop` is only visible to development versions of the app. Merging to
`main` publishes to users, so check every value before opening a PR.

## Layout

- `messages/`: CTAs for the welcome screen and dashboard. Schema in [messages/README.md](messages/README.md).
- `updates/`: versioned data updates, indexed by `updates/info.json`.
- `airdrops/`: airdrop data. See the [airdrop guide](https://docs.rotki.com/contribution-guides/contribute-as-developer.html#add-a-new-airdrop).

## Checks

CI (`.github/workflows/verify.yml`) runs the tests. Run them from the repo root:

```bash
uv run --no-project --with-requirements requirements.txt pytest tests
```

`tests/test_nodes.py` contacts live RPC endpoints, so it needs network access.

## CTA messages

Always branch from `main` and target `main`. A CTA merged to `develop` does not reach
users, and `develop` can hold an older copy of these files. Changes are merged back in
the order `main` -> `bugfixes` -> `develop`.

Update both `messages/dashboard.json` and `messages/welcome.json`, and remove expired entries.

### Who sees it

- New subscriber promotions: set `"target": "free"` on the dashboard message, so premium
  users do not see it.
- Donation rounds (Giveth, Octant, Gitcoin): no `target`. Everyone can donate. When
  replacing a promotion with a donation round, remove the `target` it had.
- The key is `target`, never `free_user_only`. The app ignores unknown keys without an
  error, so a wrong key shows the message to everyone.
- Only the app's dashboard applies `target`. The website shows every dashboard message and
  `welcome.json` does not support the key, so promotion text must say who it is for.
- On phones the website shows only `message_highlight` and the action text, so those two
  must make sense without `message`.

### Where the messages are read

When changing fields or the schema in `tests/test_messages.py`, compare with the code that reads them:

- App: `frontend/app/src/modules/core/messaging/dynamic-messages.ts` in `rotki/rotki`. One
  invalid message makes the app discard the whole file.
- Website: `backend/internal/api/messages/handler.go` and
  `packages/website/app/types/dynamic-messages.ts` in `rotki/rotki.com`. Only
  `dashboard.json` is used, and changes take up to 15 minutes to appear.

### Dates

- Take the exact start and end times from the organiser, not only the calendar dates, and
  convert them to UTC epoch seconds. A round that closes "January 10, 11:59pm Hawaii time"
  ends on January 11 at 09:59 UTC.
- Convert the timestamps back to dates to check them. Commands are in `messages/README.md`.

### Links and icons

- For a donation round, link to rotki's own project page in that round, not to the
  platform's homepage. Open the link and confirm it shows rotki and the right round.
- Icons must be SVG files in `messages/`, linked through
  `https://raw.githubusercontent.com/rotki/data/main/messages/`.

## Versioned updates

- A new `updates/<type>/vN.json` also needs `latest` raised to `N` in `updates/info.json`.
- If the data needs a newer app, add a `min_version` for that version under `limits`.
- The app applies each version once per user. Editing a version that users already applied
  does not reach them, so put the change in a new version.

## Commits and PRs

- Keep commits focused and titles at most 50 characters. For non-trivial changes, add a body
  after a blank line describing what changed and why.
- When an AI agent creates or amends a commit, append exactly one of each trailer, separated from
  the commit body by a blank line. Use the model selected in the current session and the actual
  harness name/version from runtime metadata. If either cannot be verified, ask before committing;
  don't infer it from a configured default.

  ```text
  LLM-Model: <provider>/<model-id>
  Harness: <harness-name> <version>
  ```

- Do not add AI `Co-Authored-By` trailers to commits or PRs.
