#!/usr/bin/env python3
"""
FREEWORLD - Claude AI Terminal Client for Kali Linux
Secure API key storage via system keyring with password prompt.

Prerequisites:
    pip install anthropic keyring keyrings.cryptfile rich

First run setup:
    python3 freeworld.py --setup

Usage:
    python3 freeworld.py
    python3 freeworld.py --box "SmartHire, nginx, ports 80/22"
    cat nmap.txt | python3 freeworld.py
    echo "what ports should I enumerate?" | python3 freeworld.py
"""

import argparse
import sys
import os
import json
import signal
import datetime
from pathlib import Path

# ── Dependency check ──────────────────────────────────────────────────────────
def check_deps():
    missing = []
    for pkg in ["anthropic", "keyring", "rich"]:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg)
    if missing:
        print(f"\n[!] Missing packages: {', '.join(missing)}")
        print(f"    Run: pip install {' '.join(missing)} keyrings.cryptfile\n")
        sys.exit(1)

check_deps()

import anthropic
import keyring
from keyring.errors import KeyringError
from rich.console import Console
from rich.markdown import Markdown
from rich.text import Text
from rich.panel import Panel
from rich.prompt import Prompt
from rich import print as rprint

# ── Config ────────────────────────────────────────────────────────────────────
MODEL         = "claude-sonnet-4-6"
MAX_TOKENS    = 4096
KEYRING_SVC   = "freeworld"
KEYRING_USER  = "anthropic_api_key"
HISTORY_FILE  = Path.home() / ".freeworld_history"

console = Console()

# ── Banner ────────────────────────────────────────────────────────────────────
BANNER = """[cyan][bold]
  ███████╗██████╗ ███████╗███████╗██╗    ██╗ ██████╗ ██████╗ ██╗     ██████╗
  ██╔════╝██╔══██╗██╔════╝██╔════╝██║    ██║██╔═══██╗██╔══██╗██║     ██╔══██╗
  █████╗  ██████╔╝█████╗  █████╗  ██║ █╗ ██║██║   ██║██████╔╝██║     ██║  ██║
  ██╔══╝  ██╔══██╗██╔══╝  ██╔══╝  ██║███╗██║██║   ██║██╔══██╗██║     ██║  ██║
  ██║     ██║  ██║███████╗███████╗╚███╔███╔╝╚██████╔╝██║  ██║███████╗██████╔╝
  ╚═╝     ╚═╝  ╚═╝╚══════╝╚══════╝ ╚══╝╚══╝  ╚═════╝ ╚═╝  ╚═╝╚══════╝╚═════╝
[/bold][/cyan][dim]  Python3 Terminal Client  //  1337 Pete Edition  //  Kali Linux
  Type [white]help[/white] for commands, [white]exit[/white] or [white]quit[/white] to leave[/dim]
"""

HELP_TEXT = """
[cyan]Available commands:[/cyan]
[dim]─────────────────────────────────────────────[/dim]
  [white]help[/white]         Show this help
  [white]clear[/white]        Clear the screen
  [white]reset[/white]        Reset conversation history
  [white]history[/white]      Show conversation so far
  [white]box <name>[/white]   Set pentest box context
  [white]exit / quit[/white]  Exit FREEWORLD
"""

# ── Secure key storage ────────────────────────────────────────────────────────
def setup_keyring():
    """Try to configure cryptfile keyring backend for headless Kali."""
    try:
        from keyrings.cryptfile.cryptfile import CryptFileKeyring
        kr = CryptFileKeyring()
        keyring.set_keyring(kr)
    except ImportError:
        pass  # Fall back to system keyring

def store_api_key():
    """Interactive setup - store API key in keyring."""
    console.print("\n[cyan][bold]FREEWORLD Setup[/bold][/cyan]")
    console.print("[dim]Your API key will be stored securely in the system keyring.[/dim]\n")
    import getpass
    key = getpass.getpass("  Paste your Anthropic API key: ").strip()
    if not key.startswith("sk-ant-"):
        console.print("[red]  That doesn't look like a valid Anthropic API key.[/red]")
        sys.exit(1)
    try:
        keyring.set_password(KEYRING_SVC, KEYRING_USER, key)
        console.print("[green]  API key stored successfully.[/green]")
        console.print("[dim]  Run [white]python3 freeworld.py[/white] to start.\n[/dim]")
    except KeyringError as e:
        console.print(f"[red]  Keyring error: {e}[/red]")
        console.print("[yellow]  Try: pip install keyrings.cryptfile[/yellow]")
        sys.exit(1)

def get_api_key():
    """Retrieve API key from keyring - prompts for keyring password if needed."""
    setup_keyring()
    try:
        key = keyring.get_password(KEYRING_SVC, KEYRING_USER)
        if not key:
            console.print("[red]  No API key found.[/red]")
            console.print("[yellow]  Run: python3 freeworld.py --setup[/yellow]")
            sys.exit(1)
        return key
    except KeyringError as e:
        console.print(f"[red]  Could not unlock keyring: {e}[/red]")
        console.print("[yellow]  Run: python3 freeworld.py --setup[/yellow]")
        sys.exit(1)

# ── System prompt ─────────────────────────────────────────────────────────────
def build_system_prompt(box_context=None):
    base = (
        "You are Claude, an AI assistant running inside a Python terminal client on a Kali Linux "
        "attack box. The user is Pete (handle: 1337 Pete), an IT/infosec professional actively "
        "pursuing OSCP certification.\n\n"
        "Tailor your responses for a terminal environment:\n"
        "- Keep formatting clean and readable in a terminal\n"
        "- Prefer concise, actionable responses\n"
        "- Code blocks should be copy-paste ready\n"
        "- Default to Linux/bash commands unless context says Windows"
    )
    if box_context:
        base += f"\n\nCurrent pentest box context: {box_context}"
        base += "\nTailor enumeration and exploit suggestions to this context."
    return base

# ── API call ──────────────────────────────────────────────────────────────────
def call_claude(client, messages, system_prompt):
    try:
        kwargs = {
            "model": MODEL,
            "max_tokens": MAX_TOKENS,
            "messages": messages,
        }
        if system_prompt:
            kwargs["system"] = system_prompt

        response = client.messages.create(**kwargs)
        return response.content[0].text

    except anthropic.AuthenticationError:
        return "[AUTH ERROR] Invalid API key. Run --setup to update it."
    except anthropic.RateLimitError:
        return "[RATE LIMIT] Too many requests. Wait a moment and try again."
    except anthropic.APIStatusError as e:
        return f"[API ERROR] {e.status_code}: {e.message}"
    except Exception as e:
        return f"[ERROR] {e}"

# ── History ───────────────────────────────────────────────────────────────────
def append_history(user_input, reply):
    try:
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        with open(HISTORY_FILE, "a") as f:
            f.write(f"{ts} | YOU: {user_input}\n")
            f.write(f"{ts} | CLAUDE: {reply[:200]}\n")
    except Exception:
        pass

# ── Signal handler ────────────────────────────────────────────────────────────
def handle_exit(sig, frame):
    console.print("\n\n[cyan]  Later, 1337 Pete.[/cyan]\n")
    sys.exit(0)

signal.signal(signal.SIGINT, handle_exit)

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="FREEWORLD - Claude terminal client")
    parser.add_argument("--setup", action="store_true", help="Store API key in keyring")
    parser.add_argument("--box", type=str, help="Set pentest box context")
    parser.add_argument("--system", type=str, help="Custom system prompt")
    parser.add_argument("--no-context", action="store_true", help="No system prompt")
    args = parser.parse_args()

    # Setup mode
    if args.setup:
        store_api_key()
        sys.exit(0)

    # Clear and show banner
    os.system("clear")
    console.print(BANNER)

    # Get API key
    console.print("[dim]  Unlocking keyring....[/dim]")
    api_key = get_api_key()
    console.print("[green]  Keyring unlocked.[/green]\n")

    # Init client
    client = anthropic.Anthropic(api_key=api_key)

    # Build system prompt
    system_prompt = ""
    if not args.no_context:
        if args.system:
            system_prompt = args.system
        else:
            system_prompt = build_system_prompt(box_context=args.box)

    box_context = args.box

    if box_context:
        console.print(f"[magenta]  Box context: {box_context}[/magenta]\n")

    # Handle piped input (non-interactive)
    if not sys.stdin.isatty():
        piped = sys.stdin.read().strip()
        if piped:
            console.print("[dim]  [Piped input - single query mode][/dim]\n")
            messages = [{"role": "user", "content": piped}]
            with console.status("[dim]thinking...[/dim]"):
                reply = call_claude(client, messages, system_prompt)
            console.print(Panel(Markdown(reply), border_style="cyan", title="[cyan]Claude[/cyan]"))
        sys.exit(0)

    # Interactive loop
    conversation = []

    while True:
        try:
            user_input = Prompt.ask("\n[green][bold]You[/bold][/green]").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[cyan]  Later, 1337 Pete.[/cyan]\n")
            sys.exit(0)

        if not user_input:
            continue

        cmd = user_input.lower()

        if cmd in ("exit", "quit"):
            console.print("\n[cyan]  Later, 1337 Pete.[/cyan]\n")
            sys.exit(0)

        elif cmd == "help":
            console.print(HELP_TEXT)
            continue

        elif cmd == "clear":
            os.system("clear")
            console.print(BANNER)
            continue

        elif cmd == "reset":
            conversation = []
            console.print("[yellow]  Conversation reset.[/yellow]")
            continue

        elif cmd == "history":
            if not conversation:
                console.print("[dim]  No conversation history yet.[/dim]")
            else:
                console.print("")
                for msg in conversation:
                    role_color = "green" if msg["role"] == "user" else "cyan"
                    preview = msg["content"][:80] + "..." if len(msg["content"]) > 80 else msg["content"]
                    console.print(f"  [{role_color}]{msg['role'].capitalize()}[/{role_color}]: [dim]{preview}[/dim]")
                console.print("")
            continue

        elif cmd.startswith("box "):
            box_context = user_input[4:].strip()
            system_prompt = build_system_prompt(box_context=box_context)
            console.print(f"[magenta]  Box context updated: {box_context}[/magenta]")
            continue

        # Send to Claude
        conversation.append({"role": "user", "content": user_input})

        with console.status("[dim]thinking...[/dim]"):
            reply = call_claude(client, conversation, system_prompt)

        conversation.append({"role": "assistant", "content": reply})

        console.print("")
        console.print(Panel(
            Markdown(reply),
            border_style="cyan",
            title="[cyan][bold]Claude[/bold][/cyan]",
            title_align="left"
        ))

        append_history(user_input, reply)


if __name__ == "__main__":
    main()
