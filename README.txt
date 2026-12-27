Relay Live for Windows 10 and 11 (64-bit Intel or AMD)

1. Extract the ZIP. Start Relay.exe. Leave its small terminal window open.
   Relay opens in Brave, Chrome or Edge. If needed, copy the displayed
   127.0.0.1 URL into the browser profile where you join the session.
   Try sample works without a key. Close the sample before live use.

2. Open Set up Gemini. Paste a personal key from
   https://aistudio.google.com/apikey and choose Test key, then Save.
   Gemini 4 Live Translate is the default for session audio. Test key opens
   a test Live session with the selected glossary and translates "Welcome"
   using the separate text model. The text model handles corrections and
   chat. If chat fails, try Gemini 3.1 Flash-Lite in the second selector.

3. Put the speaker's language on the left. Click Start capture. Choose the
   desired tab and enable Share tab audio. For a window, confirm the browser
   offers that window's audio. If the level meter stays flat or a window
   has no audio option, select the tab instead. Use headphones as usual.
   For nearby speech, choose Microphone instead and permit microphone
   access. Only the chosen source is sent. Live Translate detects speech
   automatically. Choose both languages for corrections and short clips.

4. In Live mode the browser sends continuous audio every 100 milliseconds.
   Read each column as words arrive independently. Google's response time
   varies. The translated voice is discarded so you can hear the speaker.
   Speech and translation boundaries can differ. The app attempts to renew
   long sessions on Google's notice. A disconnect or renewal can lose words.
   If Live access is unavailable, choose Short clips in settings, test and
   save. That mode waits up to about ten seconds before submitting each
   passage. Both modes send audio to Google.

5. In Gemini settings, Live passage length defaults to 40 spoken words.
   Choose 5 to 200 words. A new row begins after the sentence that reaches
   this length, including questions and exclamations. A long sentence can
   run past the limit. The limit applies to Live mode. Text is progressively
   revealed unless your browser requests reduced motion. Copy and Export
   include all received words, even while the text is appearing.

6. To correct a passage, choose Edit, fix the wording, then Retranslate.
   Editing an active row starts a new row for incoming words. It is easier
   to edit at pauses. Use Quick translate for chat with its own direction
   switch and Ctrl+Enter. Session terms entered in settings apply to the
   next Live connection. Stop and restart capture after changing them.

7. Stop capture and wait up to five seconds for trailing words. Export to
   save a bilingual text file before closing, clearing or switching the
   speaker's language. Close the tab and the terminal window to exit.

Privacy, cost and limitations

Get permission from participants to send audio to Google. Anyone audible in
the shared source may be included. In tab mode the browser requests screen sharing for
audio access. Relay disables the video track and sends no images. The app
runs locally but requires the internet. Relay keeps your key in tab memory,
forwards it to Google and does not save it to disk. Failed short clips stay
in memory for retry. Relay does not write recordings to disk.

Use the Windows launcher when possible. The executable is unsigned. If your
computer restricts executables, the included Relay.html can open in a current
Chromium browser. This fallback connects directly to Google with your key in
the WebSocket URL. Do not share browser logs or screenshots of developer
tools. Browser policies can prevent direct connections.

Google's terms and quotas apply. Live mode streams silence as well as speech.
Translated audio counts toward usage even though it is muted. Stop during
breaks. Free tier data may be used for product improvement. Test with a
permitted recording before the session. Verify names and numbers yourself.

https://ai.google.dev/gemini-api/docs/live-api/live-translate
https://ai.google.dev/gemini-api/docs/models/gemini-4-live-translate
https://ai.google.dev/gemini-api/terms
