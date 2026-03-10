"""RAG Assistant CLI — Typer-based command interface.

Usage:
    python scripts/cli.py --help
    python scripts/cli.py ask "Wat zijn de facturatieregels?"
    python scripts/cli.py status
    python scripts/cli.py ingest
    python scripts/cli.py docs
    python scripts/cli.py history list
    python scripts/cli.py evaluate
"""

from __future__ import annotations

import json
import logging
import shutil
import sys
from pathlib import Path
from typing import Optional

# Ensure project root is on the path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

# ── suppress noisy library logs ─────────────────────────────────────────
logging.basicConfig(level=logging.WARNING, format="%(levelname)s  %(message)s")
logging.getLogger("chromadb").setLevel(logging.ERROR)
logging.getLogger("openai").setLevel(logging.ERROR)
logging.getLogger("httpx").setLevel(logging.ERROR)

console = Console()
app = typer.Typer(
    name="rag",
    help="RAG Assistant — vraag documenten, beheer de index & geschiedenis.",
    rich_markup_mode="rich",
    add_completion=False,
)

# Sub-app for history commands
history_app = typer.Typer(
    name="history",
    help="Beheer de vraaggeschiedenis.",
    rich_markup_mode="rich",
    add_completion=False,
)
app.add_typer(history_app, name="history")


# ── Helpers ─────────────────────────────────────────────────────────────

def _authority_label(score: float) -> str:
    if score >= 0.85:
        return "[bold green]Zeer hoog[/]"
    if score >= 0.70:
        return "[green]Hoog[/]"
    if score >= 0.50:
        return "[yellow]Gemiddeld[/]"
    if score >= 0.30:
        return "[orange3]Laag[/]"
    return "[red]Zeer laag[/]"


def _group_label(group: str) -> str:
    mapping = {
        "official": "[bold yellow]Official[/]",
        "historical": "[orange3]Historical[/]",
        "internal": "[dim]Internal[/]",
        "archived": "[italic dim]Archived[/]",
    }
    return mapping.get(group, group)


# ── ask ─────────────────────────────────────────────────────────────────

@app.command()
def ask(
    question: str = typer.Argument(..., help="De vraag die je wilt stellen."),
    save: bool = typer.Option(True, "--save/--no-save", help="Sla op in geschiedenis."),
    output_json: bool = typer.Option(False, "--json", help="Geef ruwe JSON output."),
):
    """[bold]Stel een vraag[/bold] aan de RAG assistent."""
    from app.retrieval.retrieval_pipeline import RetrievalPipeline
    from app.generation.answer_generator import AnswerGenerator
    from app.history import HistoryStore

    with console.status("[bold cyan]Antwoord ophalen…[/]", spinner="dots"):
        pipeline = RetrievalPipeline()
        generator = AnswerGenerator()
        chunks = pipeline.retrieve(question)
        result = generator.generate(question, chunks)

    if output_json:
        console.print_json(json.dumps({
            "question": question,
            "answer": result.answer,
            "sources": result.sources,
            "notes": result.notes,
        }))
    else:
        console.print(Panel(
            f"[bold]{question}[/bold]",
            title="[cyan]Vraag[/cyan]",
            border_style="cyan",
        ))
        console.print(Panel(
            result.answer,
            title="[green]Antwoord[/green]",
            border_style="green",
        ))

        if result.sources:
            console.print("\n[bold]Bronnen:[/bold]")
            for s in result.sources:
                console.print(f"  [dim]•[/dim] {s}")

        if result.notes:
            console.print("\n[bold]Notities:[/bold]")
            for n in result.notes:
                console.print(f"  [dim]•[/dim] {n}")

        if result.retrieved_chunks:
            best = result.retrieved_chunks[0].final_score
            label = "Sterk" if best > 0.65 else "Gedeeltelijk" if best > 0.4 else "Laag"
            console.print(f"\n[dim]Vertrouwen: {label} (beste score: {best:.2f})[/dim]")

    if save:
        store = HistoryStore()
        hid = store.save(question, result)
        if not output_json:
            console.print(f"\n[dim]Opgeslagen in geschiedenis  id={hid}[/dim]")


# ── ingest ───────────────────────────────────────────────────────────────

@app.command()
def ingest(
    docs_dir: Optional[Path] = typer.Option(
        None, "--docs-dir", "-d",
        help="Map met brondocumenten (standaard: data/raw_docs).",
        exists=True, file_okay=False, dir_okay=True,
    ),
):
    """[bold]Indexeer documenten[/bold] in ChromaDB + BM25."""
    from app.ingestion.index_builder import run_ingestion, copy_source_docs
    from app.config import RAW_DOCS_PATH

    if docs_dir and Path(docs_dir).resolve() != Path(RAW_DOCS_PATH).resolve():
        console.print(f"[cyan]Documenten kopiëren van [bold]{docs_dir}[/bold] → raw_docs…[/cyan]")
        copy_source_docs(docs_dir)

    steps = [
        ("Documenten laden", 0.1),
        ("Chunken", 0.3),
        ("Embeddings genereren", 0.5),
        ("Vectors opslaan", 0.7),
        ("BM25 index bouwen", 0.9),
        ("Klaar", 1.0),
    ]

    with console.status("[bold cyan]Bezig met indexeren…[/]", spinner="dots") as status:
        try:
            chunks = run_ingestion(docs_dir)
            num_docs = len({c.metadata.file_name for c in chunks})
            num_chunks = len(chunks)
        except Exception as exc:
            console.print(f"[bold red]Fout tijdens indexeren:[/bold red] {exc}")
            raise typer.Exit(1)

    console.print(Panel(
        f"[green]✓[/green] [bold]{num_docs}[/bold] documenten, [bold]{num_chunks}[/bold] chunks geïndexeerd.",
        title="[green]Indexering voltooid[/green]",
        border_style="green",
    ))


# ── rebuild ───────────────────────────────────────────────────────────────

@app.command()
def rebuild(
    yes: bool = typer.Option(False, "--yes", "-y", help="Sla bevestiging over."),
):
    """[bold]Herbouw de volledige index[/bold] (verwijder + herindexeer)."""
    from app.ingestion.index_builder import run_ingestion
    from app.config import CHROMA_DIR, BM25_INDEX_PATH

    if not yes:
        typer.confirm(
            "Dit verwijdert de huidige vector- en BM25-index volledig. Doorgaan?",
            abort=True,
        )

    chroma_path = Path(CHROMA_DIR)
    bm25_path = Path(BM25_INDEX_PATH)

    with console.status("[bold red]Index verwijderen…[/]", spinner="dots"):
        if chroma_path.exists():
            shutil.rmtree(chroma_path)
            console.print(f"[dim]Verwijderd: {chroma_path}[/dim]")
        if bm25_path.exists():
            bm25_path.unlink()
            console.print(f"[dim]Verwijderd: {bm25_path}[/dim]")

    with console.status("[bold cyan]Herindexeren…[/]", spinner="dots"):
        try:
            chunks = run_ingestion()
            num_docs = len({c.metadata.file_name for c in chunks})
            num_chunks = len(chunks)
        except Exception as exc:
            console.print(f"[bold red]Fout:[/bold red] {exc}")
            raise typer.Exit(1)

    console.print(Panel(
        f"[green]✓[/green] Index herbouwd — [bold]{num_docs}[/bold] documenten, [bold]{num_chunks}[/bold] chunks.",
        title="[green]Rebuild voltooid[/green]",
        border_style="green",
    ))


# ── status ───────────────────────────────────────────────────────────────

@app.command()
def status():
    """[bold]Toon de status[/bold] van de RAG assistent."""
    from app.config import (
        CHROMA_DIR, BM25_INDEX_PATH, RAW_DOCS_PATH,
        EMBEDDING_MODEL, CHAT_MODEL,
        TOP_K_SEMANTIC, TOP_K_BM25, TOP_K_FINAL,
    )
    from app.retrieval.vector_store import VectorStore

    table = Table(show_header=False, box=box.ROUNDED, padding=(0, 1))
    table.add_column("Key", style="dim", min_width=24)
    table.add_column("Value", style="bold")

    # ChromaDB stats
    try:
        vs = VectorStore()
        chunk_count = vs.collection.count()
        # Unique documents from metadata
        results = vs.collection.get(include=["metadatas"])
        seen: set[str] = set()
        groups: dict[str, int] = {}
        for m in results.get("metadatas") or []:
            fname = m.get("file_name", "")
            seen.add(fname)
            g = m.get("source_group", "unknown")
            groups[g] = groups.get(g, 0) + 1
        doc_count = len(seen)
        chroma_ok = True
    except Exception:
        chunk_count = doc_count = 0
        groups = {}
        chroma_ok = False

    bm25_exists = Path(BM25_INDEX_PATH).exists()
    raw_docs = list(Path(RAW_DOCS_PATH).iterdir()) if Path(RAW_DOCS_PATH).exists() else []

    table.add_row("ChromaDB", "[green]✓ beschikbaar[/]" if chroma_ok else "[red]✗ niet gevonden[/]")
    table.add_row("BM25 index", "[green]✓ beschikbaar[/]" if bm25_exists else "[red]✗ niet gevonden[/]")
    table.add_row("Geïndexeerde docs", str(doc_count))
    table.add_row("Chunks (vectoren)", str(chunk_count))
    table.add_row("Brondocumenten", str(len(raw_docs)))
    table.add_row("Embedding model", EMBEDDING_MODEL)
    table.add_row("Chat model", CHAT_MODEL)
    table.add_row("Top-K semantisch", str(TOP_K_SEMANTIC))
    table.add_row("Top-K BM25", str(TOP_K_BM25))
    table.add_row("Top-K finaal", str(TOP_K_FINAL))

    if groups:
        table.add_row("", "")
        for g, cnt in sorted(groups.items()):
            table.add_row(f"  Groep: {g}", str(cnt) + " chunks")

    console.print(Panel(table, title="[cyan]RAG Assistent — Status[/cyan]", border_style="cyan"))


# ── docs ─────────────────────────────────────────────────────────────────

@app.command()
def docs(
    group: Optional[str] = typer.Option(None, "--group", "-g", help="Filter op groep (official/historical/internal/archived)."),
    limit: int = typer.Option(50, "--limit", "-n", help="Maximum aantal rijen."),
):
    """[bold]Toon geïndexeerde documenten[/bold] met metadata."""
    from app.retrieval.vector_store import VectorStore

    with console.status("[bold cyan]Documenten ophalen…[/]", spinner="dots"):
        try:
            vs = VectorStore()
            results = vs.collection.get(include=["metadatas"])
        except Exception as exc:
            console.print(f"[bold red]Fout:[/bold red] {exc}")
            raise typer.Exit(1)

    # Deduplicate by file_name, keep first metadata seen
    seen: dict[str, dict] = {}
    for m in results.get("metadatas") or []:
        fname = m.get("file_name", "?")
        if fname not in seen:
            seen[fname] = m

    rows = list(seen.values())
    if group:
        rows = [r for r in rows if r.get("source_group", "") == group]

    rows.sort(key=lambda r: r.get("file_name", ""))
    rows = rows[:limit]

    if not rows:
        console.print("[yellow]Geen documenten gevonden.[/yellow]")
        raise typer.Exit(0)

    table = Table(box=box.ROUNDED, show_lines=False)
    table.add_column("Bestandsnaam", style="bold", min_width=30)
    table.add_column("Groep", min_width=12)
    table.add_column("Type", min_width=10)
    table.add_column("Autoriteit", min_width=12)
    table.add_column("Gearchiveerd", min_width=6)

    for m in rows:
        score = float(m.get("authority_score", 0))
        archived = "[orange3]Ja[/]" if m.get("is_archived") else "[dim]Nee[/]"
        table.add_row(
            m.get("file_name", "?"),
            _group_label(m.get("source_group", "?")),
            m.get("doc_type", "-"),
            f"{_authority_label(score)} ({score:.0%})",
            archived,
        )

    console.print(Panel(
        table,
        title=f"[cyan]Geïndexeerde documenten[/cyan] [dim]({len(rows)} van {len(seen)})[/dim]",
        border_style="cyan",
    ))


# ── history list ──────────────────────────────────────────────────────────

@history_app.command("list")
def history_list(
    search: Optional[str] = typer.Option(None, "--search", "-s", help="Filter op vraagtekst."),
    pinned: bool = typer.Option(False, "--pinned", "-p", help="Toon alleen vastgepinde vragen."),
    limit: int = typer.Option(20, "--limit", "-n", help="Maximaal aantal resultaten."),
):
    """[bold]Lijst van eerder gestelde vragen.[/bold]"""
    from app.history import HistoryStore

    store = HistoryStore()
    filter_type = "pinned" if pinned else "all"
    items, total = store.list(limit=limit, search=search or "", filter_type=filter_type)

    if not items:
        console.print("[yellow]Geen geschiedenis gevonden.[/yellow]")
        raise typer.Exit(0)

    table = Table(box=box.ROUNDED, show_lines=True)
    table.add_column("ID", style="dim", width=8)
    table.add_column("Vraag", min_width=40)
    table.add_column("Vertrouwen", min_width=16)
    table.add_column("Datum", min_width=20)
    table.add_column("Pin", width=4)

    for item in items:
        short_id = item["id"][:8]
        pin = "📌" if item.get("is_pinned") else ""
        date = item.get("created_at", "")[:19].replace("T", " ")
        confidence = item.get("confidence", "-")
        conf_color = (
            "green" if "Strong" in confidence
            else "yellow" if "Partial" in confidence
            else "red"
        )
        table.add_row(
            short_id,
            item.get("question", ""),
            f"[{conf_color}]{confidence}[/]",
            date,
            pin,
        )

    console.print(Panel(
        table,
        title=f"[cyan]Geschiedenis[/cyan] [dim]({len(items)} van {total})[/dim]",
        border_style="cyan",
    ))


# ── history show ──────────────────────────────────────────────────────────

@history_app.command("show")
def history_show(
    history_id: str = typer.Argument(..., help="Volledig of prefix van het history-ID."),
):
    """[bold]Toon details[/bold] van een specifieke vraag."""
    from app.history import HistoryStore

    store = HistoryStore()

    # Support short-id prefix lookup
    if len(history_id) < 36:
        items, _ = store.list(limit=200)
        matches = [i for i in items if i["id"].startswith(history_id)]
        if not matches:
            console.print(f"[red]Geen item gevonden met ID-prefix: {history_id}[/red]")
            raise typer.Exit(1)
        if len(matches) > 1:
            console.print(f"[yellow]Meerdere matches voor prefix '{history_id}'. Gebruik een langer deel van het ID.[/yellow]")
            raise typer.Exit(1)
        history_id = matches[0]["id"]

    item = store.get(history_id)
    if not item:
        console.print(f"[red]Geen item gevonden: {history_id}[/red]")
        raise typer.Exit(1)

    date = item.get("created_at", "")[:19].replace("T", " ")
    pin_str = "📌 Vastgepind" if item.get("is_pinned") else ""

    console.print(Panel(
        f"[bold]{item['question']}[/bold]\n[dim]{date}  {pin_str}[/dim]",
        title="[cyan]Vraag[/cyan]",
        border_style="cyan",
    ))
    console.print(Panel(
        item.get("answer", ""),
        title="[green]Antwoord[/green]",
        border_style="green",
    ))

    if item.get("sources"):
        console.print("\n[bold]Bronnen:[/bold]")
        for s in item["sources"]:
            console.print(f"  [dim]•[/dim] {s}")

    if item.get("notes"):
        console.print("\n[bold]Notities:[/bold]")
        for n in item["notes"]:
            console.print(f"  [dim]•[/dim] {n}")

    console.print(f"\n[dim]Vertrouwen: {item.get('confidence', '-')}[/dim]")
    console.print(f"[dim]ID: {history_id}[/dim]")


# ── history pin ───────────────────────────────────────────────────────────

@history_app.command("pin")
def history_pin(
    history_id: str = typer.Argument(..., help="ID (of prefix) van de vraag."),
    unpin: bool = typer.Option(False, "--unpin", help="Verwijder de pin."),
):
    """[bold]Zet een vraag vast[/bold] (of verwijder de pin)."""
    from app.history import HistoryStore

    store = HistoryStore()

    if len(history_id) < 36:
        items, _ = store.list(limit=200)
        matches = [i for i in items if i["id"].startswith(history_id)]
        if not matches:
            console.print(f"[red]Geen item gevonden: {history_id}[/red]")
            raise typer.Exit(1)
        history_id = matches[0]["id"]

    ok = store.toggle_pin(history_id, not unpin)
    if ok:
        action = "losgemaakt" if unpin else "vastgepind"
        icon = "" if unpin else "📌"
        console.print(f"[green]✓[/green] Vraag {action}. {icon}")
    else:
        console.print(f"[red]Kon item niet bijwerken: {history_id}[/red]")
        raise typer.Exit(1)


# ── history delete ────────────────────────────────────────────────────────

@history_app.command("delete")
def history_delete(
    history_id: str = typer.Argument(..., help="ID (of prefix) van de vraag."),
    yes: bool = typer.Option(False, "--yes", "-y", help="Sla bevestiging over."),
):
    """[bold]Verwijder een vraag[/bold] uit de geschiedenis."""
    from app.history import HistoryStore

    store = HistoryStore()

    if len(history_id) < 36:
        items, _ = store.list(limit=200)
        matches = [i for i in items if i["id"].startswith(history_id)]
        if not matches:
            console.print(f"[red]Geen item gevonden: {history_id}[/red]")
            raise typer.Exit(1)
        history_id = matches[0]["id"]

    if not yes:
        item = store.get(history_id)
        q = item["question"] if item else history_id
        typer.confirm(f"Verwijder vraag: \"{q[:80]}\"?", abort=True)

    ok = store.delete(history_id)
    if ok:
        console.print("[green]✓[/green] Vraag verwijderd.")
    else:
        console.print(f"[red]Kon item niet verwijderen: {history_id}[/red]")
        raise typer.Exit(1)


# ── evaluate ──────────────────────────────────────────────────────────────

@app.command()
def evaluate(
    eval_file: Path = typer.Option(
        Path("eval/evaluation_set.json"),
        "--eval-file", "-e",
        help="Pad naar de evaluatieset (JSON).",
    ),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Sla resultaten op als JSON."),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Toon details per vraag."),
):
    """[bold]Evalueer[/bold] de RAG assistent op de evaluatieset."""
    from app.retrieval.retrieval_pipeline import RetrievalPipeline
    from app.generation.answer_generator import AnswerGenerator

    eval_path = Path(eval_file)
    if not eval_path.is_absolute():
        eval_path = Path(__file__).resolve().parent.parent / eval_file

    if not eval_path.exists():
        console.print(f"[red]Evaluatiebestand niet gevonden: {eval_path}[/red]")
        raise typer.Exit(1)

    with open(eval_path, encoding="utf-8") as f:
        eval_set = json.load(f)

    pipeline = RetrievalPipeline()
    generator = AnswerGenerator()

    results = []
    passed = failed = 0
    no_answer = 0

    with console.status("[bold cyan]Evalueren…[/]", spinner="dots") as status:
        for i, item in enumerate(eval_set, 1):
            question = item.get("question", "")
            expected_sources = item.get("expected_sources", [])
            should_answer = item.get("should_answer", True)

            status.update(f"[bold cyan]Evalueren ({i}/{len(eval_set)})…[/]")

            chunks = pipeline.retrieve(question)
            result = generator.generate(question, chunks)

            answered = bool(result.answer and "geen" not in result.answer.lower()[:50])
            retrieved_sources = set(result.sources)
            source_hit = any(s in retrieved_sources for s in expected_sources) if expected_sources else True

            ok = (answered == should_answer) and (source_hit or not expected_sources)
            if ok:
                passed += 1
            else:
                failed += 1
            if not answered:
                no_answer += 1

            item_result = {
                "question": question,
                "passed": ok,
                "answered": answered,
                "should_answer": should_answer,
                "expected_sources": expected_sources,
                "retrieved_sources": list(retrieved_sources),
                "source_hit": source_hit,
                "answer_preview": result.answer[:120] if result.answer else "",
            }
            results.append(item_result)

            if verbose:
                icon = "[green]✓[/]" if ok else "[red]✗[/]"
                console.print(f"  {icon} {question[:70]}")

    total = len(eval_set)
    pct = passed / total * 100 if total else 0

    summary_table = Table(show_header=False, box=box.SIMPLE_HEAVY)
    summary_table.add_column("", style="dim", min_width=20)
    summary_table.add_column("", style="bold")
    summary_table.add_row("Totaal vragen", str(total))
    summary_table.add_row("Geslaagd", f"[green]{passed}[/green]")
    summary_table.add_row("Gefaald", f"[red]{failed}[/red]")
    summary_table.add_row("Geen antwoord", str(no_answer))
    summary_table.add_row("Score", f"[bold {'green' if pct >= 70 else 'yellow' if pct >= 50 else 'red'}]{pct:.1f}%[/]")

    console.print(Panel(
        summary_table,
        title="[cyan]Evaluatieresultaten[/cyan]",
        border_style="cyan",
    ))

    if output:
        output_path = Path(output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump({"summary": {"total": total, "passed": passed, "failed": failed, "score": pct}, "results": results}, f, indent=2, ensure_ascii=False)
        console.print(f"[dim]Resultaten opgeslagen: {output_path}[/dim]")


# ── entry point ────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app()
