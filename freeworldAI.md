# FREEWORLD - Claude AI Terminal Client
### Python3 Edition // 1337 Pete // Kali Linux

---

## Overview

FREEWORLD is a secure, terminal-based Claude AI client for Kali Linux. It stores your Anthropic API key in an encrypted keyring vault protected by a password, so your key never lives in plaintext on disk or in your shell history. Supports multi-turn conversation, piped input, and pentest box context flags.

---

## Prerequisites

- Kali Linux (or any Debian-based distro)
- Python 3.8+
- An Anthropic API account at `console.anthropic.com`

---

## Installation

### Step 1 - Install Python dependencies

```bash
pip install anthropic keyring keyrings.cryptfile rich
```

If pip throws a system package warning on Kali, use:

```bash
pip install anthropic keyring keyrings.cryptfile rich --break-system-packages
```

### Step 2 - Place the script

Copy `freeworld.py` somewhere on your path. A clean location:

```bash
mkdir -p ~/tools/freeworld
cp freeworld.py ~/tools/freeworld/
chmod +x ~/tools/freeworld/freeworld.py
```

Optional - add an alias to your `.zshrc` or `.bashrc` so you can just type `freeworld` from anywhere:

```bash
echo "alias freeworld='python3 ~/tools/freeworld/freeworld.py'" >> ~/.zshrc
source ~/.zshrc
```

### Step 3 - Get your API key

1. Go to `console.anthropic.com`
2. Sign up or log in (separate from your claude.ai account)
3. Click **API Keys** in the left sidebar
4. Click **Create Key**
5. Copy it immediately - it only displays once
6. Treat it like a password - never paste it in a chat, terminal history, or plaintext file

### Step 4 - Store your API key securely

```bash
python3 freeworld.py --setup
```

You will be prompted to paste your API key. It gets stored in an encrypted keyring file at `~/.local/share/python_keyring/` protected by a password you set. You will be prompted for this password each time you launch FREEWORLD.

---

## Usage

### Basic launch

```bash
python3 freeworld.py
```

### Launch with pentest box context

Sets a background context so Claude tailors responses to your current target:

```bash
python3 freeworld.py --box "SmartHire, nginx, ports 80/22"
python3 freeworld.py --box "Fries, Windows AD, ports 445/88/5985"
python3 freeworld.py --box "Beyond, Windows, MSSQL port 1433"
```

### Pipe input (single query mode)

Pipe output from other tools directly into FREEWORLD for instant analysis:

```bash
# Pipe nmap output
cat nmap.txt | python3 freeworld.py

# Pipe feroxbuster results
cat ferox_output.txt | python3 freeworld.py

# Quick inline question
echo "what CVEs affect ISPConfig 3.2.10p1?" | python3 freeworld.py

# Pipe a config file for review
cat /etc/nginx/nginx.conf | python3 freeworld.py
```

### Custom system prompt

Override the default OSCP-focused context with your own:

```bash
python3 freeworld.py --system "You are a helpful assistant. Answer concisely."
```

### No system prompt (raw mode)

Run with zero background context:

```bash
python3 freeworld.py --no-context
```

---

## In-Session Commands

Once inside the interactive prompt, the following commands are available:

| Command | Description |
|---|---|
| `help` | Show available commands |
| `clear` | Clear the screen |
| `reset` | Wipe conversation history and start fresh |
| `history` | Show a preview of the current conversation |
| `box <name>` | Update the pentest box context mid-session |
| `exit` or `quit` | Exit FREEWORLD |

---

## Security Notes

- Your API key is stored in an encrypted keyring file, not in plaintext
- The keyring is password protected and prompted on every launch
- API calls go exclusively to `api.anthropic.com` over HTTPS (port 443)
- A local history file is written to `~/.freeworld_history` containing truncated conversation logs - delete this anytime with `rm ~/.freeworld_history`
- Never paste your API key into a chat window, terminal, or any visible text field
- If you suspect your key is compromised, revoke it immediately at `console.anthropic.com` and run `--setup` again with a new key

---

## Updating Your API Key

If you need to replace your stored key:

```bash
python3 freeworld.py --setup
```

Running setup again overwrites the previously stored key.

---

## Troubleshooting

### `ModuleNotFoundError` on launch
Run the install step again:
```bash
pip install anthropic keyring keyrings.cryptfile rich --break-system-packages
```

### Keyring unlock fails / wrong password
If you forget your keyring password the only recovery is to wipe and reset:
```bash
rm -rf ~/.local/share/python_keyring/
python3 freeworld.py --setup
```

### `[AUTH ERROR] Invalid API key`
Your stored key is invalid or has been revoked. Generate a new one at `console.anthropic.com` and run:
```bash
python3 freeworld.py --setup
```

### Colors or markdown not rendering correctly
Make sure your terminal supports 256 colors. On Kali this is default. If running over SSH, ensure your `TERM` variable is set:
```bash
export TERM=xterm-256color
```

### API rate limit errors
You have hit Anthropic's rate limit. Wait 30-60 seconds and try again. If it happens frequently, check your usage at `console.anthropic.com`.

---

## Windows Version

A PowerShell equivalent (`claude.ps1`) is also available for Windows. It uses the `Microsoft.PowerShell.SecretStore` vault for secure key storage. See the PowerShell script for setup instructions.

---

## File Locations

| File | Location |
|---|---|
| Script | `~/tools/freeworld/freeworld.py` |
| Keyring vault | `~/.local/share/python_keyring/` |
| Session history log | `~/.freeworld_history` |

---

*FREEWORLD - Built for 1337 Pete // OSCP Prep // Kali Linux*
