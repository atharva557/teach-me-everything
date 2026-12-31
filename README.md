# teach-me-everything

[![GitHub stars](https://img.shields.io/github/stars/atharva557/teach-me-everything?style=flat&logo=github&color=yellow)](https://github.com/atharva557/teach-me-everything/stargazers)
[![Latest release](https://img.shields.io/github/v/release/atharva557/teach-me-everything?color=blue)](https://github.com/atharva557/teach-me-everything/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/atharva557/teach-me-everything/total?color=brightgreen)](https://github.com/atharva557/teach-me-everything/releases)
[![License: MIT](https://img.shields.io/github/license/atharva557/teach-me-everything)](LICENSE)
[![Sample book](https://img.shields.io/badge/sample%20book-read%20online-8A2BE2)](https://atharva557.github.io/book-library/books/git-github/)

[![Claude](https://img.shields.io/badge/Claude-free%20plan%20works-D97757?logo=claude&logoColor=white)](#install)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-supported-D97757?logo=claude&logoColor=white)](#install)
[![Codex](https://img.shields.io/badge/OpenAI%20Codex-supported-412991)](#install)
[![Antigravity](https://img.shields.io/badge/Google%20Antigravity-supported-4285F4?logo=google&logoColor=white)](#install)
[![skills.sh](https://img.shields.io/badge/skills.sh-listed-000000)](https://skills.sh/atharva557/teach-me-everything)
[![SkillsLLM verified](https://img.shields.io/badge/SkillsLLM-verified%20%C2%B7%20security%20scan%20passed-2EA44F)](https://skillsllm.com/skill/teach-me-everything)
[![Listed in VoltAgent claude-code-skills](https://img.shields.io/badge/listed%20in-VoltAgent%20claude--code--skills%20%2838k%E2%98%85%29-000000)](https://github.com/VoltAgent/claude-code-skills)

A skill for Claude (and for other AI tools that read skills, such as OpenAI Codex and Google Antigravity) for **studying, revision and exam prep**. Give it a topic, or your own lecture notes, PDFs, slides, syllabus or past papers, and it makes an interactive, textbook-style study book: chapters at three levels (simple, detailed and ELI5), worked examples, quizzes, flashcards, a one-page revision summary and, for exams, a timed practice test. It's one HTML file that opens on a phone or a PC, with nothing to install, and it works on Claude's free plan.

📖 **[Read a sample book](https://atharva557.github.io/book-library/books/git-github/)**, no install needed, or browse the **[whole library](https://atharva557.github.io/book-library/)**.

[![A Git book with a practice terminal on a laptop, and a chapter of an LLM book on a phone](screenshots/hero.png)](https://atharva557.github.io/book-library/books/git-github/)

Ask for *"a book on how LLMs work"*, or upload your notes and say *"help me study this"*. Claude asks a few questions first, then writes the book chapter by chapter, checks it and gives you the file.

## What a book has

- **Three explanation levels** on every page: Simple, Detailed, and ELI5 (explain like I'm 5). Readers switch with one tap.
- **Solved examples** with step-by-step solutions, from basic to hard.
- **Interactives**: graphs, sliders, calculators and step-by-step simulations (for example a sorting algorithm you can step through, or a practice Git terminal).
- **Quizzes** after every chapter that explain why each wrong answer is wrong.
- **Flashcards** with spaced repetition, so cards you know come back less often.
- **A one-page recap** of the key points and formulas.
- **Linked chapters**: "Builds on Chapter 3" chips and a topic map.
- **Cited sources** for every fact that needs one.
- **Timed test mode** for exam books, copying your real exam's pattern (sections, marks, negative marking).
- **Search** across the whole book.
- **Listen**: chapters read aloud by a voice on your own device, even offline.
- **Progress backup**: move your progress to another device, or keep a copy before you clear your browser.
- **Updates**: add chapters or questions later without making the book again; readers keep their progress.
- **Keyboard shortcuts**: press `?` in a book to see them.
- **Works offline**: one file with everything inside it, so it opens on a plane or on a slow connection.
- Light and dark mode, progress saved in the browser, and print-friendly pages.

## It asks why you're learning

A book for the night before an exam should not read like a book you read for fun. Claude asks the **purpose** first and writes to suit it:

| Purpose | What changes |
|---|---|
| **Exam** | Exam tips and traps, past-paper style questions, timed test in your exam's pattern, a "Glance sheet" |
| **Course** | Steady, complete coverage with exercises, a "Revision sheet" |
| **Interest** | Friendly explanations and stories, no exam pressure, "Challenge" problems, a "Quick recap" |
| **Work** | Practical tips and real-world cases, "Advanced" problems, a "Cheat sheet" |

Want the one-page summary called something else, like "Formula sheet"? Just ask Claude.

## Eight looks

Claude also asks which look you want, and readers can switch later in Settings.

<table>
<tr>
<td width="33%" align="center"><b>Modern</b><br><img src="screenshots/modern.png" alt="Modern look: a chapter opener with a teal chapter tab" width="100%"><br>Clean and modern</td>
<td width="33%" align="center"><b>Notebook</b><br><img src="screenshots/notebook.png" alt="Notebook look: graph paper, a highlighted handwritten title and a sticky note" width="100%"><br>Graph paper, highlighter and sticky notes</td>
<td width="33%" align="center"><b>Library</b><br><img src="screenshots/library.png" alt="Library look: a dark navy page with gold serif headings and a drop cap" width="100%"><br>Classic serif type, always dark</td>
</tr>
<tr>
<td width="33%" align="center"><b>High contrast</b><br><img src="screenshots/high-contrast.png" alt="High contrast look: a white page with a black outline and large black text" width="100%"><br>Black and white, thick outlines and larger text, for low vision or bright sunlight</td>
<td width="33%" align="center"><b>Chalkboard</b><br><img src="screenshots/chalkboard.png" alt="Chalkboard look: a green board in a wooden frame with a chalk title" width="100%"><br>A green board with chalk titles, and a whiteboard in light mode</td>
<td width="33%" align="center"><b>Newspaper</b><br><img src="screenshots/newspaper.png" alt="Newspaper look: a heavy black serif headline between thin rules" width="100%"><br>Big black headlines and thin rules, for history and current affairs</td>
</tr>
<tr>
<td width="33%" align="center"><b>Field guide</b><br><img src="screenshots/field-guide.png" alt="Field guide look: a pale green page with a specimen-label chapter tag" width="100%"><br>Leaf greens and a specimen label, for biology and geography</td>
<td width="33%" align="center"><b>Poster</b><br><img src="screenshots/poster.png" alt="Poster look: a very large black headline with a red accent" width="100%"><br>A huge headline and one strong red, for work skills and design</td>
</tr>
</table>

## Install

Reading a book is free: it's a web page, with no account and no Claude needed. Making books needs Claude, which works on the **Free plan**, or another AI tool that reads skills.

### Claude apps (claude.ai, desktop, mobile)

1. Turn on **Settings → Capabilities → Code execution and file creation**. Skills need it, on every plan.
2. Download `teach-me-everything.zip` from the [latest release](https://github.com/atharva557/teach-me-everything/releases/latest).
3. Go to **Plugins** in the sidebar → **Add** → **Upload plugin**, and pick the zip. (If your app lists skills under Settings → Capabilities instead, upload it there.)
4. Make sure it's switched on.

**On the Free plan**, start with a small book (3 or 4 topics). A full book is a lot of work for Claude, and you may hit your usage limit partway. If you do, come back to the same chat when your limit resets and ask Claude to carry on.

### Claude Code (needs a paid Claude plan or an API account)

Download `teach-me-everything.skill` (or the `.zip`, it's the same file) from the [latest release](https://github.com/atharva557/teach-me-everything/releases/latest) and unzip it into `~/.claude/skills/`, so that you have `~/.claude/skills/teach-me-everything/SKILL.md`.

### OpenAI Codex

1. Download `teach-me-everything.zip` from the [latest release](https://github.com/atharva557/teach-me-everything/releases/latest).
2. Unzip it into the `.agents\skills` folder in your home folder: `C:\Users\<you>\.agents\skills\` on Windows, `~/.agents/skills/` on Mac and Linux. Make the folder if it isn't there. You should end up with `.agents/skills/teach-me-everything/SKILL.md`.
3. Restart Codex, then type `$teach-me-everything` and your request. The questions should come as one short numbered list.

Or ask Codex to do it: "install the skill from github.com/atharva557/teach-me-everything". It uses its own installer, which puts the skill in `.codex\skills` instead; that works too. Start a new chat afterwards.

When the book is built, Codex may ask to run the browser check outside its sandbox: say yes, or the check can't find the browser.

### Google Antigravity

1. Download `teach-me-everything.zip` from the [latest release](https://github.com/atharva557/teach-me-everything/releases/latest).
2. Unzip it into `C:\Users\<you>\.gemini\config\skills\` on Windows, or `~/.gemini/config/skills/` on Mac and Linux. Make the folder if it isn't there. You should end up with `skills/teach-me-everything/SKILL.md`.
3. Restart Antigravity and ask for a book. If it doesn't pick up the skill, put the `teach-me-everything` folder in your project's `.agents/skills/` folder instead.

Both also need [Python 3](https://www.python.org/downloads/), which the skill uses to build and check each book.

### Or install with one command

If you have [Node.js](https://nodejs.org), this one line puts the skill into every tool you name:

```
npx skills add atharva557/teach-me-everything -g -a codex -a antigravity -a claude-code
```

Keep only the `-a` parts for the tools you use. It works for many other tools too: for Gemini CLI, add `-a gemini-cli`.

If it stops with `SKILLS_AUDIT_BLOCKED`, use the steps above instead. The skills.sh scanner flags how the book's built-in calculator and graph read their formulas, and that the skill can publish a book to GitHub Pages, which it only does when you say yes.

The skill is made and fully tested with Claude. It has also been tried in **OpenAI Codex** and **Google Antigravity**: a short test book in each built and passed every browser check. Those tools are newer to it, so their books may vary more, and they may skip some of the opening questions: please [report](https://github.com/atharva557/teach-me-everything/issues) anything that doesn't work.

### Then ask for a book

> Make me a study book on operating system scheduling. I have a university exam next week.

> I'm curious how rockets reach orbit. Make me a book for fun.

> Here are my lecture slides, help me study this.

In the Claude apps, Claude builds the book in its own sandbox: nothing to install on your computer. In Claude Code and the other command-line tools, you need Python 3.

## Sharing a book

Claude asks where the finished book should go, and you can pick more than one:

- **The HTML file**: one `.html` file to keep, or send on WhatsApp or by email.
- **A link in Claude**, where the app can publish one.
- **A public link on GitHub Pages**, using the skill's script (`scripts/publish_pages.sh`).
- **The open [Study library](https://atharva557.github.io/book-library/)**, where anyone can find and read it. Claude opens a pull request to [book-library](https://github.com/atharva557/book-library) for you. This is only for books written from public sources, not from your course material.

Nothing goes public without a second yes from you, after Claude shows you the exact address.

Each book has a small "Made with teach-me-everything" link in its menu and on its home page, so readers can find the skill. If you would rather not have it, ask Claude to leave it out.

## Updating a book

A book isn't frozen. Upload its HTML file to Claude, in any chat (even a new one, or a book someone sent you), and ask for the change:

> Add a chapter on dark mode after the colour chapter.

> Add 5 more questions to chapter 3.

> My syllabus dropped recursion, take it out.

Claude gets the source back out of the file, changes only what you asked, and rereads every chapter that builds on it to check it still holds. You get the book back under the same file name. Readers keep their progress, and the home page shows a short "What's new" note so anyone with the old copy can see what changed.

## The Study library

[atharva557.github.io/book-library](https://atharva557.github.io/book-library/) is an open library of books made with this skill, grouped by subject, with search. Read any of them in the browser, or add your own: see its [CONTRIBUTING guide](https://github.com/atharva557/book-library/blob/main/CONTRIBUTING.md), which needs only a browser.

## Privacy

Books have no tracking and no accounts. Progress and flashcard history stay in the reader's own browser, unless the reader saves a backup. Listen uses only voices stored on the device, so no text is sent anywhere.

A book also works **without internet**. Its fonts and formulas are inside the file, and it asks no other site for anything when you open it. A book is usually 1 to 1.5 MB. If you want a smaller file, ask Claude to load fonts and formulas from the web instead (Google Fonts and the jsDelivr CDN).

## For developers

```
teach-me-everything/
  SKILL.md                 what Claude follows to write a book
  assets/template.html     the book engine (one file: HTML, CSS, JS)
  assets/katex/, fonts/    math rendering and fonts that go inside each book
  scripts/build.py         checks the content and builds the book
  scripts/unpack.py        gets the source back out of a built book
  scripts/guard.py         keeps an update to what was planned and protects readers' progress
  scripts/check_book.py    opens every page in a headless browser to catch errors
  scripts/publish_pages.sh publishes a book to GitHub Pages
  references/              intake questions, content format, widgets, subject guides
  examples/                a small sample book
```

A book's content is plain JSON (`book.json` plus one file per chapter) and is checked by `build.py`: broken links, missing citations, wrong answer keys and too few examples are errors, not surprises later.

`check_book.py` is optional and needs Playwright:

```
pip install playwright
python -m playwright install chromium
python scripts/check_book.py path/to/index.html
```

It opens every page at desktop and phone sizes, at every explanation level, and reports anything that needs the internet, JavaScript errors, broken interactives, pages wider than a phone screen, diagram text too small to read, formulas that failed to render, and text that is hard to read in any of the eight looks, light or dark. It also takes a test, and tries search, reading aloud, backup and shortcuts. Add `--no-contrast` to skip the slower readability check.

To run the unit tests: `python -m unittest discover -s tests`. Set `TME_SKILL` to a folder to test another copy of the skill.

## Note on content

Books are written by AI from the sources it cites. They can contain mistakes. Check anything important against the sources, and only publish books made from material you have the right to share.

## License

MIT. See [LICENSE](LICENSE).

The skill also carries work by others, under their own licences: [KaTeX](https://katex.org) (MIT, `assets/katex/LICENSE`) and trimmed fonts from [Google Fonts](https://fonts.google.com) (SIL Open Font License, `assets/fonts/OFL.txt`).
