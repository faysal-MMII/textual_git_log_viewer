import subprocess
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Input, Button, Label, DataTable
from textual.containers import Horizontal

class GitLogViewerApp(App):
    CSS = """
    Screen { padding: 1; }
    Horizontal { height: auto; margin-bottom: 1; }
    Input { width: 1fr; margin-right: 1; }
    DataTable { height: 25; border: solid green; }
    Label { margin-bottom: 1; }
    """

    BINDINGS = [("q", "quit", "Quit")]

    def compose(self) -> ComposeResult:
        yield Header()
        yield Label("Git Repository Path:")
        yield Horizontal(
            Input(placeholder="/path/to/repo", id="repo_input"),
            Button("Load Log", id="load", variant="primary"),
        )
        yield Label("Filter by author or message:")
        yield Horizontal(
            Input(placeholder="search...", id="filter_input"),
            Button("Filter", id="filter", variant="default"),
            Button("Clear", id="clear", variant="warning"),
        )
        yield DataTable(id="log_table")
        yield Label("", id="status")
        yield Footer()

    def on_mount(self) -> None:
        table = self.query_one("#log_table", DataTable)
        table.add_columns("Hash", "Author", "Date", "Message")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "load":
            self.load_log()
        elif event.button.id == "filter":
            self.filter_log()
        elif event.button.id == "clear":
            self.clear_filter()

    def get_commits(self, repo, search=None):
        cmd = [
            "git", "-C", repo, "log",
            "--pretty=format:%h|%an|%ad|%s",
            "--date=short", "--max-count=100"
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            return None, result.stderr.strip()
        commits = []
        for line in result.stdout.strip().split("\n"):
            if not line:
                continue
            parts = line.split("|", 3)
            if len(parts) == 4:
                commits.append(tuple(parts))
        if search:
            s = search.lower()
            commits = [c for c in commits if s in c[1].lower() or s in c[3].lower()]
        return commits, None

    def load_log(self):
        repo = self.query_one("#repo_input", Input).value.strip()
        status = self.query_one("#status", Label)
        table = self.query_one("#log_table", DataTable)
        table.clear()
        commits, err = self.get_commits(repo)
        if err:
            status.update(f"[red]{err}[/red]")
            return
        for commit in commits:
            table.add_row(*commit)
        status.update(f"[green]Loaded {len(commits)} commits.[/green]")

    def filter_log(self):
        repo = self.query_one("#repo_input", Input).value.strip()
        search = self.query_one("#filter_input", Input).value.strip()
        status = self.query_one("#status", Label)
        table = self.query_one("#log_table", DataTable)
        table.clear()
        commits, err = self.get_commits(repo, search)
        if err:
            status.update(f"[red]{err}[/red]")
            return
        for commit in commits:
            table.add_row(*commit)
        status.update(f"[green]{len(commits)} commit(s) matched.[/green]")

    def clear_filter(self):
        self.query_one("#filter_input", Input).value = ""
        self.load_log()

if __name__ == "__main__":
    GitLogViewerApp().run()