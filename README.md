# 📓 KeepTUI

**A keyboard-first Terminal UI clone of Google Keep.**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Textual](https://img.shields.io/badge/Textual-TUI-6366f1?style=for-the-badge)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

KeepTUI brings the Google Keep experience straight to your terminal — a rich, color-coded, searchable note board powered by Textual and SQLite, all driven from the keyboard.

---

## ✨ Features

| Feature | Details |
|---|---|
| 📝 **CRUD Notes** | Create, read, update, and delete notes instantly |
| 📌 **Pin Notes** | Pinned notes float to the top of the board |
| 🎨 **10 Colors** | Color-code notes just like Google Keep |
| 🔍 **Live Search** | Real-time filtering across title, body, and labels |
| 🏷️ **Labels** | Tag notes with `#labels` for quick categorization |
| 💾 **Persistent** | SQLite database stored at `~/.keeptui.db` |
| ⌨️ **Keyboard-first** | Full navigation without ever touching the mouse |
| 🖥️ **3-Column Grid** | Card-based board layout matching Google Keep's feel |

---

## 🚀 Installation

```bash
git clone https://github.com/chambtai-sys/KeepTUI.git
cd KeepTUI
pip install -r requirements.txt
python keeptui.py
```

---

## ⌨️ Keyboard Shortcuts

| Key | Action |
|---|---|
| `n` | Create a new note |
| `e` | Edit the focused note |
| `d` | Delete the focused note |
| `p` | Toggle pin on the focused note |
| `c` | Pick a color for the focused note |
| `/` | Jump to the search bar |
| `Esc` | Clear search / return to board |
| `Ctrl+S` | Save a note in the editor |
| `Tab` | Move between note cards |
| `q` | Quit KeepTUI |

---

## 🎨 Available Colors

`default` · `red` · `orange` · `yellow` · `green` · `teal` · `blue` · `purple` · `pink` · `gray`

---

## 🗂️ Project Structure

```
KeepTUI/
├── keeptui.py       # Main TUI application
├── requirements.txt # Python dependencies
├── README.md        # Documentation
└── LICENSE          # MIT License
```

---

## 📜 License

This project is licensed under the [MIT License](LICENSE).
