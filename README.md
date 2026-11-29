# Narsireddy Anugu · Research website

Static GitHub Pages website for `nanugu.github.io`. No build step or third-party JavaScript dependencies.

## Structure

- `index.html`: main results, with links to the RW Cephei and 31-star limb-darkening press releases.
- `research.html`: 12 featured first-author paper projects, filtered by stellar science or instrumentation.
- `operations.html`: CHARA instruments, delay lines, and daily observing software.
- `publications.html`: paper list, SciXplorer bibliography and co-author network, and selected media coverage.
- `about.html`: biography, institutional profile, ORCID, LinkedIn, GitHub, old website, and contact.
- `script.js`: paper metadata, project cards, filters, and mobile menu.

All links are relative so the site works at `https://nanugu.github.io/` and in a local static server. To preview locally, run `python3 -m http.server 8000` in this directory and visit `http://localhost:8000`.

The delay-line photograph and dual-field schematic are stored locally in `assets/` and shown in full on the operations page; each is preserved in the project thumbnail. The MIRC-X Figure 2 photograph and Silmaril Figure 3 architecture diagram are extracted from the papers, stored in `assets/`, and credited at display. The RW Cephei and ρ Cassiopeiae thumbnails are served from the CHARA image gallery. The Procyon image is served from Georgia State's limb-darkening press release. Their credits appear on the images. Other project thumbnails are clearly marked conceptual illustrations, not scientific data. Replace them with a selected, properly credited figure from each paper when available; update the corresponding entry in `script.js` with `image`, `alt`, and `credit`.

The 12 featured projects comprise 11 journal papers and the first-author Silmaril SPIE proceedings. The peak-locking paper remains in the selected publication list. The journal entries were checked against the supplied Google Scholar export (November 28, 2026). Please review the short project descriptions and final figure choices before treating this as the definitive publication portfolio.

No `CNAME` is included. When ready to move `narsireddy-anugu.com`, configure the custom domain in GitHub Pages and DNS, and add the appropriate `CNAME` file then.
