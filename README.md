# acq-trigger

Part of the **embromotility** project.

A minimal TCP daemon that listens for acquisition-complete signals from microscopy client machines and triggers server-side data analysis via a configurable handler binary.

## Overview

When a microscopy client finishes an acquisition run, it connects to the `acq-trigger` server and sends a message (e.g. a file path, JSON payload, or any arbitrary text). The server spawns the configured handler binary, passing the client's IP and port as CLI arguments and the client's message on stdin. The handler is responsible for all downstream processing — `acq-trigger` imposes no structure on the message or the handler.

## Usage

### Server

```
python server.py --port 9000 --handler /path/to/handler
```

| Flag | Default | Description |
|------|---------|-------------|
| `--port` | `9000` | TCP port to listen on |
| `--handler` | *(required)* | Path to the external handler binary |

The handler is invoked as:

```
/path/to/handler <client_ip> <client_port>
```

with the client's message supplied on **stdin**.

### Client

```
python client.py --host 192.168.1.10 --port 9000 --message "acquisition done"
```

| Flag | Default | Description |
|------|---------|-------------|
| `--host` | `127.0.0.1` | Server hostname or IP |
| `--port` | `9000` | Server port |
| `--message` | *(empty)* | Message to send |

## Architecture

- One thread per connection — the server never blocks on slow handlers.
- No external dependencies — stdlib only (`socket`, `subprocess`, `threading`).
- The handler binary is fully decoupled; swap it without touching the daemon.
