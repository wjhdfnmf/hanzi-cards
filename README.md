# Hanzi Cards (汉字卡)

A desktop app for learning Mandarin Chinese (Simplified): flash cards with spaced repetition, spoken
answers checked on your own computer, graded reading, a dictionary and statistics. Free and open
source, for Windows, macOS and Linux, with an iPhone app built from the same code (not yet in the App
Store). Your cards, recordings and study history stay on your computer.

![Studying in the Indigo theme: a card's answer, with each character and its pinyin coloured by tone, and the Wrong / Right buttons](docs/images/study.png)

## Download

**[Get the latest release](https://github.com/wjhdfnmf/hanzi-cards/releases/latest)**

| | File | Notes |
|---|---|---|
| Windows 10/11 | `Hanzi.Cards_<version>_x64-setup.exe` | Installs for your account, no administrator prompt. Not code-signed: *More info → Run anyway* |
| macOS 13+ | `…_aarch64.dmg` (Apple Silicon), `…_x64.dmg` (Intel) | Signed and notarized by Apple: opens with a double-click |
| Debian, Ubuntu, Mint | `…_amd64.deb` | `sudo apt install ./Hanzi.Cards_<version>_amd64.deb` |
| Fedora, openSUSE | `…x86_64.rpm` | `sudo dnf install ./Hanzi.Cards-<version>-1.x86_64.rpm` |
| Arch | [`packaging/arch`](packaging/arch) | `makepkg -si` |
| Any Linux | `…_amd64.AppImage` | `chmod +x`, then run it |

Nothing else is needed to start: the dictionary ships with the app, and the first start makes a small
sample deck and a short story written with its words. Speech models, the built-in voice and extra fonts are downloaded from inside the app if
and when you want them. The AI tutor is optional and needs your own Anthropic API key.

## A look around

<p>
  <img src="docs/images/study-setup.png" width="49%" alt="The Study page before a session, in the Imperial theme: what to study, decks, tags, card directions and session size">
  <img src="docs/images/study-question.png" width="49%" alt="A card's question in the Lantern theme">
  <img src="docs/images/decks.png" width="49%" alt="Decks &amp; Cards in the Slate theme: the starter deck's twelve words with tone-coloured characters, tags, status and next review">
  <img src="docs/images/reading-story.png" width="49%" alt="The starter story open in the Pine Forest theme, with a cloth-and-gilt banner and its key vocabulary">
  <img src="docs/images/dictionary.png" width="49%" alt="Dictionary search results in the Moon Night theme">
  <img src="docs/images/themes.png" width="49%" alt="The theme picker: sixteen themes in three groups">
</p>

![Statistics in the Indigo theme: what the figures mean in a few sentences, the headline numbers, time studied by day, card progress and activity](docs/images/statistics.png)

<sub>The screenshots show a new install with what it comes with (the twelve-word starter deck and one
short story), after two short study sessions.</sub>

## On iPhone

![Hanzi Cards on an iPhone: the Study page, a card's answer, the starter deck, a story with a word's note open, and Statistics](docs/images/iphone/overview.png)

The same app runs on an iPhone, from the same code. **It is not in the App Store yet**: for now it
is built with Xcode and put on your own phone ([docs/building-for-iphone.md](docs/building-for-iphone.md)).

- **Everything you study with**: decks and cards, the study session with all its directions,
  Reading with word notes and key vocabulary, the dictionary, statistics, and all sixteen themes,
  laid out for a phone (a narrow rail for the pages, lists that open into detail screens).
- **Apple's own speech**: Chinese voices for reading aloud, and spoken answers checked by the
  phone's speech recognition, on the device.
- **LINK** (Settings › LINK): pair the phone with your computer and it syncs by itself when the app
  opens, after a study session and when you leave it, so a session on the train is on the computer
  when you sit down. A phone is always a client: the shared copy lives on a computer or a server.
- **Siri**: "Start studying" opens a session.
- **Not on the phone, for now**: the AI tutor, Whisper and tone checking by pitch, the built-in Kokoro
  voice, and choosing files and folders for your data (backups and restore are there).

![The iPhone app in six of its themes](docs/images/iphone/themes.png)

## Contents

[On iPhone](#on-iphone) · [What it does](#what-it-does) · [Keeping devices in step](#keeping-your-devices-in-step-link) · [Stack](#stack) · [Data safety](#data-safety) · [Security](#security) ·
[How tone checking was built and measured](#how-tone-checking-was-built-and-measured) ·
[Develop](#develop) · [Layout](#layout) · [Licence](#licence)

## What it does

### Cards and decks

- **Cards** with characters, pinyin, English meaning, notes and tags, organised into **nested decks**
  (e.g. Class › Class 9; a deck includes its subdecks when listing, studying and exporting; one button
  collapses or expands them all)
- **Duplicates**: the same word can be in several decks but is studied once, with progress shared
  between the copies (a copy added later takes it up too), and counted once in the due and new counts; the editor warns about duplicates, and imports skip same-deck duplicates and
  ask before adding words that are already in other decks. In the card list a word that several decks
  hold with the same pinyin and meaning is one row (a chip says how many other decks have it, and
  editing the row keeps the copies the same); copies that differ are listed separately, and "Show
  copies" lists every card
- **Fast card entry**: type pinyin in the characters field and pick from a ranked list, like an input method
  (`nihao` → 你好, `woaini` → 我爱你; add a tone number to narrow: `ni3`). Pinyin and meaning fill in from the
  dictionary and update as you add characters. In the pinyin field, a digit after a syllable sets its tone
  (`ni3` → `nǐ`, `5` = neutral)
- **HSK tags**: new cards are tagged with their HSK 3.0 level (2026 syllabus, with the 2021 lists filling gaps;
  combinations of list words get the highest level of their parts). The cards table sorts by any column
- **Pleco flashcards** (`.xml`): import categories as (nested) decks (re-importing an updated file skips cards you
  already have; pinyin is checked against the dictionary, with Pleco's reading choosing between readings),
  and export any deck back to Pleco (decks become categories, pinyin as tone numbers)
- **CSV/TSV import & export** (also works with Anki and Pleco text exports); a 6th `deck` column holds
  the subdeck path, e.g. `Class 9` or `Lesson 1/Food`. Every file format the app reads and writes is
  described in [docs/import-formats.md](docs/import-formats.md)

### Studying

- **Study** with FSRS-6 spaced repetition. Pick decks, tags, mode (due & new / new only / cram / difficult), session size, and directions:
  characters → meaning, meaning → characters, listening, and **speaking**: say the answer and it is checked
  by speech recognition, either Windows' built-in Mandarin recognizer or OpenAI Whisper run locally
  (downloaded in Settings). Audio never leaves the computer. Optionally, the pitch of your voice decides
  between words that differ only in tone (妈 mā / 马 mǎ), which Whisper on its own tends to miss
  (see [How tone checking was built and measured](#how-tone-checking-was-built-and-measured)).
  While studying: **Back** returns to the card just answered and takes its answer back; *Show answer*
  stays in place as *Hide answer* with Wrong / Right below it; Space shows or hides, 9 or 1 is wrong,
  0 or 2 is right; the counter says how many cards are answered and how many will come round again
- **Voices**: words, stories and the tutor are read aloud by the system's Chinese voice. Where there
  is none (most Linux installs), or if you prefer it, Settings › Audio downloads a built-in voice
  (Kokoro, 147 MB, Chinese and English) that runs on the computer itself, with its own volume setting. With no voice at all, the
  speaker buttons are switched off and say why. The options that were weighed are in
  [docs/tts-options.md](docs/tts-options.md)
- **Tone colours** for characters and pinyin
- **Pictures** (off by default): a picture of the word with its answer, from a picture pack added in
  Settings › Studying. How packs are made is in [docs/pictures.md](docs/pictures.md)

### Reading and the dictionary

- **Reading**: stories in nested collections (type them, or import text files or a whole folder), shown as
  a plain list or as book covers (illustrated, cloth & gilt, thread-bound 线装, or poster: Settings › Reading), with
  bookmarks and a full-screen view; **Read aloud** reads a story a sentence at a time and marks the
  sentence being read (and the word, where the voice reports it), starting from the selection or from a
  word you clicked; **Pause** and **Resume** hold a reading where it is; on a computer, with your own MiniMax API key, a story can be read in a MiniMax voice: its sentences are made into sound once (the cost is shown first, for one story or for all of them) and then played from files in the app's data folder, from any sentence, with each word marked as it is said; the voice, its speed and its feeling are chosen and tried in Settings › Audio, where **Lock in** keeps to voices that already have sound made, so that nothing more is charged; stories can be marked as read, which shows on their covers; a word that isn't a card yet can be made one from its hover note; export a
  story or a whole collection as plain text files, to keep or to share with other learners (importing
  them gives the same stories back); click a word for its pinyin and meaning; choose the typeface (free Chinese fonts can be downloaded), size and
  spacing. Stories are kept in a database of their own
- **Dictionary**: CC-CEDICT (~120k entries), searchable by characters, pinyin (with or without tones) or English; one click adds a word as a card. The card editor auto-fills pinyin and meaning from it

**Getting a MiniMax key (for stories read in a MiniMax voice).** MiniMax is a paid service, used with
an account and a key of your own:

1. Make an account at <https://platform.minimax.io/>.
2. Add money to it: *Billing › Balance*. This is pay-as-you-go: speech is charged by the character
   (the app shows an estimate before anything is made). When this was written the smallest amount
   that could be added was $25.
3. Make a key: *API Keys › Create new secret key* (the pay-as-you-go kind, not the subscription key
   of the M Plan).
4. In Hanzi Cards: Settings › Audio › *Stories read aloud by MiniMax*, paste the key and press
   **Check & save**. The key is kept in the system keychain.

A key from `platform.minimax.io` is for MiniMax's international service, which is what the app uses
unless *MiniMax service and voice ID* in the same place is changed to the mainland China one.

### AI conversation tutor

- **AI conversation tutor** (optional, needs your own Anthropic API key): a spoken role-play with Claude
  built from your decks' words. Speak (Whisper, on this computer) or type; it answers aloud, notes which of
  your words you used correctly, suggests new words, and at the end records reviews and adds cards. Each
  conversation can be tuned (level, corrections, English, reply length…), typing has a built-in pinyin
  keyboard, and Settings keeps a record of what the tutor has cost

### Statistics

- **Statistics** for all decks or one, over the last week, month, quarter, year or all time. The
  simple view has the headline figures (time studied, reviews, how much you remembered against your
  target, new words, streak, what is due), a few sentences on what they mean, time or reviews over
  time, card progress, an activity heatmap and a 30-day forecast. The advanced view adds progress by
  HSK level and by deck, true retention for young and mature words, how you answered, when you study
  (by hour and weekday), time by study direction, how long memories last and how hard words are, and
  the words you forget most. Settings › Your data can start the statistics over (after a backup;
  cards and their due dates stay). Time with a story open or in a tutor conversation is counted with flashcard time (only while the
  window is in front and in use)

### Keeping your devices in step (LINK)

Cards, decks, study progress, statistics and stories can be kept the same on several computers and
on an iPhone (the iPhone app is built from this code with Xcode; it is not in the App Store). Nothing goes through anyone else's service: one of your own
devices, or a small server program you run yourself, holds the shared copy.

- **Set-up** is in a console: Settings › **LINK**, at the bottom of the list. On the device that
  will hold the shared copy type `host`; it shows a pairing code. On each other device type
  `join <address> <code>`. `ip` lists the host's addresses, `ping` checks the connection, `status` and
  `help` say the rest.
- **Syncing** is one step, `sync` in the console or the button that appears above "Collapse" in the
  side bar: what is new here goes out, what is new elsewhere comes in. The side bar also shows a
  light for the connection, and on the host a switch to stop or start listening. Every device
  **syncs by itself** when the app opens, when a study session ends and when it closes, and the host
  also when another device leaves changes, so the host is always up to date (Settings › Your data, or
  `auto off` in the console, turns that off). Nothing is merged in during a study session.
- **When two devices both changed something**, the latest of each is kept: the most recent edit
  of a card or story, every answer from every device, the schedule from whichever device reviewed a
  word last, and each device's own reading time. Deleted things stay deleted unless they were edited
  afterwards. The same deck or story made separately on two devices becomes one.
- **Safe by construction.** The data is encrypted on the device (XChaCha20-Poly1305) before it
  leaves, so the host only stores a sealed box; the connection is TLS 1.3 to a certificate pinned by
  the pairing code; the keys are kept in the system keychain. Before anything from another device is
  written in, both databases are checked and backed up, and a sync is refused, with a message saying
  why, if the other side's data is from a newer version of the app (update this device first) or the
  clocks disagree by more than five minutes.
- **A server on its own**: `hanzi-sync-server`, for a computer that is always on. Releases carry
  it for Windows, Linux and macOS (or `cargo build --release` in `sync/`). It never has the key to the
  data it stores.

The pairing code is a password: anyone who has it can read and change your cards.

### Your data, language and looks

- **Your data** (Settings): shows which database files hold your cards and your stories; back them up, save
  a copy anywhere, or switch to a backup or a database from another computer. The app also backs up by
  itself, in a folder of its own that it keeps tidy. See [Data safety](#data-safety)
- English interface by default, Simplified Chinese optional; light and dark themes, and 16 illustrated
  ones in three styles (soft & floral, bold & deep, calm & classic), each with light and dark choices

## Stack

| Layer | Tech |
|---|---|
| Shell | [Tauri 2](https://v2.tauri.app) (system webview: WebView2 / WKWebView / WebKitGTK) |
| Core | Rust: `rusqlite` (bundled SQLite), FSRS-6 scheduler, CC-CEDICT parser/search |
| Speech | Whisper through `candle` (speech recognition), the app's own pitch tracker for tones, `sherpa-onnx` for the built-in voice |
| UI | Svelte 5 + TypeScript + Vite |

Data lives in three SQLite files in the OS app-data folder (`com.hanzicards.app/`):

| File | Holds | Backups |
|---|---|---|
| `hanzi-cards.db` | cards, decks, study progress, settings, the tutor's spending record | `backups/decks` |
| `stories.db` | Reading: stories and collections | `backups/reading` |
| `dictionary.db` | CC-CEDICT (about 25 MB) | none needed: it is made again from the copy that ships with the app |

## Data safety

Your cards and stories are the one thing the app can't make again, so they are guarded in layers:

- **One program at a time.** Only one copy of the app runs (starting it again brings the open window
  forward), and it holds its two databases exclusively: no other program can open them while it runs,
  and if another program already has one, the app says so and waits rather than sharing the file.
- **Every change goes straight into the database file.** The cards and reading databases use SQLite's
  rollback journal with full sync, not a write-ahead log: there is no second file holding recent work
  that could be lost or get out of step with the first. (The dictionary, which can be rebuilt, does use
  a log, so the app keeps reading it while it is being updated.)
- **Checked at every start.** A database that fails SQLite's integrity check is never opened, upgraded or
  studied on. The app opens on a recovery page instead, where a backup can be put in place; the damaged
  file is kept, untouched, in a `damaged-<time>` folder.
- **Backups, verified.** Each backup is read back and checked before it counts; a failed one is
  removed, not left looking like a backup. Yours and the app's are kept apart (below).
- **The dictionary is separate.** It is five times the size of everything else and holds nothing of yours,
  so it has its own file: card backups stay small (a megabyte or two), and a damaged dictionary is simply
  thrown away and rebuilt.
- **One version at a time.** Data that a newer version of the app has upgraded is not opened by an
  older one: it says which version is needed and changes nothing. (Versions before 0.4.0 didn't check;
  data upgraded by 0.4.0 or later stops them at start-up with the same message.)
- **Tests never touch the real files.** The benchmark tests that need a learner's cards work on a private
  copy (`db::open_copy`).

### Backups and their cleanup

| | Where | Made | Kept |
|---|---|---|---|
| Your backups | `backups/decks/`, `backups/reading/` | when you press **Back up now** | until you delete them (Settings › Your data has a Delete button for each) |
| Daily | `auto/` inside those folders | at the first start on each day the app is used | one for each of the last 7 days of use, then one a week (the newest of that week) for the 4 weeks before |
| Before an update | `auto/` | the first time a new version starts, before it changes anything | the last 3 |
| Replaced by switching | `auto/` | when you switch to another database | the last 3 |

The app only ever deletes files in `auto/`, and only as the table says: each time it makes an automatic
backup it removes the ones of the same sort that are no longer kept. So automatic backups can't pile
up: at most 17 per database, about 1.6 MB each for 14,000 cards (the dictionary isn't in them), a few
tens of megabytes in all. Nothing is cleaned up while a database is failing its check. Automatic
backups made by earlier versions, which sat among your own, are moved into `auto/` at the first start
and then follow the same rules.

## Security

- The page shows everything you type or import as plain text (it never builds HTML from it), and a
  content security policy lets it load and run only the app's own files and talk only to the app.
- Every database query passes values as parameters. Text is stored without control characters and within
  generous length limits; imported files are size-limited before they are read; the page can save only
  the settings the app knows (`src-tauri/src/input.rs`).
- CSV exports mark cells that a spreadsheet would run as a formula (`=…`, `@…`) as text; importing the
  file takes the mark off again.
- The Anthropic API key is kept in the system keychain, never in a file. Speech is recognised on this
  computer; recordings are not written to disk (only in debug mode, for checking recognition).
- Downloads (dictionary, Whisper models, the built-in voice, fonts, NVIDIA's libraries) use HTTPS
  with time limits. NVIDIA's archives and Whisper's model weights are checked against the SHA-256
  their publishers give, the built-in voice against a SHA-256 fixed in the app, and a download that
  is cut short or doesn't match is thrown away.

## How tone checking was built and measured

Whisper writes down the likeliest word, so a learner who says mǎ for mā is usually "heard" as
having said the right one. The app therefore tracks the pitch of the voice itself (`tones.rs`) and
uses it to choose between words that differ only in tone (`tone_check.rs`; Settings › Speech
recognition › *Use pitch to tell tones apart*). Two sets of recordings, neither of them in this
repository or in the app, were used to build and check that. The full record, with every figure
and what was tried and dropped, is in [docs/tone-recognition.md](docs/tone-recognition.md) and
[docs/native-tone-recordings.md](docs/native-tone-recordings.md).

**Tone Perfect** (Michigan State University; citation under [Licences of data](#licences-of-data)):
9,839 studio recordings of single syllables, 410 syllables in each of the four tones, said by six
native speakers (three women, three men). It was requested through the project's form. It was used
for:

- **A benchmark with speakers the code had never been tuned on.** The first version, tone shapes
  taken from textbook pitch levels with no data at all, scored 83%; half of all 4th tones were
  heard as 1st tones.
- **Finding and fixing what was wrong**, each change kept only if the score rose: counting the
  creaky, pitchless end of a falling tone as the bottom of the voice (4th tones 49% → 75%), the
  size of a syllable's fall and rise, and its length against the speaker's usual (4th tones are
  about 62% as long as the speaker's median, 3rd tones 125%). Together: 91.5%.
- **Fitting a small classifier** (softmax regression on a syllable's five pitch points, its fall,
  rise and length). Judged the fair way, each speaker by a model fitted to the other five, it
  scores 97.1% alone. The app blends it with the tone shapes for a syllable said on its own:
  95.4% on unseen speakers, 4th tones 79% → 90%. The weights that ship in the app (76 numbers in
  `tones.rs`, `TONE_MODEL`) were fitted to all six speakers; no recording ships.
- **Showing that Whisper can't judge tones**: asked which of four characters a syllable was, it was
  right 47% (Small) to 53% (Large-v3 Turbo) of the time, where chance is 25%. With the pitch added,
  answers ending on the tone actually said went from 34% to 88% (Small) in an end-to-end test on
  ten cards.
- **Sizing calibration**: a speaker's range taken from only the four tones of "ma", as Settings ›
  *Calibrate tone detection* does, gives 94.1% against 96.6% from all their recordings.

**speaker1**: one native speaker reading the project's own sheet
(`docs/tone-recordings/speaker-sheet.pdf`) into a phone at home, with consent: 284 clips. 80 single
syllables and 47 two-syllable words, each at a careful and at an everyday speed, 20 words with one tone
said wrong on purpose, and 10 sentences. It is the check that Tone Perfect can't give: an
everyday voice, a plain microphone, and tones inside words. It was used for:

- **Tones in words**, which Tone Perfect doesn't have. The first run got 61% of syllables in words
  right; finding syllables through creak, allowing only the low "half third" tone before another
  syllable, and counting pitch height half as much in words (pitch drifts down through a phrase)
  brought that to 75%.
- **A brake on over-fitting to studio voices.** The learned classifier alone was better on Tone
  Perfect and worse on speaker1 (it took low 3rd tones that never rise for 4th tones), and in words
  it was worse at every weight. That is why the app blends it instead of switching to it, and
  only for a syllable said alone. Other changes that helped one set and hurt the other were dropped.
- **Knowing what is still wrong**: 2nd tones heard as 3rd, because this speaker's 2nd tones start low
  and rise late. At everyday speed single syllables hold at 90% right, and syllables in words drop from
  73% to 66%. Sentences can't be judged yet: the syllables aren't found reliably in running speech.

What this doesn't cover: one home-recorded speaker is a small sample; the words recorded with a
wrong tone on purpose still have to be listened to and labelled (the speaker did not always say the
tone that was asked for), so how often a wrong tone is let through is not measured; and there are no
labelled learner recordings. The effect of the new classifier on
the combined Whisper + pitch judgement hasn't been measured either. Tone Perfect came without a
licence text, and whether weights fitted to it may be distributed has not been confirmed with its
authors.

To repeat the measurements with your own copy of the data: "How to re-run the measurements" in
[docs/tone-recognition.md](docs/tone-recognition.md).

## Develop

Prerequisites: Rust (stable), Node.js 20+, and the [Tauri platform prerequisites](https://v2.tauri.app/start/prerequisites/)
(Windows: MSVC C++ build tools + WebView2; Linux: `webkit2gtk-4.1`, `libayatana-appindicator3` etc.; macOS: Xcode command line tools).

```bash
npm install
npm run tauri dev      # run the app with hot reload
npm run tauri build    # produce installers in src-tauri/target/release/bundle
npm run check          # type-check the front end
cd src-tauri && cargo test   # Rust unit tests (scheduler, cards, study, stats, dictionary, data safety, input checks…)
```

### Checks on every change

`.github/workflows/ci.yml` runs on every push to `main` (and on pull requests): the page's type
check, the sync crate's tests, the app's tests on Linux, Windows and macOS, and a compile of the app
for iPhone. It is what lets work on one platform go on without quietly breaking another: a change is
ready when all of them are green. Code that only one platform has sits behind `#[cfg(...)]` in Rust
and behind `device` checks in the page, never in a branch of its own for long.

### GPU (optional, NVIDIA)

With the CUDA Toolkit installed, `scripts/dev-gpu.ps1` runs the app with Whisper on the graphics card
(`--features gpu`); a spoken answer then takes about 0.2 s instead of 1-3 s. See `docs/gpu-whisper-plan.md`.
Run this way, the app never touches your real data: it runs as `com.hanzicards.app.dev`, on a copy of
your cards and stories that the script makes afresh at every start (and that has no LINK set up).

### Windows installer

```powershell
scripts\dev-gpu.ps1 build    # -> src-tauri\target\release\bundle\nsis\Hanzi Cards_<version>_x64-setup.exe
```

The installer (NSIS, per-user, English or Simplified Chinese) contains the app and CC-CEDICT, which is
imported on first start (into `dictionary.db`). Nothing personal is in it: a new install starts with
the 12-word sample deck "Getting Started" and one short story written with those words (新朋友), both
made by the app itself. It is
built with GPU support but runs on the processor by default; nothing large is bundled:

- **Whisper models** are downloaded from Hugging Face in Settings › Speech recognition. The Study page
  offers the one that suits the computer, once: Large-v3 Turbo on a working graphics card with 3 GB or
  more of its own memory (Small on a smaller card); on the processor, Small with 8 or more cores and
  8 GB of memory, Base on a more modest computer, Tiny on a very weak one. Settings says why.
- **NVIDIA's libraries** (cuBLAS, cuBLASLt, cuRAND; about 505 MB from NVIDIA's official redistributable
  archives, SHA-256 checked) are offered in Settings only when an NVIDIA card is found. The app
  delay-loads them, so it starts and works without them on any PC.
- **The built-in voice** (Kokoro, 147 MB) is downloaded in Settings › Audio.

Building it needs the CUDA Toolkit and Visual Studio C++ build tools (the script finds them); the
plain `npm run tauri build` makes a CPU-only installer.

**Signing.** The installer is not signed, so Windows SmartScreen warns on first run ("Windows
protected your PC"; More info › Run anyway) and Smart App Control on Windows 11 may block it. To sign
it, get a signing identity (Microsoft's Artifact Signing, about $10 a month, or an OV certificate
from a certificate authority) and give Tauri the command or certificate in `tauri.conf.json` under
`bundle › windows` (`signCommand`, or `certificateThumbprint` + `digestAlgorithm` + `timestampUrl`):
see [Tauri's Windows signing guide](https://v2.tauri.app/distribute/sign/windows/). Signing shows
your name as the publisher and lets reputation carry from one release to the next; it does not
remove the warning for a brand-new publisher on day one (Microsoft's
[SmartScreen notes](https://learn.microsoft.com/windows/apps/package-and-deploy/smartscreen-reputation)).
Only the Microsoft Store avoids the warning entirely.

### macOS

`.github/workflows/macos.yml` builds disk images for Apple Silicon and Intel on GitHub (Actions ›
macOS build › Run workflow, with a release's tag to add them to that release; or
`gh workflow run macos.yml --ref main -f tag=v<version>`). They are signed with a
Developer ID certificate and notarized by Apple (the workflow does both when the repository has the
signing secrets, and builds ad-hoc signed without them), so they open with a double-click.
Version 0.4.1 was tested on a Mac by hand (2026-11-14) and works; see [docs/building-for-mac.md](docs/building-for-mac.md).

### Linux packages

```bash
npm run tauri build -- --bundles deb,rpm,appimage
```

This makes a `.deb` (Debian, Ubuntu, Mint), an `.rpm` (Fedora, openSUSE) and an AppImage (any
distribution) in `src-tauri/target/release/bundle/`. On Ubuntu, building needs `build-essential
pkg-config file libssl-dev libwebkit2gtk-4.1-dev libayatana-appindicator3-dev librsvg2-dev libxdo-dev`.
They can be built on Windows inside WSL (Ubuntu).

**Arch Linux:** `packaging/arch/PKGBUILD` (`hanzi-cards-bin`) repackages the release's `.deb`:
`cd packaging/arch && makepkg -si`. The AppImage also runs on Arch. (The PKGBUILD names the last
published release; it is updated, with the new checksum, once a release's `.deb` is on GitHub.)

Chinese characters need a CJK font (`fonts-noto-cjk` on Debian/Ubuntu, `noto-fonts-cjk` on Arch);
the `.deb` and `.rpm` recommend one, and desktop installs usually have one already.
On Linux, Whisper runs on the processor (no GPU build), and the AI tutor's key is kept in the
Secret Service keyring (GNOME Keyring, KWallet, KeePassXC). Most distributions' WebKitGTK has no
speech support and so no system voice: install the built-in voice in Settings › Audio to have
cards and stories read aloud (not yet tried on a Linux desktop).
The microphone needs GStreamer's PulseAudio or PipeWire source (`gst-plugins-good` or
`gst-plugin-pipewire`).

## Layout

```
src/                  Svelte front end
  views/              Study, AI Tutor, Decks & Cards, Reading, Dictionary, Statistics, Settings
  components/         Card editor, tone-coloured Hanzi/Pinyin, charts, modal, recovery page
  lib/                API wrappers, i18n (en / zh), pinyin helpers, speech, settings
src-tauri/src/
  commands.rs         IPC commands
  db.rs               schema, migrations, settings; how the databases are held (exclusive, journal)
  data.rs             the database files: integrity check, backups, switching, recovery
  input.rs            limits and cleaning for everything typed, imported or saved
  stories.rs          Reading: stories and collections (their own database)
  ai.rs, tutor.rs     Claude API client and the conversation tutor; billing.rs records its cost
  net.rs              downloads (one HTTP agent with time limits)
  decks.rs            nested decks: tree, paths, CRUD
  cards.rs            cards, duplicate checks, CSV import/export
  study.rs            session building, answering
  scheduler.rs        FSRS-6
  stats.rs            statistics
  dictionary.rs       CC-CEDICT import/download/search (its own file, dictionary.db)
  pinyin.rs           tone marks, syllables, search keys, tone sandhi
  hsk.rs              HSK 3.0 levels for tags
  speech.rs           checking spoken answers; whisper.rs runs Whisper (whisper_net.rs is the
                      network), gpu.rs fetches NVIDIA's libraries
  tones.rs            pitch tracking, tone shapes and the learned tone model; tone_check.rs picks
                      words by tone; calibration.rs builds the learner's pitch profile
  tts.rs, kokoro.rs   speech as a sound file: the system voice (Windows), the built-in voice
  fonts.rs            downloadable Chinese fonts for Reading
  pleco.rs            Pleco flashcard XML import/export
docs/                 import formats, building for Mac, tone recognition, voices, GPU Whisper
scripts/              theme generator, tone data preparation, the Windows GPU build
packaging/arch/       PKGBUILD for Arch Linux
```

## Privacy and support

The app collects nothing: see the [privacy policy](PRIVACY.md). For help, see [Support](SUPPORT.md).

## Licence

Hanzi Cards' own code is under the [MIT licence](LICENSE). The data below keeps its own licences.

## Licences of data

- CC-CEDICT © MDBG, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). An unmodified copy ships with the app (`src-tauri/resources/cedict_1_0_ts_utf-8_mdbg.txt.gz`, imported on first start); the Dictionary page can download the latest release.
- FSRS default parameters from the [open-spaced-repetition](https://github.com/open-spaced-repetition) project.
- `src-tauri/data/char_freq.tsv`: character reading frequencies from the Unicode Unihan database (`kHanyuPinlu`),
  © Unicode, Inc., [Unicode License](https://www.unicode.org/license.txt). Regenerate with `scripts/gen_char_freq.py`.
- `src-tauri/data/hsk.tsv`: HSK 3.0 word levels (2026 syllabus and 2021 lists) from
  [complete-hsk-vocabulary](https://github.com/drkameleon/complete-hsk-vocabulary) © Yanis Zafirópulos, MIT licence
  (reproduced at the top of the file).
- The built-in voice is run by [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) (Apache-2.0) and
  ONNX Runtime (MIT), which are part of the app; the Kokoro voice model (Apache-2.0) is downloaded
  only when asked for. See [NOTICE](NOTICE).
- Tone checking by pitch (`tones.rs`, `tone_check.rs`) was measured and tuned on the Tone Perfect
  recordings, and the weights of its small classifier were fitted to them
  ([how](#how-tone-checking-was-built-and-measured)). The recordings themselves are not included in
  this repository or the app:
  Catherine Ryu, Mandarin Tone Perception & Production Team, and Michigan State University Libraries.
  *Tone Perfect: Multimodal Database for Mandarin Chinese.* Accessed 1 January 2022. https://tone.lib.msu.edu/

## Roadmap ideas

Stroke-order animation and handwriting practice (Make Me a Hanzi data), example sentences (Tatoeba),
character decomposition, bundled HSK 3.0 word lists, sentence segmentation (`jieba-rs`).
