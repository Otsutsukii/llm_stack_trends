# llm_stack_trends

Static GitHub Pages export of the research paper trend reports and daily comparisons produced by [`Otsutsukii/llm_stack`](https://github.com/Otsutsukii/llm_stack).

The published site lives in `docs/` and is served by GitHub Pages:

https://otsutsukii.github.io/llm_stack_trends/

## Contents

- `docs/index.html` — landing page with links to trends, daily reports, and all clusters.
- `docs/trends/report.html` — full trends deep dive.
- `docs/trends/report_brief.html` — commute brief.
- `docs/trends/clusters/` — standalone cluster pages and all-paper lists.
- `docs/daily/` — daily reports, plots, tables, JSONL, and markdown.
- `tools/export_pages.py` — local exporter that rebuilds `docs/` from the report files under `~/.orbital/llm_stack/research_papers/`.

## Update the Pages site

After regenerating trends or daily reports in the `llm_stack` project:

```bash
cd ~/projects/llm_stack_trends
~/miniconda3/envs/orbital-airflow/bin/python tools/export_pages.py --publish
```

The exporter copies only public report HTML, plots, and daily comparison files into `docs/`, regenerates the landing index, commits `docs/`, and pushes to `main`. GitHub Pages is configured to deploy from `main` / `docs`.

Preview locally without publishing:

```bash
~/miniconda3/envs/orbital-airflow/bin/python tools/export_pages.py
python -m http.server -d docs 5880
```

Create a zip archive of the site instead:

```bash
~/miniconda3/envs/orbital-airflow/bin/python tools/export_pages.py --zip
```
