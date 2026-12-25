# Knowledge Management Determinants of Breakthrough Research Productivity

Web edition of Asaf Rubin's PhD thesis (University of the Witwatersrand, 2018; supervised by Prof. Chris Callaghan).

The text is unchanged from the submitted thesis. This edition adds:

- an opening scene on the home page: the study's 1,082 participants (30 elite scientists, 457 academic researchers, 595 crowd workers) as a rotating 3D crowd (first visit, or `index.html#intro`)
- an interactive map of the thesis, with a five-step summary and the full hypothesis model
- redrawn, interactive figures and animated diagrams that draw themselves in as you scroll
- a full-screen figure explorer: zoom, pan and step through each chapter's figures (the Explore button, or `#explore-20` for Figure 20), with readouts on chart points and lines
- search, chapter navigation, light/dark mode and three reading widths
- PDF downloads of the full thesis and each chapter

## Layout

- `docs/` is the built site, served by GitHub Pages.
- `source/chapters/` holds the thesis text in Markdown, converted from the final Word document.
- `source/book/` is the Quarto project: pages, theme, scripts and figures.
- `source/figwork/` contains the code that redraws the figures as SVG.
- `source/scripts/` contains the build pipeline (`build_all.sh`).

Raw research data is not included.
