#!/usr/bin/env python3
"""Offline tests for ffdiscord.py against an in-process mock of Discord's REST API.

Run: python3 scripts/discord/test_ffdiscord.py

No network, no token, no pip deps. The mock implements just enough of the v10 API to
exercise every code path the agent workflows depend on — including the rate-limit retry
and the Message Content intent probe, which are the two things most likely to silently
misbehave against the real API.
"""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tempfile
import threading
from contextlib import redirect_stdout
from http.server import BaseHTTPRequestHandler, HTTPServer

# This harness prints ✓/✗ and drives a CLI that emits emoji; a Windows console is cp1252
# and would raise UnicodeEncodeError on both. Same fix the CLI applies to itself.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

HERE = os.path.dirname(os.path.abspath(__file__))

GUILD = "900000000000000001"
FORUM = "900000000000000010"
DEVCHAT = "900000000000000011"
ASKCLAUDE = "900000000000000012"
AGENTTEST = "900000000000000013"
VOICEDUP = "900000000000000014"
BOT_ID = "900000000000000099"
NOPERM = "900000000000000666"
BEN = "900000000000000100"
LOTH = "900000000000000101"

# Two forum threads; ids are ascending snowflakes so cursor logic is meaningful.
THREAD_OLD = "900000000000001000"
THREAD_NEW = "900000000000002000"
# A thread in #ask-claude (not FFBox's channel) where FFBox is working a fix on its own branch.
FFBOX_WORK = "900000000000003000"

POSTED = []  # captured outbound messages
RATE_LIMIT_ONCE = {"tripped": False}
# nonce -> the id of the message it created, so the mock can behave the way Discord does with
# enforce_nonce: a repeat inside the dedupe window returns the ORIGINAL message, not a new one.
NONCED = {}


def snowflake(n):
    return str(n)


class MockDiscord(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        query = self.path.split("?")[1] if "?" in self.path else ""

        if self.headers.get("Authorization") != "Bot TESTTOKEN":
            return self._send(401, {"message": "401: Unauthorized"})

        if path == "/users/@me":
            return self._send(200, {"id": BOT_ID, "username": "FFClaude",
                                    "discriminator": "0"})
        if path == "/users/@me/guilds":
            return self._send(200, [{"id": GUILD, "name": "Final Factory"}])
        if path == f"/users/{BEN}":
            return self._send(200, {"id": BEN, "username": "ben"})
        if path == f"/users/{LOTH}":
            return self._send(200, {"id": LOTH, "username": "lothsahn"})
        if path == f"/guilds/{GUILD}/channels":
            return self._send(200, [
                {"id": "900000000000000005", "name": "general-cat", "type": 4,
                 "position": 0},
                {"id": FORUM, "name": "\U0001f41e\ufe30bug-reports", "type": 15, "position": 1,
                 "permission_overwrites": []},
                {"id": DEVCHAT, "name": "dev-chat", "type": 0, "position": 2,
                 "permission_overwrites": []},
                {"id": ASKCLAUDE, "name": "ask-claude", "type": 0, "position": 3,
                 "permission_overwrites": []},
                {"id": AGENTTEST, "name": "agent-testing", "type": 0, "position": 4,
                 "permission_overwrites": []},
                # A VOICE channel sharing a text channel's name. Discord allows it, and it
                # must not make the text alias ambiguous.
                {"id": VOICEDUP, "name": "agent-testing", "type": 2, "position": 5,
                 "permission_overwrites": []},
            ])
        if path.startswith(f"/channels/{AGENTTEST}/messages"):
            return self._send(200, [
                {"id": "950000000000000900", "content": "a human message with real text",
                 "type": 0, "author": {"id": BEN, "username": "ben"},
                 "timestamp": "2026-07-27T10:05:00+00:00", "attachments": []},
            ])
        if path == f"/guilds/{GUILD}/members/{BOT_ID}":
            return self._send(200, {"roles": ["900000000000000200"]})
        if path == f"/guilds/{GUILD}/roles":
            # Grant exactly the permissions doctor requires (no admin bit).
            perms = (1 << 10) | (1 << 11) | (1 << 16) | (1 << 6) | (1 << 38) \
                | (1 << 35) | (1 << 15) | (1 << 14)
            return self._send(200, [
                {"id": GUILD, "permissions": "0"},
                {"id": "900000000000000200", "permissions": str(perms)},
            ])
        if path == f"/guilds/{GUILD}/threads/active":
            return self._send(200, {"threads": [
                {"id": THREAD_NEW, "name": "Crash when placing solar panel",
                 "parent_id": FORUM, "message_count": 2},
                {"id": THREAD_OLD, "name": "Typo in tutorial", "parent_id": FORUM,
                 "message_count": 1},
            ]})
        if path == f"/channels/{FORUM}/threads/archived/public":
            return self._send(200, {"threads": []})
        if path == f"/channels/{FORUM}":
            return self._send(200, {"id": FORUM, "name": "bug-reports", "type": 15})
        if path == f"/channels/{DEVCHAT}":
            return self._send(200, {"id": DEVCHAT, "name": "dev-chat", "type": 0})
        if path == f"/channels/{ASKCLAUDE}":
            return self._send(200, {"id": ASKCLAUDE, "name": "ask-claude", "type": 0})
        if path == f"/channels/{THREAD_NEW}":
            return self._send(200, {"id": THREAD_NEW, "type": 11, "parent_id": FORUM,
                                    "name": "Crash when placing solar panel",
                                    "applied_tags": []})
        if path == f"/channels/{FFBOX_WORK}":
            return self._send(200, {"id": FFBOX_WORK, "type": 11, "parent_id": ASKCLAUDE,
                                    "name": "Mass drivers miss moving targets"})
        if path == f"/channels/{FFBOX_WORK}/messages":
            return self._send(200, [
                {"id": "901", "content": "Found it. The fix is on branch `ffbox/massdriver-lead-d12t3`, waiting for review.",
                 "author": {"id": BOT_ID, "username": "FFClaude"}},
                {"id": "900", "content": "They miss anything that moves", "author": {"id": BEN, "username": "ben"}},
            ])
        if path == "/channels/70002":
            return self._send(200, {"id": "70002", "type": 11, "name": "!branch develop Typo",
                                    "thread_metadata": {"archived": True}})
        if path == f"/channels/{THREAD_NEW}/messages/{THREAD_NEW}":
            return self._send(200, self._starter())
        if path == f"/channels/{THREAD_NEW}/messages":
            return self._send(200, [self._reply(), self._starter()])
        if path == f"/channels/{FORUM}/messages":
            # doctor's intent probe reads the forum: give it real content.
            return self._send(200, [self._starter()])
        if path == f"/channels/{ASKCLAUDE}/messages":
            # Rate-limit the first call to prove the retry path works.
            if not RATE_LIMIT_ONCE["tripped"]:
                RATE_LIMIT_ONCE["tripped"] = True
                return self._send(429, {"retry_after": 0.05, "global": False})
            msgs = [
                {"id": "900000000000003003", "content": "", "type": 6,
                 "author": {"id": BEN, "username": "ben"},
                 "timestamp": "2026-07-27T10:03:00+00:00", "attachments": [],
                 "embeds": []},
                {"id": "900000000000003002", "content": "thanks!",
                 "author": {"id": BOT_ID, "username": "FFClaude", "bot": True},
                 "timestamp": "2026-07-27T10:02:00+00:00", "attachments": [],
                 "embeds": []},
                {"id": "900000000000003001", "content": "How do I power a smelter?",
                 "type": 0, "author": {"id": BEN, "username": "player1"},
                 "timestamp": "2026-07-27T10:01:00+00:00", "attachments": [],
                 "embeds": []},
            ]
            if "after=900000000000003001" in query:
                msgs = [m for m in msgs if int(m["id"]) > 900000000000003001]
            return self._send(200, msgs)
        return self._send(404, {"message": "404: Not Found", "path": path})

    def _starter(self):
        return {
            "id": THREAD_NEW,
            "content": "",
            "author": {"id": "900000000000000900", "username": "BugBot", "bot": True},
            "timestamp": "2026-07-27T09:00:00+00:00",
            "embeds": [{
                "title": "🐛 Crash when placing solar panel",
                "description": "Game freezes then crashes to desktop.",
                "fields": [
                    {"name": "Game Version", "value": "0.20.0.113"},
                    {"name": "Platform", "value": "WindowsPlayer"},
                ],
            }],
            "attachments": [
                {"filename": "logs.txt", "size": 20480,
                 "url": "http://127.0.0.1:%d/cdn/logs.txt" % PORT[0]},
            ],
        }

    def _reply(self):
        return {
            "id": "900000000000002500",
            "content": "Happens every time on a fresh save.",
            "author": {"id": "900000000000000901", "username": "player2"},
            "timestamp": "2026-07-27T09:30:00+00:00",
            "attachments": [], "embeds": [],
        }

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length)
        ctype = self.headers.get("Content-Type", "")
        if ctype.startswith("multipart/form-data"):
            body = {"multipart": True, "raw": raw.decode("utf-8", "replace")}
        else:
            body = json.loads(raw)
        POSTED.append({"path": self.path, "body": body})
        # A channel the bot may not post in, like #dev-patch-notes once was.
        if self.path.startswith(f"/channels/{NOPERM}/"):
            return self._send(403, {"code": 50013, "message": "Missing Permissions"})
        nonce = body.get("nonce") if isinstance(body, dict) else None
        if nonce and body.get("enforce_nonce"):
            if nonce in NONCED:
                return self._send(200, {"id": NONCED[nonce],
                                        "content": body.get("content", ""), "deduped": True})
            NONCED[nonce] = "90000000000000%04d" % (len(NONCED) + 1)
            return self._send(200, {"id": NONCED[nonce], "content": body.get("content", "")})
        return self._send(200, {"id": "900000000000009999", "content":
                                body.get("content", "")})

    def do_PATCH(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length))
        POSTED.append({"path": self.path, "body": body, "method": "PATCH"})
        return self._send(200, {"id": self.path.rsplit("/", 1)[-1], **body})

    def do_PUT(self):
        POSTED.append({"path": self.path, "body": None})
        self.send_response(204)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_DELETE(self):
        POSTED.append({"path": self.path, "body": None, "method": "DELETE"})
        # Discord answers the removal of a reaction that is not there with 404 / Unknown
        # Emoji. Message 404 is the mock's way of asking for that.
        if "/messages/404/" in self.path:
            return self._send(404, {"code": 10014, "message": "Unknown Emoji"})
        self.send_response(204)
        self.send_header("Content-Length", "0")
        self.end_headers()


PORT = [0]


def start_server():
    srv = HTTPServer(("127.0.0.1", 0), MockDiscord)
    PORT[0] = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv


FAILURES = []


def check(name, cond, detail=""):
    if cond:
        print(f"  ✓ {name}")
    else:
        print(f"  ✗ {name}  {detail}")
        FAILURES.append(name)


# THE CONFIG IS A SECTION OF THE FFBOX CONFIG (2026-09-01), not a file of its own. These two
# keep every case below reading and writing the shape the CLI actually reads: one config.json
# per scratch home, with the Discord keys under "discord". The scratch home doubles as
# FFBOX_CONFIG_DIR and FFDISCORD_HOME — the same directory the real box uses for both, one
# level apart — so a case that writes a config and a case that writes a cursor still collide
# the way they do in production.
def write_cfg(home, cfg_dict, **rest):
    """Write {"discord": cfg_dict} to home/config.json. `rest` is anything else in the file."""
    with open(os.path.join(home, "config.json"), "w") as fh:
        json.dump({**rest, "discord": cfg_dict}, fh)


def read_cfg(home, whole=False):
    """The "discord" section back off disk, or the whole document with whole=True."""
    with open(os.path.join(home, "config.json")) as fh:
        doc = json.load(fh)
    return doc if whole else doc["discord"]


def run(home, *argv, expect_code=0, stdin_text=None, extra_env=None):
    env = dict(os.environ)
    # Only the FF_MAX_EVENTS case reports; a test run inside an FF Factory agent must not.
    env.pop("FF_MAX_EVENTS", None)
    env.pop("FF_SESSION_ID", None)
    # Nor as an agent: FFBox's channels refuse agents' writes (ffbox_owned_refusal), and a case
    # that means to be one says so in extra_env.
    for marker in ("CLAUDECODE", "AI_AGENT", "CODEX_SANDBOX"):
        env.pop(marker, None)
    env.update(extra_env or {})
    env["FFDISCORD_API"] = f"http://127.0.0.1:{PORT[0]}"
    env["FFDISCORD_HOME"] = home
    env["FFBOX_CONFIG_DIR"] = home
    env["FFDISCORD_APP_TOKEN"] = "TESTTOKEN"
    proc = subprocess.run(
        [sys.executable, os.path.join(HERE, "ffdiscord.py"), *argv],
        capture_output=True, text=True, encoding="utf-8", errors="replace", env=env,
        input=stdin_text,
    )
    if proc.returncode != expect_code:
        print(f"    (exit {proc.returncode}) stdout={proc.stdout}\nstderr={proc.stderr}")
    return proc


def main():
    srv = start_server()
    tmp = tempfile.mkdtemp(prefix="ffdiscord-test-")
    cfg = {
        "server_id": GUILD,
        # agent_testing is left BLANK on purpose: `ask` defaults to it, so the default path
        # also exercises resolve-by-name and the write-back.
        "channels": {"bug_reports": FORUM, "dev_chat": DEVCHAT,
                     "ask_claude": ASKCLAUDE, "agent_testing": ""},
        "mentions": {"ben": BEN, "lothsahn": LOTH},
    }
    write_cfg(tmp, cfg)

    print("channels")
    p = run(tmp, "channels")
    check("lists forum + text channels", "bug-reports" in p.stdout and
          "forum" in p.stdout, p.stdout)
    check("omits categories", "general-cat" not in p.stdout)

    print("threads")
    p = run(tmp, "threads", "bug_reports")
    check("resolves the bug_reports alias", "Crash when placing solar panel" in p.stdout)
    check("newest thread first", p.stdout.index(THREAD_NEW) <
          p.stdout.index(THREAD_OLD))

    print("thread (full bug report)")
    p = run(tmp, "thread", THREAD_NEW)
    check("renders the webhook embed body",
          "Game freezes then crashes to desktop." in p.stdout, p.stdout)
    check("surfaces embed fields (version/platform)",
          "Game Version: 0.20.0.113" in p.stdout)
    check("lists attachments for download", "logs.txt" in p.stdout)
    check("includes player replies", "Happens every time" in p.stdout)

    print("unseen + cursor")
    p = run(tmp, "unseen", "bug_reports", "--key", "bugs")
    check("first run reports both threads", THREAD_NEW in p.stdout and
          THREAD_OLD in p.stdout)
    p = run(tmp, "unseen", "bug_reports", "--key", "bugs", "--mark")
    check("--mark advances the cursor", "cursor advanced to" in p.stderr, p.stderr)
    p = run(tmp, "unseen", "bug_reports", "--key", "bugs")
    check("second run is empty (idempotent loop)", "(nothing new)" in p.stdout,
          p.stdout)

    print("unseen on a text channel")
    p = run(tmp, "unseen", "ask_claude", "--key", "ask", "--mark")
    check("survives a 429 and retries", p.returncode == 0, p.stderr)
    check("shows the player question", "How do I power a smelter?" in p.stdout)
    check("prints the author id, so a reply can @-mention them",
          "author=" in p.stdout, p.stdout)
    check("filters out the bot's own messages", "thanks!" not in p.stdout)
    check("cursor passes the bot's own trailing message",
          "900000000000003003" in p.stderr, p.stderr)

    print("post")
    POSTED.clear()
    p = run(tmp, "post", "dev_chat", "--text", "hey @ben and @lothsahn, look at this")
    body = POSTED[-1]["body"]
    check("expands @ben to a real ping", f"<@{BEN}>" in body["content"], body)
    check("expands @lothsahn to a real ping", f"<@{LOTH}>" in body["content"])
    check("allows user mentions", body["allowed_mentions"] == {"parse": ["users"]})

    p = run(tmp, "post", "dev_chat", "--text", "quiet", "--silent")
    check("--silent suppresses pings",
          POSTED[-1]["body"]["allowed_mentions"] == {"parse": []})

    n_before = len(POSTED)
    p = run(tmp, "post", "dev_chat", "--text", "nope", "--dry-run")
    check("--dry-run sends nothing", len(POSTED) == n_before and
          "DRY RUN" in p.stdout)

    p = run(tmp, "post", "dev_chat", "--text", "x" * 2100, expect_code=1)
    check("rejects >2000 chars instead of a 400", "2000" in p.stderr, p.stderr)

    p = run(tmp, "post", "ask_claude", "--text", "reply", "--reply-to", "123")
    check("threads a reply via message_reference",
          POSTED[-1]["body"]["message_reference"]["message_id"] == "123")

    print("post --mention (Max addresses whoever he is answering)")
    p = run(tmp, "post", "ask_claude", "--text", "Out of range, move the receiver closer.",
            "--silent", "--mention", BEN)
    body = POSTED[-1]["body"]
    check("the reply opens with the asker's mention",
          body["content"].startswith(f"<@{BEN}> "), body["content"])
    check("and pings them despite --silent, by naming just that one id",
          body["allowed_mentions"] == {"parse": [], "users": [BEN]}, body["allowed_mentions"])

    p = run(tmp, "post", "ask_claude", "--text", f"already asked <@{BEN}> about it",
            "--silent", "--mention", BEN)
    check("text that already mentions them is not given a second one",
          POSTED[-1]["body"]["content"] == f"already asked <@{BEN}> about it",
          POSTED[-1]["body"]["content"])

    p = run(tmp, "post", "ask_claude", "--text", "hi", "--mention", f"<@{BEN}>")
    check("a pasted <@id> is accepted as the id it contains",
          POSTED[-1]["body"]["content"] == f"<@{BEN}> hi", POSTED[-1]["body"]["content"])
    check("a non-silent post keeps parse:users, which Discord forbids alongside a users list",
          POSTED[-1]["body"]["allowed_mentions"] == {"parse": ["users"]},
          POSTED[-1]["body"]["allowed_mentions"])

    n_before = len(POSTED)
    p = run(tmp, "post", "ask_claude", "--text", "hi", "--mention", "ben", expect_code=1)
    check("a display name is refused rather than posted as literal text",
          len(POSTED) == n_before and "user id" in p.stderr, p.stderr)

    # Regression (2026-07-30): piped stdin text was decoded as cp1252, so UTF-8 multi-byte
    # characters double-encoded into mojibake before ever reaching the JSON body — an em dash
    # reached a player as literal "â€”". Argv text was never affected; this covers the path that
    # was actually broken.
    p = run(tmp, "post", "dev_chat", "--text", "-", stdin_text="café — em dash and café")
    check("piped stdin text is decoded as UTF-8, not cp1252 mojibake",
          POSTED[-1]["body"]["content"] == "café — em dash and café", POSTED[-1]["body"]["content"])

    print("nonce (idempotent posting)")
    # Posting is not idempotent, so an unattended sender that dies between "Discord accepted
    # it" and "the row says sent" double-posts on restart. enforce_nonce is what makes retrying
    # a pending row safe — ffwatch derives the nonce from the outbound row's uuid.
    POSTED.clear()
    p = run(tmp, "post", "dev_chat", "--text", "retryable reply", "--silent",
            "--nonce", "0f1e2d3c4b5a69788796a5b4c", "--json")
    body = POSTED[-1]["body"]
    check("the nonce reaches the create-message body",
          body.get("nonce") == "0f1e2d3c4b5a69788796a5b4c", body)
    check("and asks Discord to enforce it", body.get("enforce_nonce") is True, body)
    first_id = json.loads(p.stdout)["id"]
    p = run(tmp, "post", "dev_chat", "--text", "retryable reply", "--silent",
            "--nonce", "0f1e2d3c4b5a69788796a5b4c", "--json")
    again = json.loads(p.stdout)
    check("a retry with the same nonce returns the ORIGINAL message, not a second one",
          again["id"] == first_id and again.get("deduped") is True, again)

    p = run(tmp, "post", "dev_chat", "--text", "no nonce here")
    check("a post without --nonce is unchanged for every existing caller",
          "nonce" not in POSTED[-1]["body"] and "enforce_nonce" not in POSTED[-1]["body"],
          POSTED[-1]["body"])

    n_before = len(POSTED)
    p = run(tmp, "post", "dev_chat", "--text", "too long a nonce", "--nonce", "z" * 26,
            expect_code=1)
    check("refuses a nonce over Discord's 25-character limit instead of eating a 400",
          len(POSTED) == n_before and "25" in p.stderr, p.stderr)

    print("ask (dev-chat peer messaging)")
    # No `me` configured yet -> must refuse rather than post an unattributed message.
    n_before = len(POSTED)
    p = run(tmp, "ask", "lothsahn", "--text", "thoughts?", expect_code=1)
    check("refuses to post unattributed when 'me' is unset",
          len(POSTED) == n_before and "'me' is not set" in p.stderr, p.stderr)

    write_cfg(tmp, {**cfg, "me": "ben"})

    p = run(tmp, "ask", "lothsahn", "--text", "does the barge path look right to you?",
            "--context", "working on mass driver loading")
    body = POSTED[-1]["body"]["content"]
    check("pings the teammate", f"<@{LOTH}>" in body, body)
    check("attributes the sender's Claude", "Ben's Claude" in body, body)
    check("carries the context line", "mass driver loading" in body, body)
    check("carries the question", "barge path" in body, body)
    check("posts to the default channel, resolved from the config and not baked into the CLI",
          AGENTTEST in POSTED[-1]["path"], POSTED[-1]["path"])
    check("a voice channel of the same name does not make the alias ambiguous",
          VOICEDUP not in POSTED[-1]["path"], POSTED[-1]["path"])
    check("tells the caller how to poll for a reply", "--after" in p.stdout, p.stdout)

    p = run(tmp, "ask", "lothsahn", "--text", "elsewhere", "--channel", "dev_chat")
    check("and --channel still overrides it", DEVCHAT in POSTED[-1]["path"],
          POSTED[-1]["path"])

    p = run(tmp, "ask", "lothsahn,ben", "--text", "both of you")
    check("can ask several people at once",
          f"<@{LOTH}>" in POSTED[-1]["body"]["content"]
          and f"<@{BEN}>" in POSTED[-1]["body"]["content"])

    n_before = len(POSTED)
    p = run(tmp, "ask", "nobody", "--text", "hi", expect_code=1)
    check("rejects an unknown teammate", len(POSTED) == n_before and
          "unknown teammate" in p.stderr, p.stderr)

    print("edit")
    p = run(tmp, "edit", "ask_claude", "900000000000009999", "--text", "corrected text")
    check("PATCHes the message", POSTED[-1].get("method") == "PATCH", POSTED[-1])
    check("sends the new body", POSTED[-1]["body"]["content"] == "corrected text")
    check("an edit never re-pings anyone",
          POSTED[-1]["body"]["allowed_mentions"] == {"parse": []})

    print("mention expansion is word-boundary safe")
    POSTED.clear()
    p = run(tmp, "post", "dev_chat", "--text",
            "player says reach me at test@bencorp.com and ping @bently — but @ben should ping")
    body = POSTED[-1]["body"]["content"]
    check("does not corrupt an email containing a mention key",
          "test@bencorp.com" in body, body)
    check("does not expand @bently", "@bently" in body, body)
    check("still expands a real @ben", f"<@{BEN}>" in body, body)

    print("cursor advance is race-free")
    p = run(tmp, "unseen", "bug_reports", "--key", "race")
    check("reports an explicit batch high-water id", "batch high-water:" in p.stdout,
          p.stdout)
    check("points at mark-seen rather than a second --mark",
          "mark-seen race" in p.stdout, p.stdout)
    p = run(tmp, "unseen", "bug_reports", "--key", "race2", "--json")
    hw = json.loads(p.stdout)["high_water"]
    check("exposes high_water in JSON", hw == THREAD_NEW, hw)
    p = run(tmp, "unseen", "bug_reports", "--key", "race2", "--mark-through", THREAD_OLD)
    p = run(tmp, "unseen", "bug_reports", "--key", "race2", "--json")
    ids = [i["id"] for i in json.loads(p.stdout)["items"]]
    check("--mark-through advances to exactly the id given",
          ids == [THREAD_NEW], ids)

    print("react")
    p = run(tmp, "react", "ask_claude", "123", "👀")
    check("url-encodes the emoji", "%F0%9F%91%80" in POSTED[-1]["path"],
          POSTED[-1]["path"])
    check("adds with a PUT", POSTED[-1].get("method") is None, POSTED[-1])
    p = run(tmp, "react", "ask_claude", "123", "👀", "--remove")
    check("--remove deletes the bot's own reaction",
          POSTED[-1]["method"] == "DELETE" and POSTED[-1]["path"].endswith("/@me"),
          POSTED[-1])
    check("--remove keeps the emoji url-encoded", "%F0%9F%91%80" in POSTED[-1]["path"],
          POSTED[-1]["path"])
    check("--remove says what it did", "removed" in p.stdout, p.stdout)
    # The harness retries an ambiguous send, so removing a reaction that is already gone must
    # be a no-op and not a failure.
    p = run(tmp, "react", "ask_claude", "404", "👀", "--remove")
    check("--remove treats a 404 as already removed", p.returncode == 0, p.returncode)
    check("--remove says nothing was there", "to remove" in p.stdout, p.stdout)

    print("thread-create")
    POSTED.clear()
    p = run(tmp, "thread-create", "ask_claude", "123", "--name", "job 20260802-140355")
    check("posts to the message's threads endpoint",
          POSTED[-1]["path"] == f"/channels/{ASKCLAUDE}/messages/123/threads",
          POSTED[-1]["path"])
    check("carries the thread name",
          POSTED[-1]["body"]["name"] == "job 20260802-140355", POSTED[-1]["body"])
    check("defaults to 24h auto-archive",
          POSTED[-1]["body"]["auto_archive_duration"] == 1440, POSTED[-1]["body"])
    check("prints the new thread id", "900000000000009999" in p.stdout, p.stdout)
    # A pipeline names threads after the request text, which is arbitrary length; Discord
    # rejects >100 and the caller must not have to know that.
    p = run(tmp, "thread-create", "ask_claude", "123", "--name", "z" * 250)
    check("trims a >100 char name instead of erroring",
          len(POSTED[-1]["body"]["name"]) == 100, len(POSTED[-1]["body"]["name"]))
    n_before = len(POSTED)
    p = run(tmp, "thread-create", "ask_claude", "123", "--name", "   ", expect_code=1)
    check("refuses a blank name", len(POSTED) == n_before, p.stderr)
    p = run(tmp, "thread-create", "ask_claude", "123", "--name", "n", "--json")
    check("--json emits the thread object", json.loads(p.stdout)["id"] ==
          "900000000000009999", p.stdout)

    print("close")
    POSTED.clear()
    p = run(tmp, "close", "70001")
    check("PATCHes the thread itself, not a message",
          POSTED[-1].get("method") == "PATCH" and POSTED[-1]["path"] == "/channels/70001",
          POSTED[-1])
    # ARCHIVED IS REVERSIBLE BY ANYBODY WITH A KEYBOARD; locked is not. A reporter who is
    # still seeing the bug reopens their own thread by replying to it, and that only works
    # while `locked` stays out of this body.
    check("archives it", POSTED[-1]["body"] == {"archived": True}, POSTED[-1]["body"])
    check("and says which thread it filed away", "70001" in p.stdout, p.stdout)
    n_before = len(POSTED)
    p = run(tmp, "close", "70001", "--dry-run")
    check("--dry-run touches nothing", len(POSTED) == n_before and "DRY RUN" in p.stdout,
          p.stdout)

    print("FFBox owns #bug-reports: agents read, never write")
    saved_cfg = read_cfg(tmp)
    agent = {"CLAUDECODE": "1"}
    POSTED.clear()
    for argv, what in [
        (("post", "bug_reports", "--text", "Fixed in develop"), "a post to the forum by alias"),
        (("post", "#bug-reports", "--text", "Fixed"), "by #name"),
        (("post", FORUM, "--text", "Fixed"), "by id"),
        (("post", THREAD_NEW, "--text", "Fixed, ships with the next build"), "a reply in one of its threads"),
        (("post", THREAD_NEW, "--text", "x", "--reply-to", THREAD_NEW), "a reply to a message there"),
        (("close", THREAD_NEW), "closing one of its threads"),
        (("rename", THREAD_NEW, "Fixed: solar panel"), "renaming one"),
        (("react", THREAD_NEW, THREAD_NEW, "✅"), "a reaction"),
        (("edit", THREAD_NEW, THREAD_NEW, "--text", "Fixed"), "an edit"),
        (("post", THREAD_NEW, "--text", "Fixed", "--dry-run"), "even a dry run"),
    ]:
        p = run(tmp, *argv, expect_code=1, extra_env=agent)
        check(f"refuses {what}", "belongs to FFBox" in p.stderr, p.stderr)
    check("and sent nothing", not POSTED, POSTED)
    p = run(tmp, "post", THREAD_NEW, "--text", "x", expect_code=1, extra_env={"FF_SESSION_ID": "s1"})
    check("an FF Factory agent is an agent too", "belongs to FFBox" in p.stderr, p.stderr)
    check("the refusal names the PR line to write",
          f"Discord: https://discord.com/channels/{GUILD}/{THREAD_NEW}" in p.stderr, p.stderr)
    p = run(tmp, "thread", THREAD_NEW, extra_env=agent)
    check("reading a thread is still fine", p.returncode == 0, p.stderr)
    p = run(tmp, "post", "dev_chat", "--text", "hello", extra_env=agent)
    check("other channels are untouched", p.returncode == 0 and POSTED[-1]["path"] == f"/channels/{DEVCHAT}/messages", p.stderr)
    POSTED.clear()
    p = run(tmp, "close", THREAD_NEW)
    check("FFBox's own harness (no agent markers) still closes its threads",
          p.returncode == 0 and POSTED[-1]["path"] == f"/channels/{THREAD_NEW}", p.stderr)
    print("an ffbox/* branch's thread: FFBox says it merged, agents never do")
    POSTED.clear()
    for text in ("Fixed on develop, it ships with the next build", "Merged, thanks!", "This is live in 0.50.0.52",
                 "Landed the fix"):
        p = run(tmp, "post", FFBOX_WORK, "--text", text, expect_code=1, extra_env=agent)
        check(f"refuses {text!r}", "FFBox's work (ffbox/massdriver-lead-d12t3)" in p.stderr, p.stderr)
    p = run(tmp, "edit", FFBOX_WORK, "901", "--text", "Merged", expect_code=1, extra_env=agent)
    check("and as an edit", "FFBox's work" in p.stderr, p.stderr)
    check("sent none of them", not POSTED, POSTED)
    p = run(tmp, "post", FFBOX_WORK, "--text", "Could you attach your save?", extra_env=agent)
    check("anything else in that thread still goes", p.returncode == 0, p.stderr)
    p = run(tmp, "post", "dev_chat", "--text", "Fixed the doctor check", extra_env=agent)
    check("a fixed-type post where no ffbox/ branch is named still goes", p.returncode == 0, p.stderr)
    p = run(tmp, "post", FFBOX_WORK, "--text", "Merged", "--dry-run")
    check("FFBox's harness itself (no agent markers) posts its notice", p.returncode == 0, p.stderr)

    sys.path.insert(0, HERE)
    import ffdiscord as ffd
    check("ffwatch importing this file is FFBox, whatever its environment",
          not ffd.running_as_agent({"CLAUDECODE": "1"}, {"ffwatch": object()}))
    check("an agent's environment is an agent", ffd.running_as_agent({"CLAUDECODE": "1"}, {}))
    check("a person's shell is not", not ffd.running_as_agent({}, {}))

    # The list is config: [] turns the refusal off (a person's decision, in their config).
    write_cfg(tmp, {**saved_cfg, "ffbox_owned": []})
    p = run(tmp, "post", "bug_reports", "--text", "x", "--dry-run", extra_env=agent)
    check("ffbox_owned: [] lets agents write again", p.returncode == 0 and "DRY RUN" in p.stdout, p.stderr)
    write_cfg(tmp, saved_cfg)

    print("rename")
    POSTED.clear()
    p = run(tmp, "rename", THREAD_NEW, "Crash placing a solar panel")
    check("an open thread gets one PATCH, with the name and nothing else",
          len(POSTED) == 1 and POSTED[0]["path"] == f"/channels/{THREAD_NEW}"
          and POSTED[0]["body"] == {"name": "Crash placing a solar panel"}, POSTED)
    POSTED.clear()
    p = run(tmp, "rename", "70002", "Typo")
    # DISCORD REFUSES ANY EDIT TO AN ARCHIVED THREAD but unarchiving it, so the name has to ride
    # on the unarchive -- and a rename is not a reason to reopen a report somebody filed away.
    check("an archived thread is renamed in the same request that unarchives it",
          POSTED and POSTED[0]["body"] == {"name": "Typo", "archived": False}, POSTED)
    check("and archived again after",
          len(POSTED) == 2 and POSTED[1]["body"] == {"archived": True}, POSTED)
    check("and says so", "still archived" in p.stdout, p.stdout)
    POSTED.clear()
    run(tmp, "rename", THREAD_NEW, "q" * 250)
    check("trims a >100 char name", len(POSTED[-1]["body"]["name"]) == 100, POSTED)
    POSTED.clear()
    p = run(tmp, "rename", THREAD_NEW, "   ", expect_code=1)
    check("refuses a blank name", POSTED == [], p.stderr)
    p = run(tmp, "rename", "70002", "Typo", "--dry-run")
    check("--dry-run touches nothing", POSTED == [] and "DRY RUN" in p.stdout, p.stdout)

    print("doctor")
    p = run(tmp, "doctor")
    check("passes with correct permissions", "All checks passed" in p.stdout, p.stdout)
    check("verifies the message content intent",
          "message content : readable" in p.stdout, p.stdout)
    check("a pinned-message system event is not mistaken for 'intent off'",
          "MESSAGE CONTENT INTENT is almost certainly OFF" not in p.stdout, p.stdout)

    print("doctor with a bad token")
    env_home = tempfile.mkdtemp(prefix="ffdiscord-bad-")
    write_cfg(env_home, {**cfg, "app_token": "WRONG"})
    proc = subprocess.run(
        [sys.executable, os.path.join(HERE, "ffdiscord.py"), "doctor"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env={**os.environ, "FFDISCORD_API": f"http://127.0.0.1:{PORT[0]}",
             "FFDISCORD_HOME": env_home, "FFBOX_CONFIG_DIR": env_home,
             "FFDISCORD_APP_TOKEN": "WRONG"},
    )
    check("reports a revoked/bad token clearly",
          "revoked" in proc.stderr or "401" in proc.stderr, proc.stderr)

    print("config key names (app_token / server_id)")

    def run_bare(home, *argv, **env_extra):
        """Like run(), but WITHOUT a token in the environment.

        The point of these checks is what the FILE alone can authenticate with, and run()
        always exports a token, which would mask a config that does not work on its own.
        """
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("FFDISCORD_") and k not in ("DISCORD_TOKEN", "FFBOX_SECRETS")}
        env["FFDISCORD_API"] = f"http://127.0.0.1:{PORT[0]}"
        env["FFDISCORD_HOME"] = home
        env["FFBOX_CONFIG_DIR"] = home
        env.update(env_extra)
        return subprocess.run(
            [sys.executable, os.path.join(HERE, "ffdiscord.py"), *argv],
            capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)

    def home_with(cfg_dict, **rest):
        home = tempfile.mkdtemp(prefix="ffdiscord-keys-")
        write_cfg(home, cfg_dict, **rest)
        return home

    live = {"channels": {"bug_reports": FORUM, "dev_chat": DEVCHAT, "ask_claude": ASKCLAUDE},
            "mentions": {"ben": BEN, "lothsahn": LOTH}}

    h = home_with({**live, "app_token": "TESTTOKEN", "server_id": GUILD})
    check("the file authenticates on its own",
          "bug-reports" in run_bare(h, "channels").stdout)

    h = home_with({**live, "server_id": GUILD})
    check("so does the env var, with no token in the file",
          "bug-reports" in run_bare(h, "channels", FFDISCORD_APP_TOKEN="TESTTOKEN").stdout)

    # ENV BEATS FILE, which is the whole reason a container can be handed a token without one
    # being written to a disk it can read back.
    h = home_with({**live, "app_token": "WRONG", "server_id": GUILD})
    check("and the env var wins over a token in the file",
          "bug-reports" in run_bare(h, "channels", FFDISCORD_APP_TOKEN="TESTTOKEN").stdout)

    # `token` is not a key anything reads any more. It is still redacted, because `config`
    # prints the section verbatim and a stray key holding a secret must not be the one that
    # gets through.
    h = home_with({**live, "app_token": "TESTTOKEN", "token": "TESTTOKEN", "server_id": GUILD})
    out = run_bare(h, "config").stdout
    check("redaction covers a stray token key as well as app_token",
          "TESTTOKEN" not in out, out)

    # A NAME INSTEAD OF A TOKEN, so config.json carries no secret. The units have secrets.env in
    # their environment; a shell does not, so the file beside the config is read for that one name.
    print("app_token naming a secrets.env variable")
    no_secrets = os.path.join(tempfile.mkdtemp(prefix="ffdiscord-nosecrets-"), "secrets.env")
    h = home_with({**live, "app_token": "DISCORD_TOKEN", "server_id": GUILD})
    check("a name is looked up in the environment",
          "bug-reports" in run_bare(h, "channels", DISCORD_TOKEN="TESTTOKEN",
                                    FFBOX_SECRETS=no_secrets).stdout)
    with open(os.path.join(h, "secrets.env"), "w", encoding="utf-8") as fh:
        fh.write('# the box keeps other secrets here too\nGH_PR_TOKEN="not this one"\n'
                 'DISCORD_TOKEN="TESTTOKEN"\n')
    p = run_bare(h, "channels")
    check("and in secrets.env beside the config, double quotes and all",
          "bug-reports" in p.stdout, p.stdout + p.stderr)
    out = run_bare(h, "config").stdout
    check("`config` says which variable it read and never prints the token",
          "DISCORD_TOKEN" in out and "TESTTOKEN" not in out, out)
    h = home_with({**live, "app_token": "MISSING_TOKEN", "server_id": GUILD})
    check("FFDISCORD_APP_TOKEN still wins over a name",
          "bug-reports" in run_bare(h, "channels", FFDISCORD_APP_TOKEN="TESTTOKEN",
                                    FFBOX_SECRETS=no_secrets).stdout)
    p = run_bare(h, "channels", FFBOX_SECRETS=no_secrets)
    check("a name that is set nowhere is refused, and the refusal names it",
          p.returncode != 0 and "MISSING_TOKEN" in p.stderr, p.stderr)
    check("rather than being sent to Discord as if it were the token",
          "bug-reports" not in p.stdout, p.stdout)

    # AN OLD CONFIG LEFT BEHIND (w901). LothDesktop kept its token under ~/.config/ffdiscord after the CLI
    # stopped reading it, and a worker had to export the token by hand. The refusal now says where the old
    # file is and how to move it, and `adopt-legacy-config` moves it without printing the token.
    print("an old ~/.config/ffdiscord config")
    fake_home = tempfile.mkdtemp(prefix="ffdiscord-oldhome-")
    os.makedirs(os.path.join(fake_home, ".config", "ffdiscord"))
    with open(os.path.join(fake_home, ".config", "ffdiscord", "config.json"), "w", encoding="utf-8") as fh:
        json.dump({"token": "TESTTOKEN", "guild_id": GUILD, "channels": {"bug_reports": FORUM, "dev_chat": DEVCHAT},
                   "mentions": {"ben": BEN}}, fh)
    homes = {"HOME": fake_home, "USERPROFILE": fake_home}
    h = tempfile.mkdtemp(prefix="ffdiscord-adopt-")
    p = run_bare(h, "channels", FFBOX_SECRETS=os.path.join(h, "secrets.env"), **homes)
    check("no token: the refusal names the old file, the way to move it, and the tool that needs no token",
          p.returncode != 0 and "ffdiscord" in p.stderr and "adopt-legacy-config" in p.stderr
          and "post_as_max" in p.stderr and "TESTTOKEN" not in p.stderr, p.stderr)
    p = run_bare(h, "adopt-legacy-config", "--dry-run", FFBOX_SECRETS=os.path.join(h, "secrets.env"), **homes)
    check("--dry-run changes nothing", p.returncode == 0 and not os.path.exists(os.path.join(h, "config.json"))
          and not os.path.exists(os.path.join(h, "secrets.env")), p.stdout + p.stderr)
    p = run_bare(h, "adopt-legacy-config", FFBOX_SECRETS=os.path.join(h, "secrets.env"), **homes)
    check("adopt: succeeds and never prints the token", p.returncode == 0 and "TESTTOKEN" not in p.stdout + p.stderr
          and "not shown" in p.stdout, p.stdout + p.stderr)
    moved = read_cfg(h)
    check("the section is in the current layout: app_token names a variable, server_id not guild_id, the rest carried",
          moved.get("app_token") == "DISCORD_TOKEN" and moved.get("server_id") == GUILD and "guild_id" not in moved
          and "token" not in moved and moved["channels"]["dev_chat"] == DEVCHAT and moved["mentions"] == {"ben": BEN}, moved)
    with open(os.path.join(h, "secrets.env"), encoding="utf-8") as fh:
        check("the token is in secrets.env", 'DISCORD_TOKEN="TESTTOKEN"' in fh.read())
    if os.name == "posix":
        check("owner-only", oct(os.stat(os.path.join(h, "secrets.env")).st_mode & 0o777) == "0o600")
    p = run_bare(h, "channels", FFBOX_SECRETS=os.path.join(h, "secrets.env"), **homes)
    check("and then it authenticates on its own", "bug-reports" in p.stdout, p.stdout + p.stderr)
    p = run_bare(h, "adopt-legacy-config", FFBOX_SECRETS=os.path.join(h, "secrets.env"), **homes)
    check("a second run refuses to replace a token that is there", p.returncode != 0 and "already has" in p.stderr, p.stderr)
    check("the old file is left in place", os.path.isfile(os.path.join(fake_home, ".config", "ffdiscord", "config.json")))

    print("resolve-channels")
    # Aliases are snake_case (they are JSON keys); Discord channel names are hyphenated.
    blank_home = home_with({"app_token": "TESTTOKEN", "server_id": GUILD,
                            "channels": {"dev_chat": "", "ask_claude": ASKCLAUDE,
                                         "nope_not_here": ""}})
    p = run_bare(blank_home, "resolve-channels")
    check("matches a snake_case alias to a hyphenated channel name",
          f"dev_chat" in p.stdout and DEVCHAT in p.stdout, p.stdout)
    check("says nothing was saved without --write",
          "nothing was saved" in p.stdout, p.stdout)
    check("reports an alias with no matching channel",
          "nope_not_here" in p.stdout and "no channel matches" in p.stdout, p.stdout)
    check("and really did not write", read_cfg(blank_home)["channels"]["dev_chat"] == "")

    p = run_bare(blank_home, "resolve-channels", "--write")
    written = read_cfg(blank_home)
    check("--write fills the blank in", written["channels"]["dev_chat"] == DEVCHAT, p.stdout)
    check("leaves an already-set alias alone",
          written["channels"]["ask_claude"] == ASKCLAUDE)
    check("leaves an unresolvable alias blank rather than guessing",
          written["channels"]["nope_not_here"] == "")
    check("does not bake the env token into the file it writes",
          "app_token" in written and written["app_token"] == "TESTTOKEN")

    p = run_bare(home_with({"app_token": "TESTTOKEN", "server_id": GUILD,
                            "channels": {"ask_claude": ASKCLAUDE}}), "resolve-channels")
    check("re-running with nothing blank is a clean no-op",
          "nothing to resolve" in p.stdout, p.stdout)

    # A blank alias used to short-circuit to "", sending an empty id down a /channels/ path.
    # ask_claude is the alias with a messages route on the mock, so a successful read proves
    # the fall-through resolved #ask-claude by NAME and not to "".
    blank2 = home_with({"app_token": "TESTTOKEN", "server_id": GUILD,
                        "channels": {"ask_claude": ""}})
    p = run_bare(blank2, "read", "ask_claude", "--limit", "1")
    check("a blank alias falls through to the name lookup instead of resolving to ''",
          p.returncode == 0, p.stdout + p.stderr)

    # ...and the lookup happens ONCE. The name match is a round trip to /guilds/<id>/channels
    # on every command otherwise, and worse, it leaves the config permanently unable to say
    # which channel it means: the answer lives on Discord, where a rename changes it.
    after = read_cfg(blank2)
    check("and the id it found is written back to the config",
          after["channels"]["ask_claude"] == ASKCLAUDE, after["channels"])
    check("the save is announced on stderr, not mixed into the command's output",
          "resolved channels.ask_claude" in p.stderr and "resolved" not in p.stdout,
          p.stderr)
    check("nothing else in the section was disturbed",
          after["app_token"] == "TESTTOKEN" and after["server_id"] == GUILD, after)

    # THE FILE HAS OTHER OWNERS. ffwatch's watch block, the container limits and the CI runner
    # pool share this document, and a write that rebuilt it from the section alone would delete
    # them — the whole box, silently unconfigured, because a channel id got filled in.
    shared = home_with({"app_token": "TESTTOKEN", "server_id": GUILD,
                        "channels": {"ask_claude": ""}},
                       watch={"ask_claude": {"kind": "ask", "ping": False}},
                       max_concurrent_runs=6)
    run_bare(shared, "read", "ask_claude", "--limit", "1")
    doc = read_cfg(shared, whole=True)
    check("a write-back carries the rest of the ffbox config through untouched",
          doc.get("max_concurrent_runs") == 6
          and (doc.get("watch") or {}).get("ask_claude", {}).get("kind") == "ask", doc)
    check("and still wrote the id it resolved",
          doc["discord"]["channels"]["ask_claude"] == ASKCLAUDE, doc.get("discord"))

    # `set` goes through the same read-modify-write, and is the command an operator runs by
    # hand on a live box with everything else already in the file.
    run_bare(shared, "set", "channels.dev_chat", DEVCHAT)
    doc = read_cfg(shared, whole=True)
    check("`set` writes into the section without touching the rest of the file",
          doc["discord"]["channels"]["dev_chat"] == DEVCHAT
          and doc.get("max_concurrent_runs") == 6, doc)
    check("and does not persist a value that only came from the environment",
          "FFDISCORD_APP_TOKEN" not in doc["discord"], doc["discord"])

    # An alias nobody DECLARED is resolved for the one command and not remembered: the config
    # is where a box says which channels it is for, and a name typed at a prompt is not that.
    undeclared = home_with({"app_token": "TESTTOKEN", "server_id": GUILD, "channels": {}})
    p = run_bare(undeclared, "read", "#ask-claude", "--limit", "1")
    check("a bare #channel-name still resolves for the command", p.returncode == 0,
          p.stdout + p.stderr)
    check("but is not written into the channels table",
          read_cfg(undeclared)["channels"] == {})

    print("concurrent cursor writes (two sessions on one machine)")
    conc = tempfile.mkdtemp(prefix="ffdiscord-conc-")
    write_cfg(conc, cfg)
    env = {**os.environ, "FFDISCORD_API": f"http://127.0.0.1:{PORT[0]}",
           "FFDISCORD_HOME": conc, "FFBOX_CONFIG_DIR": conc,
           "FFDISCORD_APP_TOKEN": "TESTTOKEN"}
    # The always-on answerer and the periodic triage loop advance different cursors at
    # the same time; neither may erase the other.
    procs = [
        subprocess.Popen([sys.executable, os.path.join(HERE, "ffdiscord.py"),
                          "mark-seen", f"key{i}", str(900000000000000000 + i)],
                         env=env, stdout=subprocess.DEVNULL)
        for i in range(12)
    ]
    for pr in procs:
        pr.wait()
    with open(os.path.join(conc, "state.json")) as fh:
        final = json.load(fh)
    check("no cursor is lost when sessions write concurrently",
          len(final) == 12, f"only {len(final)}/12 survived: {sorted(final)}")

    print("emoji output (Windows cp1252 console)")
    # Channel names and player messages routinely contain emoji; a cp1252 console raises
    # UnicodeEncodeError on the first one unless the CLI forces UTF-8 on its streams.
    env = {**os.environ, "FFDISCORD_API": f"http://127.0.0.1:{PORT[0]}",
           "FFDISCORD_HOME": tmp, "FFBOX_CONFIG_DIR": tmp, "FFDISCORD_APP_TOKEN": "TESTTOKEN",
           "PYTHONIOENCODING": "cp1252"}
    pr = subprocess.run([sys.executable, os.path.join(HERE, "ffdiscord.py"), "channels"],
                        capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    check("emoji channel names survive a cp1252 console",
          pr.returncode == 0 and "UnicodeEncodeError" not in pr.stderr, pr.stderr[-300:])

    print("FF_MAX_EVENTS (FF Factory's Max page)")
    events = os.path.join(tmp, "ff", "max-events.jsonl")
    fenv = {"FF_MAX_EVENTS": events, "FF_SESSION_ID": "sess-1"}
    run(tmp, "post", "dev_chat", "--text", "first line\nsecond line", extra_env=fenv)
    run(tmp, "post", "ask_claude", "--text", "an answer", "--reply-to", "123", extra_env=fenv)
    run(tmp, "thread-create", "ask_claude", "123", "--name", "How do mass drivers aim?", extra_env=fenv)
    run(tmp, "close", "70001", extra_env=fenv)
    # 70002, not a thread in #bug-reports: FF_SESSION_ID marks an agent, and FFBox's threads refuse agents.
    run(tmp, "rename", "70002", "Connectors stop", extra_env=fenv)
    run(tmp, "edit", "dev_chat", "555", "--text", "fixed wording", extra_env=fenv)
    run(tmp, "post", "dev_chat", "--text", "nope", "--dry-run", extra_env=fenv)
    p = run(tmp, "post", NOPERM, "--text", "0.50.0.46 is live", extra_env=fenv, expect_code=1)
    check("a refused post still fails the command", "403" in p.stderr, p.stderr)
    run(tmp, "react", "dev_chat", "555", "👀", extra_env=fenv)
    with open(events, encoding="utf-8") as fh:
        lines = [json.loads(line) for line in fh]
    check("one line per write, none for a dry run or a reaction",
          [e["action"] for e in lines] == ["post", "reply", "thread_create", "close", "rename", "edit", "post"],
          [e["action"] for e in lines])
    first = lines[0]
    check("a post: channel, alias, server, message, first line, session",
          first["v"] == 1 and first["ok"] is True and first["channel_id"] == DEVCHAT
          and first["channel"] == "dev_chat" and first["guild_id"] == GUILD
          and first["message_id"] == "900000000000009999" and first["text"] == "first line"
          and first["session"] == "sess-1" and first["error"] is None, first)
    check("the time is UTC ISO", first["at"].endswith("Z") and "T" in first["at"], first["at"])
    tc = lines[2]
    check("thread-create: the parent channel, the starter message, the new thread, its name",
          tc["channel_id"] == ASKCLAUDE and tc["message_id"] == "123"
          and tc["thread_id"] == "900000000000009999" and tc["text"] == "How do mass drivers aim?", tc)
    check("close names the thread", lines[3]["thread_id"] == "70001" and lines[3]["channel_id"] == "70001", lines[3])
    check("rename: the thread and its new name, done",
          lines[4]["ok"] is True and lines[4]["thread_id"] == "70002" and lines[4]["text"] == "Connectors stop", lines[4])
    bad = lines[-1]
    check("a refused post is recorded with Discord's reason",
          bad["ok"] is False and bad["error"] == "HTTP 403: Missing Permissions"
          and bad["channel_id"] == NOPERM and bad["text"] == "0.50.0.46 is live", bad)
    check("no line carries the token", all("TESTTOKEN" not in json.dumps(e) for e in lines))
    n_lines = len(lines)
    run(tmp, "post", "dev_chat", "--text", "outside FF Factory")
    with open(events, encoding="utf-8") as fh:
        check("without FF_MAX_EVENTS nothing is written", len(fh.readlines()) == n_lines)
    blocked = os.path.join(tmp, "not-a-dir")
    with open(blocked, "w") as fh:
        fh.write("x")
    p = run(tmp, "post", "dev_chat", "--text", "still posts", extra_env={"FF_MAX_EVENTS": os.path.join(blocked, "e.jsonl")})
    check("an unwritable events file never fails the command", p.returncode == 0, p.stderr)

    print("config redaction")
    p = run(tmp, "config")
    check("never prints the token", "TESTTOKEN" not in p.stdout, p.stdout)

    srv.shutdown()
    print()
    if FAILURES:
        print(f"FAILED: {len(FAILURES)} check(s): {', '.join(FAILURES)}")
        return 1
    print("All ffdiscord checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
