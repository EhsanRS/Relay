package main

import (
	"github.com/gorilla/websocket"
	"net/http"
	"time"
)

const googleLive = "wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent"

// Browser connects to the loopback server. The first message is consumed here
// and never included in the browser URL, logs or forwarded protocol messages.
func liveBridge(w http.ResponseWriter, r *http.Request, endpoint string) {
	if r.Header.Get("Origin") != "http://"+r.Host {
		http.Error(w, "Forbidden", 403)
		return
	}
	upgrader := websocket.Upgrader{HandshakeTimeout: 5 * time.Second}
	browser, err := upgrader.Upgrade(w, r, nil)
	if err != nil {
		return
	}
	defer browser.Close()
	browser.SetReadLimit(65536)
	browser.SetReadDeadline(time.Now().Add(10 * time.Second))
	var auth struct{ Key string }
	if browser.ReadJSON(&auth) != nil || auth.Key == "" {
		return
	}
	browser.SetReadDeadline(time.Time{})
	dial := websocket.Dialer{Proxy: http.ProxyFromEnvironment, HandshakeTimeout: 12 * time.Second}
	upstream, resp, err := dial.Dial(endpoint, http.Header{"X-Goog-Api-Key": {auth.Key}})
	if err != nil {
		code := 1013
		if resp != nil && (resp.StatusCode == 401 || resp.StatusCode == 403 || resp.StatusCode == 400) {
			code = 1008
		}
		browser.WriteControl(websocket.CloseMessage, websocket.FormatCloseMessage(code, "Live handshake failed"), time.Now().Add(time.Second))
		return
	}
	defer upstream.Close()
	upstream.SetReadLimit(8 << 20)
	done := make(chan struct{}, 2)
	forward := func(dst, src *websocket.Conn) {
		defer func() { done <- struct{}{} }()
		for {
			_, data, err := src.ReadMessage()
			if err != nil {
				code := 1011
				if ce, ok := err.(*websocket.CloseError); ok && ce.Code != 1006 && ce.Code != 1005 {
					code = ce.Code
				}
				dst.WriteControl(websocket.CloseMessage, websocket.FormatCloseMessage(code, "Stream ended"), time.Now().Add(time.Second))
				return
			}
			dst.SetWriteDeadline(time.Now().Add(8 * time.Second))
			if dst.WriteMessage(websocket.TextMessage, data) != nil {
				return
			}
		}
	}
	go forward(upstream, browser)
	go forward(browser, upstream)
	<-done
}
