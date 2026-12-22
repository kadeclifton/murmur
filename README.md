<p align="center">
  <img src="Resources/AppIcon.png" width="128" alt="">
</p>

<h1 align="center">Murmur</h1>

<p align="center">
  <b>Dictation and meeting notes for the Mac.</b><br>
  Hold a key, talk, let go: your words appear wherever you're typing.<br>
  Free, open source, and it runs on your Mac.
</p>

<p align="center">
  <a href="../../releases/latest"><img src="https://img.shields.io/badge/Download_for_Mac-7C5CFF?style=for-the-badge&logo=apple&logoColor=white" alt="Download Murmur for Mac"></a>
</p>

<p align="center">
  <a href="../../actions/workflows/ci.yml"><img src="../../actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/macOS-14%2B%2C_Apple_Silicon-555" alt="macOS 14 or later on Apple Silicon">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2DAAFF" alt="MIT license"></a>
</p>

<p align="center">
  <a href="docs/INSTALL.md">Install guide</a> · <a href="docs/USAGE.md">User guide</a> ·
  <a href="PRIVACY.md">Privacy</a> · <a href="CHANGELOG.md">What's new</a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/dark/hero.png">
  <img src="docs/images/hero.png" alt="Murmur on a Mac: the pill under the menu bar while dictating, the menu bar panel with Dictation and Meeting, the desktop widget, and the banner that offers to take notes when a call starts">
</picture>

## Hold a key, talk, let go

Four keys, the same ones the menu bar panel shows:

| Keys | | What you get |
| --- | --- | --- |
| <kbd>fn</kbd> | **Dictate** | Exactly what you said, typed where your cursor is. Double-tap for hands-free; <kbd>esc</kbd> cancels. |
| <kbd>fn</kbd>&nbsp;<kbd>⌃</kbd> | **Clean up** | Filler words out and punctuation fixed, with your names and corrections kept as you spell them. |
| <kbd>fn</kbd>&nbsp;<kbd>⌃</kbd>&nbsp;<kbd>⌥</kbd> | **Compose** | A ramble turned into a finished message, email, list, document or AI prompt, in a preview you can edit first. |
| <kbd>fn</kbd>&nbsp;<kbd>⇧</kbd> | **Edit** | Select text and say what to change: "make this shorter", "more friendly", "translate to Spanish". |

While you talk, a small pill under the menu bar shows your voice and the words as they're heard.
Murmur never types into a password field.

## Meeting Notes

Murmur records your microphone and the call's audio (Zoom, Meet, Teams, FaceTime, anything that
plays on your Mac), transcribes as it goes, and when the call ends writes the summary, decisions and
action items, as Markdown in your Library. When a call starts it offers to take notes; it never
starts recording by itself.

<table>
  <tr>
    <td width="50%"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/dark/live-transcript.png"><img src="docs/images/live-transcript.png" alt="The live meeting transcript, with the recording clock and each speaker's turns" width="340"></picture><br><sub>The <b>live transcript</b>: you on the right, everyone else on the left.</sub></td>
    <td width="50%"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/dark/library-meetings.png"><img src="docs/images/library-meetings.png" alt="The Library: a meeting's summary, decisions, action items and transcript" width="420"></picture><br><sub>The <b>Library</b> keeps every meeting's summary, decisions and action items.</sub></td>
  </tr>
  <tr>
    <td width="50%"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/dark/compose.png"><img src="docs/images/compose.png" alt="Compose: a spoken ramble written up as an email, with style chips and a preview to edit" width="420"></picture><br><sub><b>Compose</b> writes what you said up as an email, a message or a list.</sub></td>
    <td width="50%"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/dark/widget-medium.png"><img src="docs/images/widget-medium.png" alt="The desktop widget: today's words and time saved, the week, and the last meeting's highlights" width="344"></picture><br><sub>The <b>widget</b>: today's words, your week, and your last meeting.</sub></td>
  </tr>
</table>

## Yours, on your Mac

- **Speech recognition runs on your Mac.** whisper.cpp ships inside the app and uses the GPU or the
  Neural Engine. On macOS 26, Apple's own speech engine works too.
- **So can everything else.** Clean up, Compose, Edit and meeting summaries use Ollama or LM Studio
  on your Mac. Groq, OpenAI and Anthropic are optional, with your own keys.
- **No account, no telemetry.** [PRIVACY.md](PRIVACY.md) says what leaves your Mac, and when.
- **Made to fit you.** Words fixes what the speech model keeps mishearing ("cloud code" → "Claude
  Code"), Snippets types your saved text when you say its phrase, and time saved is measured
  against your own typing speed.
- **For everyone.** It works from the keyboard and with VoiceOver, follows Increase Contrast and its
  own Text Size setting, and every text color meets WCAG AA contrast in light and dark.

## Measured, not guessed

Every change goes through CI, and some of what it checks is unusual for an app this size.

- **Accuracy.** A speech benchmark runs Murmur's own transcription code on recorded speech
  (LibriSpeech) for every change to it. With the smallest model, *Fastest*, it makes 7.2% word
  errors; with your vocabulary, 6.1%, and it spells 19 of 24 names right instead of 13. It writes no
  words for silence or background noise.
- **Battery.** After opening every window, CI fails a build that then uses more than 1% of a CPU
  core, or wakes up more than twice a second, while it sits idle.
- **Every screen.** Screenshot tests open every window and state with sample data on macOS 26 and
  macOS 15 and fail if one draws nothing. The screenshots on this page come from them.
- **Updates you can trust.** Releases are signed with a Developer ID and notarized by Apple. The
  updater installs a download only if it comes from GitHub, carries the release's version and the
  same bundle ID, is signed by the same team, and passes Gatekeeper. Speech models are checked
  against pinned SHA-256 hashes.

## How it's built

A Swift package with no third-party Swift dependencies. A dictation goes like this:

```
hold fn ─▶ microphone, 16 kHz ─▶ whisper.cpp on your Mac · Apple's engine · Groq or OpenAI
        ─▶ your corrections, "scratch that", "new line", snippets
        ─▶ dictate · clean up · compose · edit
        ─▶ typed at your cursor
```

- **MurmurCore** holds all the logic and no UI: settings, the hotkey state machine, audio, the
  speech and language model clients, the dictation pipeline, meeting transcripts and summaries,
  Markdown and update checks. Its unit tests run on Linux as well as macOS.
- **Murmur** is the AppKit and SwiftUI app around it: the event tap, the microphone and the call's
  audio (a Core Audio tap), text insertion, the panel, the pill and the windows.
- **MurmurWidgets** is the sandboxed WidgetKit extension. It shares its views with the app, so the
  screenshot tests draw it too.

## How it was made

Murmur was designed and built by directing Claude Code agents. Features, reviews and fixes were
described in plain language, and reviews of the code, the interface and the docs ran in parallel.
Every change went through the CI above before it was merged.

The agents' instructions were held to the same standard. Every rule a script could check became a
check, and a blinded experiment with 18 runs found that the remaining contributor docs didn't make
the agents' work better ([eval/RESULTS.md](eval/RESULTS.md)). So all that's left is a short
[AGENTS.md](AGENTS.md).

## Build from source

You need an Apple Silicon Mac with macOS 14 or later and Xcode 16 or later. Xcode 26 adds Liquid
Glass, Apple's speech engine and the layered app icon. The core also builds on Linux with Swift 6.

```sh
swift build
swift test                      # the core's unit tests; they run on Linux too
scripts/build-whisper.sh        # optional: whisper.cpp with Core ML inside the app (brew install cmake)
scripts/setup-signing.sh        # optional, once: keeps macOS permissions across rebuilds
scripts/build-app.sh --install  # builds build/Murmur.app, installs it and opens it
```

## Limitations

- Apple Silicon only: whisper.cpp is too slow on Intel Macs for dictation to feel instant.
- macOS 14 or later. Apple's speech engine and Liquid Glass need macOS 26, and recording a call's
  audio directly needs macOS 14.2 (before that Murmur uses screen capture's audio).
- Meeting Notes tells you apart from everyone else on the call ("Me" and "Others"), not the other
  people from each other. The summary uses names when people say them.
- The two fastest speech models understand English only; other languages use the most accurate one.
- Clean up, Compose, Edit and summaries need a language model: Ollama or LM Studio on your Mac, or
  an API key. Plain dictation needs neither.
- The desktop widget shows numbers only in builds signed with a Developer ID, because the app and
  the widget share them through an app group tied to the signing team.

## Documentation

- [docs/INSTALL.md](docs/INSTALL.md): install the app and finish setup.
- [docs/USAGE.md](docs/USAGE.md): everything it does, permissions, local models and troubleshooting.
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md): the settings file and API keys.
- [docs/RELEASING.md](docs/RELEASING.md): the Apple account, secrets and tags behind a release.
- [PRIVACY.md](PRIVACY.md), [SECURITY.md](SECURITY.md), [CHANGELOG.md](CHANGELOG.md).

## Acknowledgements

Murmur ships [whisper.cpp](https://github.com/ggml-org/whisper.cpp) inside the app and downloads
OpenAI's Whisper models in its format from Hugging Face. It works with
[Ollama](https://ollama.com) and [LM Studio](https://lmstudio.ai) for local language models, and
its disk image is laid out with [create-dmg](https://github.com/create-dmg/create-dmg).
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) has the licenses of the code inside the app.

## License

[MIT](LICENSE). By contributing you agree that your contribution is licensed under it.
Security problems go through [SECURITY.md](SECURITY.md), not an issue.
