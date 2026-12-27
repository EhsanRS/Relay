# Build Relay

From the Relay source directory, run `go build -trimpath -ldflags="-s -w" -o ../Relay.exe .` using Go 1.23 or newer on Windows x64. To cross-compile from Linux set GOOS=windows and GOARCH=amd64. Gorilla WebSocket 1.5.3 is vendored with its license. Run `go test .` for the local bridge test. Run `python Relay/check_live.py http://127.0.0.1:PORT` from the parent directory for the mock streaming test.

Run `python portable.py` from the same directory to create the single-file browser edition with Python 3.

For the simulated test, build and run the local server. From its parent directory use `python Relay/check.py http://127.0.0.1:PORT` with the printed port. This Linux test requires Python Playwright and /usr/bin/chromium. It mocks the picker and Gemini endpoint using generated audio and a fixed JSON reply. It does not test hardware, language quality, or Google credentials.

Run `python Relay/check_flow.py http://127.0.0.1:PORT` to check gradual text display, word limits, punctuation and late translations in headless Chromium.

From the repository root, run `python check_live.py --static` for the static Space edition. This test serves the static assets on localhost, intercepts Google API calls, checks that the launcher proxy is not used and exercises the same caption and editing flow. It does not check the live service, real browser permissions or project quotas.
