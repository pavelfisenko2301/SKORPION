# VEXS

## Cursor Cloud specific instructions

This repository is a **purely static website** (the "VEXS" landing page, content in Russian). It is plain HTML/CSS/JS with **no package manager, build step, automated tests, or linting**. There are no dependencies to install.

### Running the site (dev)

- The main page is `index1.html` (note: there is no `index.html`), so navigate to `/index1.html`.
- Serve the repo root with any static file server, then open `http://localhost:5501/index1.html`. For example: `python3 -m http.server 5501` (run from the repo root). Port `5501` matches the VS Code Live Server port in `.vscode/settings.json`.
- `footer.html` is a partial/fragment, not a standalone page.

### Notes / gotchas

- `index1.html` contains some embedded `<?php ... ?>` snippets and references a `test.js` that is not in the repo. Under a static server these produce harmless browser console errors (404 for `test.js`, a `SyntaxError` on the PHP block, and a couple of related `null` `TypeError`s). They do not break page rendering or the interactive JS (header scroll state, FAQ accordion, login/register modals all work). PHP would only execute under a PHP-capable server.
- There is no lint/test/build tooling, so there are no lint/test/build commands to run.
