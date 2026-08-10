#!/usr/bin/env python3
"""
KeepTUI — Terminal Google Keep
A keyboard-first note manager built for the terminal.
"""

import sqlite3
import os
from datetime import datetime
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Input, Static, Button, TextArea, Label
from textual.containers import Container, Horizontal, Vertical, ScrollableContainer
from textual.screen import ModalScreen
from textual.binding import Binding
from textual.reactive import reactive
from rich.panel import Panel
from rich.text import Text
from rich.markup import escape

DB = os.path.expanduser("~/.keeptui.db")

NOTE_COLORS = {
    "default": "#1e293b",
    "red":     "#7f1d1d",
    "orange":  "#7c2d12",
    "yellow":  "#713f12",
    "green":   "#14532d",
    "teal":    "#134e4a",
    "blue":    "#1e3a5f",
    "purple":  "#4a1d96",
    "pink":    "#831843",
    "gray":    "#374151",
}

COLOR_EMOJI = {
    "default": "⬛", "red": "🔴", "orange": "🟠",
    "yellow": "🟡", "green": "🟢", "teal": "🩵",
    "blue": "🔵", "purple": "🟣", "pink": "🩷", "gray": "⚫",
}

# ── Database ───────────────────────────────────────────────────────────────────

def init_db():
    con = sqlite3.connect(DB)
    con.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            title      TEXT    DEFAULT '',
            body       TEXT    DEFAULT '',
            color      TEXT    DEFAULT 'default',
            pinned     INTEGER DEFAULT 0,
            label      TEXT    DEFAULT '',
            created_at TEXT,
            updated_at TEXT
        )
    """)
    con.commit()
    con.close()

def _q(sql, params=()):
    con = sqlite3.connect(DB)
    cur = con.execute(sql, params)
    rows = cur.fetchall()
    con.commit()
    con.close()
    return rows

def _now():
    return datetime.now().isoformat()

def get_notes(search=""):
    if search:
        like = f"%{search}%"
        return _q(
            "SELECT id,title,body,color,pinned,label,created_at FROM notes "
            "WHERE title LIKE ? OR body LIKE ? OR label LIKE ? "
            "ORDER BY pinned DESC, updated_at DESC",
            (like, like, like),
        )
    return _q(
        "SELECT id,title,body,color,pinned,label,created_at FROM notes "
        "ORDER BY pinned DESC, updated_at DESC"
    )

def create_note(title, body, color="default", label=""):
    _q(
        "INSERT INTO notes (title,body,color,pinned,label,created_at,updated_at) "
        "VALUES (?,?,?,0,?,?,?)",
        (title, body, color, label, _now(), _now()),
    )

def update_note(nid, title, body, color, label):
    _q(
        "UPDATE notes SET title=?,body=?,color=?,label=?,updated_at=? WHERE id=?",
        (title, body, color, label, _now(), nid),
    )

def toggle_pin(nid):
    _q("UPDATE notes SET pinned = 1 - pinned WHERE id=?", (nid,))

def delete_note(nid):
    _q("DELETE FROM notes WHERE id=?", (nid,))

def set_color(nid, color):
    _q("UPDATE notes SET color=?,updated_at=? WHERE id=?", (color, _now(), nid))

# ── Modals ─────────────────────────────────────────────────────────────────────

class NoteModal(ModalScreen):
    BINDINGS = [
        Binding("ctrl+s", "save", "Save"),
        Binding("escape", "dismiss(None)", "Cancel"),
    ]

    def __init__(self, note=None):
        super().__init__()
        self.note = note

    def compose(self) -> ComposeResult:
        title_v = self.note[1] if self.note else ""
        body_v  = self.note[2] if self.note else ""
        label_v = self.note[5] if self.note else ""
        heading = "── EDIT NOTE ──" if self.note else "── NEW NOTE ──"
        with Container(id="note-modal"):
            yield Label(heading, id="modal-heading")
            yield Input(value=title_v, placeholder="Title…", id="inp-title")
            yield TextArea(body_v, id="inp-body")
            yield Input(value=label_v, placeholder="#label (optional)", id="inp-label")
            with Horizontal(id="modal-btns"):
                yield Button("💾  Save  [Ctrl+S]", id="btn-save", variant="primary")
                yield Button("✖  Cancel [Esc]", id="btn-cancel")

    def action_save(self):
        title = self.query_one("#inp-title", Input).value.strip()
        body  = self.query_one("#inp-body",  TextArea).text.strip()
        label = self.query_one("#inp-label", Input).value.strip()
        self.dismiss({"title": title, "body": body, "label": label} if (title or body) else None)

    def on_button_pressed(self, e: Button.Pressed):
        self.action_save() if e.button.id == "btn-save" else self.dismiss(None)


class ColorModal(ModalScreen):
    BINDINGS = [Binding("escape", "dismiss(None)", "Cancel")]

    def compose(self) -> ComposeResult:
        with Container(id="color-modal"):
            yield Label("── PICK A COLOR ──", id="modal-heading")
            with Horizontal(id="color-row"):
                for name, emoji in COLOR_EMOJI.items():
                    yield Button(f"{emoji} {name}", id=f"clr-{name}", classes="clr-btn")

    def on_button_pressed(self, e: Button.Pressed):
        bid = e.button.id
        self.dismiss(bid[4:] if bid.startswith("clr-") else None)


class ConfirmModal(ModalScreen):
    BINDINGS = [Binding("escape", "dismiss(False)", "Cancel")]

    def compose(self) -> ComposeResult:
        with Container(id="confirm-modal"):
            yield Label("🗑  Delete this note?", id="modal-heading")
            with Horizontal(id="modal-btns"):
                yield Button("Yes, delete", id="btn-yes", variant="error")
                yield Button("Cancel", id="btn-no")

    def on_button_pressed(self, e: Button.Pressed):
        self.dismiss(e.button.id == "btn-yes")


# ── Note Card ──────────────────────────────────────────────────────────────────

class NoteCard(Static, can_focus=True):
    def __init__(self, note, **kwargs):
        super().__init__(**kwargs)
        self.note_data = note
        (self.nid, self.n_title, self.n_body,
         self.color, self.pinned, self.label, self.created_at) = note
        bg = NOTE_COLORS.get(self.color, NOTE_COLORS["default"])
        self.styles.background = bg

    def render(self):
        bg     = NOTE_COLORS.get(self.color, NOTE_COLORS["default"])
        border = "bright_white" if self.has_focus else "grey50"
        title_line = f"[bold white]{escape(self.n_title)}[/]" if self.n_title else "[dim]Untitled[/]"
        preview    = self.n_body[:90] + ("…" if len(self.n_body) > 90 else "")
        meta_parts = []
        if self.pinned:
            meta_parts.append("📌")
        if self.label:
            meta_parts.append(f"[dim]#{escape(self.label)}[/]")
        meta = "  ".join(meta_parts)
        body = title_line
        if preview:
            body += f"\n[dim]{escape(preview)}[/]"
        if meta:
            body += f"\n\n{meta}"
        return Panel(body, border_style=border, style=f"on {bg}", padding=(0, 1))


# ── Main App ───────────────────────────────────────────────────────────────────

class KeepTUI(App):
    TITLE     = "KeepTUI"
    SUB_TITLE = "Terminal Google Keep"

    CSS = """
    Screen { background: #0f172a; }
    #search { margin: 1 2; background: #1e293b; border: solid #334155; color: white; }
    #grid-wrap { height: 1fr; margin: 0 1; }
    #grid {
        layout: grid;
        grid-size: 3;
        grid-gutter: 1 2;
        padding: 1;
    }
    NoteCard { height: 10; }
    NoteCard:focus { border: tall #60a5fa; }
    #empty { margin: 2 4; color: #475569; }
    #note-modal, #color-modal, #confirm-modal {
        background: #1e293b;
        border: double #60a5fa;
        padding: 1 2;
        width: 72;
        height: auto;
        align: center middle;
    }
    #modal-heading { color: #60a5fa; text-style: bold; margin-bottom: 1; }
    #inp-title  { background: #0f172a; border: solid #334155; color: white; margin-bottom: 1; }
    #inp-body   { height: 10; background: #0f172a; border: solid #334155; color: white; margin-bottom: 1; }
    #inp-label  { background: #0f172a; border: solid #334155; color: white; margin-bottom: 1; }
    #modal-btns { align: right middle; margin-top: 1; }
    #color-row  { flex-wrap: wrap; height: auto; margin-top: 1; }
    .clr-btn    { margin: 0 1 1 0; min-width: 13; }
    """

    BINDINGS = [
        Binding("n",      "new_note",     "New",    show=True),
        Binding("e",      "edit_note",    "Edit",   show=True),
        Binding("d",      "del_note",     "Delete", show=True),
        Binding("p",      "pin_note",     "Pin",    show=True),
        Binding("c",      "color_note",   "Color",  show=True),
        Binding("/",      "focus_search", "Search", show=True),
        Binding("escape", "blur_search",  "Clear",  show=False),
        Binding("q",      "quit",         "Quit",   show=True),
    ]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield Input(placeholder="🔍  Search notes…", id="search")
        with ScrollableContainer(id="grid-wrap"):
            yield Container(id="grid")
        yield Footer()

    def on_mount(self):
        init_db()
        self._reload()

    def _search_val(self):
        return self.query_one("#search", Input).value

    def _focused_card(self):
        f = self.focused
        return f if isinstance(f, NoteCard) else None

    def _reload(self, search=None):
        if search is None:
            search = self._search_val()
        grid = self.query_one("#grid", Container)
        grid.remove_children()
        notes = get_notes(search)
        if not notes:
            grid.mount(Static("[dim]  No notes yet — press [bold]n[/bold] to create one.[/dim]", id="empty"))
            return
        for note in notes:
            grid.mount(NoteCard(note, id=f"card-{note[0]}"))
        cards = self.query("NoteCard")
        if cards:
            cards.first().focus()

    def on_input_changed(self, e: Input.Changed):
        if e.input.id == "search":
            self._reload(e.value)

    def action_focus_search(self):
        self.query_one("#search", Input).focus()

    def action_blur_search(self):
        sb = self.query_one("#search", Input)
        if sb.value:
            sb.value = ""
        else:
            cards = self.query("NoteCard")
            if cards:
                cards.first().focus()

    def action_new_note(self):
        def cb(result):
            if result:
                create_note(result["title"], result["body"], label=result["label"])
                self._reload()
        self.push_screen(NoteModal(), cb)

    def action_edit_note(self):
        card = self._focused_card()
        if not card:
            return
        def cb(result):
            if result:
                update_note(card.nid, result["title"], result["body"], card.color, result["label"])
                self._reload()
        self.push_screen(NoteModal(card.note_data), cb)

    def action_del_note(self):
        card = self._focused_card()
        if not card:
            return
        def cb(confirmed):
            if confirmed:
                delete_note(card.nid)
                self._reload()
        self.push_screen(ConfirmModal(), cb)

    def action_pin_note(self):
        card = self._focused_card()
        if not card:
            return
        toggle_pin(card.nid)
        self._reload()

    def action_color_note(self):
        card = self._focused_card()
        if not card:
            return
        def cb(color):
            if color:
                set_color(card.nid, color)
                self._reload()
        self.push_screen(ColorModal(), cb)


if __name__ == "__main__":
    KeepTUI().run()
