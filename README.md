# Slashtype for Sublime Text

Expand `/keyword` text snippets inline in Sublime Text 3 & 4 — synced with your Mac, Windows, VS Code, JetBrains, Slack, Gmail, Outlook, and browser snippet library.

Works offline out of the box with 20 free local snippets (no account required). Connect a Slashtype Personal or Team library whenever you want unlimited snippets synced across every editor and desktop app.

## Features

- **Inline `/keyword` autocomplete**: Type `/pr`, `/review`, `/bug`, `/standup`, or your own keywords at the start of a line or after whitespace/opening punctuation (URLs like `https://example.com/pr` and file paths like `src/review.py` are ignored).
- **Command Palette workflow**: Run `Slashtype: Expand /keyword at Caret`, `Slashtype: Insert Snippet`, or `Slashtype: Save Selection or New Snippet` without forced keybindings or context-menu clutter.
- **Developer placeholders**: Supports `{filename}`, `{selection}`, `{clipboard}`, `{date}`, and `{time}`.
- **Offline-first & private**: Local snippets stay in `~/.slashtype/sublime-snippets.json`. Optional cloud sync stores your scoped read-and-add app key in `~/.slashtype/sublime-key` with `0600` owner-only permissions (never plaintext inside `Slashtype.sublime-settings` or your project).

## Installation

### Package Control (recommended)

1. Open the Command Palette (`Cmd+Shift+P` on macOS, `Ctrl+Shift+P` on Windows/Linux).
2. Run **Package Control: Install Package**.
3. Search for **Slashtype** and press Enter.

### Manual installation

1. Download `Slashtype-Sublime.zip` from [slashtype.co/sublime](https://slashtype.co/sublime) or the latest GitHub Release.
2. Open **Preferences → Browse Packages…** in Sublime Text.
3. Extract the archive into a folder named `Slashtype`.

## Optional Key Bindings

Per Package Control guidelines, Slashtype ships with zero forced keybindings. To bind `Ctrl+Alt+/` to expand at caret, open **Preferences → Package Settings → Slashtype → Key Bindings** and copy the example binding into your user keymap.

## Privacy & Permissions

- Never scans your project, never reads unopened files, and never logs keystrokes.
- Inline completions inspect only the current line up to the caret.
- Clipboard is read locally only when an inserted snippet contains `{clipboard}`.
- Cloud sync is strictly opt-in via a revocable read-and-add app key (`https://slashtype.co/app/keys`).

## License

MIT — see [LICENSE](LICENSE).

## Sync Across Every Editor & Desktop

One Slashtype library ($39 once for up to 5 computers, or $240/year flat for 25-computer teams) syncs across [macOS](https://slashtype.co), [Windows](https://slashtype.co/windows), [VS Code / Cursor / Windsurf](https://marketplace.visualstudio.com/items?itemName=slashtype.slashtype), [JetBrains IDEs](https://slashtype.co/jetbrains), [Sublime Text](https://slashtype.co/sublime), [Neovim](https://slashtype.co/neovim), [Emacs](https://slashtype.co/emacs), [Slack](https://slashtype.co/slack), [Zendesk](https://slashtype.co/zendesk), [Intercom](https://slashtype.co/intercom), and [Gmail / Outlook](https://slashtype.co/outlook).
- **Obsidian (Desktop & Mobile):** [founden-bot/slashtype-obsidian](https://github.com/founden-bot/slashtype-obsidian) ([slashtype.co/obsidian](https://slashtype.co/obsidian))
- **Logseq:** [founden-bot/slashtype-logseq](https://github.com/founden-bot/slashtype-logseq) ([slashtype.co/logseq](https://slashtype.co/logseq))
- **More Slashtype plugins:** [SiYuan](https://slashtype.co/siyuan) · [Flow Launcher (Windows)](https://github.com/founden-bot/slashtype-flow-launcher) · [PopClip (Mac)](https://slashtype.co/download/Slashtype.popclipextz)

## Switching from TextExpander, Magical, or PhraseExpress?

- **1-click browser snippet importer (100% local, zero upload):** https://slashtype.co/import-snippets
- **January 2027 team renewal calculator:** https://slashtype.co/savings-calculator
- **Pricing:** Free for 20 snippets on 1 computer · **$39 once for life** (up to 5 Mac/Windows computers) · **$99/yr flat Team Starter** (up to 10 computers through 31 March 2027) · **$240/yr flat Team** (up to 25 computers).

### Localized Guides (日本語 · 한국어 · Deutsch · Français · Español · Nederlands)

- **日本語:** [PhraseExpress代替](https://slashtype.co/ja/phraseexpress-alternative?utm_source=github-slashtype-sublime) · [Text Blaze代替](https://slashtype.co/ja/text-blaze-alternative?utm_source=github-slashtype-sublime) · [TextExpander代替](https://slashtype.co/ja/textexpander-mac?utm_source=github-slashtype-sublime)
- **한국어:** [TextExpander 대안](https://slashtype.co/ko/textexpander-alternative-mac?utm_source=github-slashtype-sublime) · [Windows 상용구 입력기](https://slashtype.co/ko/windows-text-expander?utm_source=github-slashtype-sublime)
- **Europe:** [DE Text Blaze](https://slashtype.co/de/text-blaze-alternative?utm_source=github-slashtype-sublime) · [FR PhraseExpress](https://slashtype.co/fr/alternative-phraseexpress?utm_source=github-slashtype-sublime) · [ES PhraseExpress](https://slashtype.co/es/alternativa-phraseexpress?utm_source=github-slashtype-sublime) · [NL PhraseExpress](https://slashtype.co/nl/phraseexpress-alternatief?utm_source=github-slashtype-sublime)
