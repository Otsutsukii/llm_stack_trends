import argparse
import html
import json
import os
import shutil
import subprocess
import zipfile
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROOT = Path(
    os.getenv(
        "REPORTS_ROOT",
        Path.home() / ".orbital" / "llm_stack" / "research_papers",
    )
).expanduser()
DEFAULT_OUTPUT = REPO_ROOT / "docs"
DAILY_PLOT_SUFFIXES = (
    "-similarity.png",
    "-technique-categories.png",
    "-improvement-vs-complexity.png",
)
DAILY_HTML_SUFFIXES = ("-brief.html", "-table.html")


def _copy_file(source, destination):
    if not source.is_file():
        return False
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    return True


def _cluster_rows(root):
    clusters_path = root / "trends" / "clusters.json"
    if not clusters_path.is_file():
        return []
    clusters = json.loads(clusters_path.read_text(encoding="utf-8"))
    rows = []
    for cluster in clusters:
        plot = cluster.get("plot")
        share_file = f"{Path(plot).parent.name}.html" if plot else ""
        rows.append(
            {
                "topic": str(cluster.get("topic") or f"Cluster {cluster.get('cluster')}"),
                "papers": int(cluster.get("paper_count") or 0),
                "interest_change": float(cluster.get("interest_change") or 0),
                "average_citations": float(cluster.get("average_citations") or 0),
                "share_file": share_file,
                "papers_file": share_file.replace(".html", "-papers.html")
                if share_file
                else "",
            }
        )
    rows.sort(key=lambda row: (-row["interest_change"], -row["papers"], row["topic"]))
    return rows


def _daily_dates(root):
    daily_dir = root / "daily_comparison"
    if not daily_dir.is_dir():
        return []
    return [
        path.stem
        for path in sorted(daily_dir.glob("????-??-??.html"), reverse=True)
        if path.is_file()
    ]


def render_index(root):
    escape = html.escape
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    clusters = _cluster_rows(root)
    daily_dates = _daily_dates(root)
    trend_links = []
    if (root / "trends" / "report.html").is_file():
        trend_links.append('<a class="button" href="trends/report.html">Full trends deep dive</a>')
    if (root / "trends" / "report_brief.html").is_file():
        trend_links.append(
            '<a class="button" href="trends/report_brief.html">Commute brief</a>'
        )
    daily_blocks = []
    for date in daily_dates:
        links = [f'<a href="daily/{escape(date)}.html">{escape(date)} deep dive</a>']
        if (root / "daily_comparison" / f"{date}-brief.html").is_file():
            links.append(f'<a href="daily/{escape(date)}-brief.html">brief</a>')
        if (root / "daily_comparison" / f"{date}-table.html").is_file():
            links.append(f'<a href="daily/{escape(date)}-table.html">full table</a>')
        for suffix, label in (
            ("-similarity.png", "similarity plot"),
            ("-technique-categories.png", "technique categories"),
            ("-improvement-vs-complexity.png", "improvement vs complexity"),
        ):
            if (root / "daily_comparison" / f"{date}{suffix}").is_file():
                links.append(f'<a href="daily/{escape(date)}{suffix}">{label}</a>')
        daily_blocks.append(f"<li>{' · '.join(links)}</li>")
    cluster_rows = "".join(
        "<tr>"
        f'<td><a href="trends/clusters/{escape(row["share_file"])}">'
        f'{escape(row["topic"])}</a></td>'
        f'<td>{row["papers"]}</td>'
        f'<td>{row["interest_change"]:+.1%}</td>'
        f'<td>{row["average_citations"]:.2f}</td>'
        f'<td><a href="trends/clusters/{escape(row["papers_file"])}">all papers</a></td>'
        "</tr>"
        for row in clusters
        if row["share_file"]
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Thomas Tao — AI Research Trends</title>
<style>
body {{ margin:0; font-family:system-ui,sans-serif; background:#f8fafc; color:#0f172a; line-height:1.45; }}
main {{ max-width:1100px; margin:auto; padding:2rem 1.4rem 4rem; }}
.hero {{ background:linear-gradient(135deg,#0f172a,#1d4ed8); color:white; border-radius:16px; padding:2rem; margin-bottom:1.2rem; }}
.hero .eyebrow {{ text-transform:uppercase; letter-spacing:.12em; font-size:.75rem; opacity:.8; margin:0 0 .4rem; }}
.hero h1 {{ margin:0 0 .6rem; font-size:2rem; }}
.hero p {{ margin:.5rem 0; max-width:720px; }}
.hero a {{ color:#bfdbfe; }}
.focus {{ display:flex; flex-wrap:wrap; gap:.45rem; margin-top:1rem; }}
.focus span {{ background:rgba(255,255,255,.14); border:1px solid rgba(255,255,255,.25); border-radius:999px; padding:.25rem .65rem; font-size:.8rem; }}
h1 {{ margin-bottom:.25rem; }}
.muted {{ color:#64748b; font-size:.9rem; }}
.buttons {{ display:flex; flex-wrap:wrap; gap:.6rem; margin:1rem 0 1.8rem; }}
.button {{ background:#2563eb; color:white; text-decoration:none; border-radius:8px; padding:.6rem .9rem; font-weight:600; }}
section {{ background:white; border:1px solid #e2e8f0; border-radius:12px; padding:1.2rem; margin:1.2rem 0; }}
table {{ width:100%; border-collapse:collapse; font-size:.88rem; }}
th,td {{ text-align:left; padding:.5rem; border-bottom:1px solid #e2e8f0; vertical-align:top; }}
th {{ color:#475569; }}
a {{ color:#2563eb; }}
li {{ margin:.4rem 0; }}
</style>
</head>
<body><main>
<section class="hero">
<p class="eyebrow">About</p>
<h1>Hi, I'm Thomas Tao.</h1>
<p>I am interested in AI — especially large language models, agents, evaluation, architectures, memory, and efficient inference. I build pipelines that track AI research papers and turn them into daily, readable trends and technical summaries.</p>
<p>This site is the public home for those research trend reports. Find me on <a href="https://github.com/Otsutsukii">GitHub @Otsutsukii</a>.</p>
<div class="focus">
<span>Large language models</span>
<span>Agents</span>
<span>Evaluation</span>
<span>Architectures</span>
<span>Memory &amp; retrieval</span>
<span>Inference efficiency</span>
</div>
</section>
<h1>AI Research Trends</h1>
<p class="muted">Static GitHub Pages export generated {escape(generated)} · {len(clusters)} trend clusters · {len(daily_dates)} daily report(s)</p>
<div class="buttons">{''.join(trend_links) or '<span class="muted">No trend report exported yet.</span>'}</div>
<section>
<h2>Daily comparisons</h2>
<ul>{''.join(daily_blocks) or '<li class="muted">No daily reports exported yet.</li>'}</ul>
</section>
<section>
<h2>Trend clusters</h2>
<p class="muted">Open any cluster directly; each page includes plots, technique categories, progression, and paper links.</p>
<table>
<thead><tr><th>Cluster</th><th>Papers</th><th>Interest change</th><th>Avg citations</th><th>Papers</th></tr></thead>
<tbody>{cluster_rows or '<tr><td colspan="5" class="muted">No clusters exported yet.</td></tr>'}</tbody>
</table>
</section>
</main></body></html>
"""


def build_site(root, output_dir):
    root = Path(root).expanduser()
    output_dir = Path(output_dir).expanduser()
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True)
    trends_root = root / "trends"
    for name in ("report.html", "report_brief.html"):
        _copy_file(trends_root / name, output_dir / "trends" / name)
    clusters_dir = trends_root / "clusters"
    if clusters_dir.is_dir():
        for path in sorted(clusters_dir.glob("cluster-*.html")):
            _copy_file(path, output_dir / "trends" / "clusters" / path.name)
    daily_root = root / "daily_comparison"
    for date in _daily_dates(root):
        _copy_file(daily_root / f"{date}.html", output_dir / "daily" / f"{date}.html")
        for suffix in ("", ".md", ".jsonl") + DAILY_HTML_SUFFIXES + DAILY_PLOT_SUFFIXES:
            _copy_file(
                daily_root / f"{date}{suffix}",
                output_dir / "daily" / f"{date}{suffix}",
            )
    (output_dir / ".nojekyll").write_text("", encoding="utf-8")
    (output_dir / "index.html").write_text(render_index(root), encoding="utf-8")
    return output_dir


def zip_site(site_dir, archive_path):
    site_dir = Path(site_dir)
    archive_path = Path(archive_path)
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(site_dir.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(site_dir))
    return archive_path


def _git(args, cwd, check=True):
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        text=True,
        capture_output=True,
        check=check,
    )


def publish_docs(repo_root, docs_dir, branch="main", remote="origin", message=None):
    repo_root = Path(repo_root).resolve()
    docs_dir = Path(docs_dir).resolve()
    relative_docs = docs_dir.relative_to(repo_root)
    _git(["add", str(relative_docs)], cwd=repo_root)
    status = _git(
        ["status", "--porcelain", "--", str(relative_docs)],
        cwd=repo_root,
    ).stdout.strip()
    if status:
        name = _git(["config", "user.name"], cwd=repo_root, check=False).stdout.strip()
        email = _git(["config", "user.email"], cwd=repo_root, check=False).stdout.strip()
        name = name or "llm_stack pages"
        email = email or "noreply@localhost"
        commit_message = message or (
            f"Publish research reports {datetime.now(timezone.utc).strftime('%Y-%m-%d')}"
        )
        _git(
            [
                "-c",
                f"user.name={name}",
                "-c",
                f"user.email={email}",
                "commit",
                "-m",
                commit_message,
                "--",
                str(relative_docs),
            ],
            cwd=repo_root,
        )
        _git(["push", remote, f"HEAD:{branch}"], cwd=repo_root)
    return _git(["rev-parse", "HEAD"], cwd=repo_root).stdout.strip()


def main():
    parser = argparse.ArgumentParser(description="Export research reports as a static GitHub Pages site")
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument(
        "--publish",
        action="store_true",
        help="commit docs/ and push it to the Pages branch",
    )
    parser.add_argument("--branch", default="main")
    parser.add_argument("--remote", default="origin")
    parser.add_argument("--message", default=None)
    parser.add_argument(
        "--zip",
        action="store_true",
        help="also create a zip archive next to the output directory",
    )
    parser.add_argument("--zip-path", type=Path, default=None)
    args = parser.parse_args()
    site_dir = build_site(args.root, args.output)
    files = [path for path in site_dir.rglob("*") if path.is_file()]
    total_bytes = sum(path.stat().st_size for path in files)
    print(f"Exported {len(files)} files ({total_bytes / 1024 / 1024:.1f} MiB) to {site_dir}")
    if args.zip or args.zip_path:
        archive_path = args.zip_path or args.output.parent / f"{args.output.name}.zip"
        archive = zip_site(site_dir, archive_path)
        print(f"Created archive {archive} ({archive.stat().st_size / 1024 / 1024:.1f} MiB)")
    if args.publish:
        commit = publish_docs(
            REPO_ROOT,
            site_dir,
            branch=args.branch,
            remote=args.remote,
            message=args.message,
        )
        print(f"Published docs at {commit}")


if __name__ == "__main__":
    main()
