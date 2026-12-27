package main

import (
	"github.com/gorilla/websocket"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestLoopbackBridge(t *testing.T) {
	done := make(chan bool, 1)
	fake := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Header.Get("X-Goog-Api-Key") != "test-key" || r.URL.RawQuery != "" {
			t.Error("wrong credentials")
		}
		u := websocket.Upgrader{}
		ws, err := u.Upgrade(w, r, nil)
		if err != nil {
			t.Error(err)
			return
		}
		defer ws.Close()
		_, frame, err := ws.ReadMessage()
		if err != nil || string(frame) != "setup" {
			t.Error("unexpected frame")
			return
		}
		ws.WriteMessage(websocket.BinaryMessage, []byte("ready"))
		ws.ReadMessage()
		done <- true
	}))
	defer fake.Close()
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		liveBridge(w, r, "ws"+strings.TrimPrefix(fake.URL, "http"))
	}))
	defer srv.Close()
	address := "ws" + strings.TrimPrefix(srv.URL, "http")
	if _, resp, err := websocket.DefaultDialer.Dial(address, http.Header{"Origin": {"https://example.org"}}); err == nil || resp.StatusCode != 403 {
		t.Fatal("cross-origin connection accepted")
	}
	ws, _, err := websocket.DefaultDialer.Dial(address, http.Header{"Origin": {srv.URL}})
	if err != nil {
		t.Fatal(err)
	}
	defer ws.Close()
	ws.SetReadDeadline(time.Now().Add(4 * time.Second))
	ws.WriteJSON(map[string]string{"key": "test-key"})
	ws.WriteMessage(websocket.TextMessage, []byte("setup"))
	_, frame, err := ws.ReadMessage()
	if err != nil || string(frame) != "ready" {
		t.Fatal("lost response", err)
	}
	ws.Close()
	select {
	case <-done:
	case <-time.After(4 * time.Second):
		t.Fatal("upstream left open")
	}
}
