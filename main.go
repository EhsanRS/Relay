package main

import (
	"context"
	"embed"
	"fmt"
	"io"
	"io/fs"
	"net"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
	"sync/atomic"
	"time"
)

//go:embed web/*
var assets embed.FS

func launch(url string) {
	if runtime.GOOS != "windows" {
		return
	}
	for _, path := range []string{`BraveSoftware\Brave-Browser\Application\brave.exe`, `Google\Chrome\Application\chrome.exe`, `Microsoft\Edge\Application\msedge.exe`} {
		for _, base := range []string{"ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"} {
			if os.Getenv(base) == "" {
				continue
			}
			file := filepath.Join(os.Getenv(base), path)
			if _, err := os.Stat(file); err == nil && exec.Command(file, "--new-window", url).Start() == nil {
				return
			}
		}
	}
	exec.Command("rundll32.exe", "url.dll,FileProtocolHandler", url).Start()
}

func main() {
	ln, err := net.Listen("tcp4", "127.0.0.1:0")
	if err != nil {
		panic(err)
	}
	host := ln.Addr().String()
	origin := "http://" + host
	root, _ := fs.Sub(assets, "web")
	files := http.FileServer(http.FS(root))
	page, err := fs.ReadFile(root, "index.html")
	if err != nil {
		panic(err)
	}
	launcherPage := strings.Replace(string(page), "<html ", "<html data-launcher ", 1)
	var last atomic.Int64
	last.Store(time.Now().Unix())
	client := http.Client{Timeout: 48 * time.Second, CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }}
	handler := http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Cache-Control", "no-store")
		w.Header().Set("Content-Security-Policy", "connect-src 'self' ws://"+host+"; default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
		w.Header().Set("Referrer-Policy", "no-referrer")
		if r.Host != host || (r.Header.Get("Origin") != "" && r.Header.Get("Origin") != origin) {
			http.Error(w, "Forbidden", 403)
			return
		}
		if r.Method == "GET" {
			if r.URL.Path == "/" {
				w.Header().Set("Content-Type", "text/html; charset=utf-8")
				io.WriteString(w, launcherPage)
				return
			}
			if r.URL.Path == "/live" {
				liveBridge(w, r, googleLive)
				return
			}
			files.ServeHTTP(w, r)
			return
		}
		if r.Method != "POST" || r.Header.Get("Origin") != origin || r.Header.Get("X-Relay") != "1" {
			http.Error(w, "Forbidden", 403)
			return
		}
		last.Store(time.Now().Unix())
		if r.URL.Path == "/ping" {
			w.WriteHeader(204)
			return
		}
		endpoint := "https://generativelanguage.googleapis.com/v1beta/"
		switch r.URL.Path {
		case "/interactions":
			endpoint += "interactions"
		case "/generate":
			model := r.Header.Get("X-Model")
			if !strings.HasPrefix(model, "gemini-") || strings.Trim(model, "abcdefghijklmnopqrstuvwxyz0123456789-.") != "" {
				http.Error(w, "Bad model", 400)
				return
			}
			endpoint += "models/" + model + ":generateContent"
		default:
			http.NotFound(w, r)
			return
		}
		body, err := io.ReadAll(http.MaxBytesReader(w, r.Body, 4<<20))
		if err != nil {
			http.Error(w, "Input too large", 413)
			return
		}
		ctx, cancel := context.WithTimeout(r.Context(), 49*time.Second)
		defer cancel()
		req, _ := http.NewRequestWithContext(ctx, "POST", endpoint, strings.NewReader(string(body)))
		req.Header.Set("Content-Type", "application/json")
		req.Header.Set("x-goog-api-key", r.Header.Get("X-Goog-Api-Key"))
		if r.URL.Path == "/interactions" {
			req.Header.Set("Api-Revision", "2026-05-20")
		}
		resp, err := client.Do(req)
		if err != nil {
			http.Error(w, "Cannot reach Google", 502)
			return
		}
		defer resp.Body.Close()
		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(resp.StatusCode)
		io.Copy(w, io.LimitReader(resp.Body, 4<<20))
	})
	srv := http.Server{Handler: handler, ReadHeaderTimeout: 5 * time.Second, ReadTimeout: 15 * time.Second}
	fmt.Println("Relay is running at", origin, "\nKeep this window open during your course. Close it to quit.")
	go launch(origin)
	go func() {
		for range time.Tick(time.Minute) {
			if time.Now().Unix()-last.Load() > 600 {
				srv.Close()
				return
			}
		}
	}()
	srv.Serve(ln)
}
