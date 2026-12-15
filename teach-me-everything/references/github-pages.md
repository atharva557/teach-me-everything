# Publishing to GitHub Pages

GitHub Pages gives the book a permanent public address like `https://<user>.github.io/<repo>/`, free, which works on any device.

## Before you publish

- **Ask first, every time.** Publishing makes the book public on the internet. Only push when the person has explicitly said yes in this conversation, naming GitHub Pages.
- **Check what is in it.** If the book quotes or closely reproduces their course material (textbook pages, lecture slides, a teacher's notes, past papers), tell them it may not be theirs to publish and suggest a private option (an artifact link, or the HTML file) instead. A book you wrote from public sources with citations is fine.
- **Never handle their GitHub password or token yourself.** Use an already signed-in `gh` CLI or a GitHub connector. If neither is available, give them the manual steps below.

## With the GitHub CLI (Claude Code or any shell where `gh auth status` succeeds)

```bash
bash "<skill-dir>/scripts/publish_pages.sh" <book-dir>/index.html <repo-name> [subfolder]
```

The script creates the repository if it does not exist (public, because free Pages needs a public repo on free plans), commits the HTML as `index.html` (or `<subfolder>/index.html`, so one repository can hold several books), turns on Pages from the `main` branch, and prints the address. The first deployment takes about a minute. Re-run the same command to update the book.

Several books in one repository: use one subfolder per book (`study-books` repo, subfolders `daa-unit1`, `physics-waves`), so each gets `https://<user>.github.io/study-books/<subfolder>/`.

## Manual steps (no CLI)

1. Sign in at github.com → **New repository** → name it (for example `study-books`) → Public → Create.
2. **Add file → Upload files** → drag in `index.html` → Commit.
3. **Settings → Pages → Build and deployment → Source: Deploy from a branch → Branch: main / (root) → Save.**
4. Wait about a minute; the address appears at the top of the Pages settings.

## Notes

- Progress (finished topics, flashcard schedule, test history) is saved in each visitor's own browser; nothing is sent anywhere.
- Math loads from a CDN, which works on GitHub Pages. Build with `--offline` if the book must work without internet.
