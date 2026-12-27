---
title: Relay
emoji: 🎧
colorFrom: blue
colorTo: indigo
sdk: static
app_file: web/index.html
pinned: false
license: apache-2.0
short_description: Live multilingual captions from a tab, window or microphone
---

# Relay · Live interpreter

Follow a conversation, presentation or video with side-by-side captions, edit what you heard and translate chat messages. The browser captures the selected audio source, prepares the audio and displays the text. Gemini performs speech recognition and translation.

## Run in a browser

Open the app in a current desktop version of Brave, Chrome or Edge. On Hugging Face, open the direct **hf.space** address in its own tab so the browser can request tab sharing. You can try the sample without a key.

1. Choose **Set up Gemini**. Enter your own [Gemini API key](https://aistudio.google.com/apikey), test it and save. Use a trusted copy of Relay.
2. Select the spoken language on the left and translation language on the right. Live mode automatically detects speech. The source language guides corrections, short clips and text direction. The menus include all 79 codes in Google's [Live Translate language table](https://ai.google.dev/gemini-api/docs/live-api/live-translate#supported-languages).
   - For playback, select **Tab or window**, click **Start capture**, share a tab in the same browser profile and enable **Share tab audio**.
   - For nearby speech, choose **Microphone**, start capture and allow microphone access. Only the selected audio source is captured.
3. Edit a passage to retranslate it. The default passage length is 40 spoken words, followed by a sentence boundary. Adjust it in settings.
4. Stop capture and export before closing the tab. Refreshing clears the transcript.

## Deploy a static Hugging Face Space

Create a **Static HTML** Space. Upload this README.md at the root and the entire web directory with its paths intact. The metadata above selects web/index.html. There is no build step, Python service or GPU requirement. A GitHub push alone does not publish to Hugging Face.

For an existing Space you own, the Hugging Face CLI can upload only the static files. Run these commands from the repository root after replacing OWNER/SPACE.

```sh
hf auth login
hf upload OWNER/SPACE . . --repo-type space --include "README.md" "web/*"
```

For local development run `python -m http.server 3000 --bind 127.0.0.1 --directory web` and open http://127.0.0.1:3000. Use HTTPS on a remote host. The optional [Windows launcher](BUILD.md) adds a loopback proxy and keeps the key out of the browser's WebSocket URL. See [Windows instructions](README.txt).

## Privacy and API usage

- Obtain permission before streaming a session. Audio, submitted text and glossary terms go to Google. Live mode sends continuous audio, including silence. Translated speech is discarded, but may be billed. Check [Google's model documentation](https://ai.google.dev/gemini-api/docs/models/gemini-4-live-translate) and [data terms](https://ai.google.dev/gemini-api/terms).
- Static hosting uses direct browser connections to Google. Relay keeps each visitor's key in tab memory. It appears in the Live WebSocket request URL and may be visible in developer tools. Avoid sharing network logs. Never commit a key or put a shared key in a static Space variable.
- If an organization wants to supply a shared credential, add an authenticated service for short-lived Live tokens and a protected text API proxy before deploying that configuration.
- Live Translate handles speech. Chat, edited passages and short clips use the separate model in settings. Browser policy, network restrictions, Google model access and quotas may affect availability.

## Credits

Made by Ehsan Razaghi. Distributed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for third-party attribution.
