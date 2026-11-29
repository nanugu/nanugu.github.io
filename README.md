# Narsireddy Anugu · Research website

Static GitHub Pages website for `nanugu.github.io`. No build step or third-party JavaScript dependencies.

## Structure

- `index.html`: image-led gallery of 12 first-author projects, strongest six first; each image opens its source paper.
- `research.html`: redirect for older links to the former research page.
- `operations.html`: CHARA instruments, delay lines, and daily observing software.
- `publications.html`: visual gallery of 83 refereed journal papers, each with one figure and a DOI link.
- `about.html`: biography, institutional profile, ORCID, LinkedIn, GitHub, old website, and contact.
- `script.js`: paper metadata, project cards, publication gallery, and mobile menu.

All links are relative so the site works at `https://nanugu.github.io/` and in a local static server. To preview locally, run `python3 -m http.server 8000` in this directory and visit `http://localhost:8000`.

The delay-line photograph and dual-field schematic are stored locally in `assets/` and shown in full on the operations page. The homepage uses paper figures for V509 Cas and GRAVITY, in addition to MIRC-X Figure 2, Silmaril Figure 3, RW Cephei, AC Her, limb darkening, and other selected work. The two-epoch RW Cephei image is from a saved Universe Today article about the results. The ρ Cassiopeiae image is served from the CHARA image gallery, with a labeled conceptual fallback if it cannot be loaded. The Proxima thumbnail remains a labeled concept illustration because the paper does not contain a direct stellar image.

The 12 featured projects comprise 11 journal papers and the first-author Silmaril SPIE proceedings. The peak-locking paper remains in the selected publication list. The journal entries were checked against the supplied Google Scholar export (November 28, 2026). Please review the short project descriptions and final figure choices before treating this as the definitive publication portfolio.

No `CNAME` is included. When ready to move `narsireddy-anugu.com`, configure the custom domain in GitHub Pages and DNS, and add the appropriate `CNAME` file then.
