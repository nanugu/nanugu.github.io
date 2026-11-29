const projects = [
  {year:2026,category:"science",title:"Proxima Centauri’s Angular Diameter Revisited",journal:"The Astronomical Journal",summary:"A reanalysis of interferometric observations revises the measured angular diameter and radius of our nearest stellar neighbor.",url:"https://arxiv.org/abs/2610.33373",art:"disk"},
  {year:2026,category:"science",title:"The Hot, Continuum-compact State of V509 Cassiopeiae",journal:"The Astrophysical Journal",summary:"CHARA diameters, CO-band angular-extension constraints, and companion limits for a yellow hypergiant.",url:"https://arxiv.org/abs/2608.28829",art:"halo"},
  {year:2026,category:"science",title:"Empirical H- and K-band Limb Darkening for 31 CHARA Stars",journal:"The Astronomical Journal",summary:"An empirical near-infrared benchmark reveals a stronger change between H and K than several atmosphere models predict.",url:"https://arxiv.org/abs/2607.24956",image:"assets/limb-darkening-figure-5.png",alt:"Measured H- and K-band limb-darkening coefficients for the CHARA sample compared with atmosphere models",credit:"Anugu et al. 2026 · Figure 5"},
  {year:2026,category:"science",title:"The Ba–Bb Subsystem in α Piscium: First Dual-field Interferometry at CHARA",journal:"The Astronomical Journal",summary:"Dual-field tracking and observation reveal the inner binary in the α Piscium system.",url:"https://arxiv.org/abs/2603.09489",image:"assets/chara-dual-field.webp",alt:"Dual-field CHARA schematic showing STST acquisition, MIRC-X tracking of A, MYSTIC observations of B, and differential optical path delay",credit:"CHARA dual-field scheme · supplied by N. Anugu",tallImage:true},
  {year:2026,category:"instrumentation",title:"CHARA Array Delay Lines: Upgrades and Performance",journal:"Journal of Astronomical Telescopes, Instruments, and Systems",summary:"Modernized optical path control and performance characterization for CHARA's delay lines.",url:"https://arxiv.org/abs/2602.16009",image:"assets/chara-delay-lines.webp",alt:"Annotated photograph of the six CHARA delay-line carts: S1, S2, W1, W2, E2, and E1",credit:"CHARA Array · image supplied by N. Anugu",wideImage:true},
  {year:2024,category:"instrumentation",title:"Silmaril: Real-time Instrument Software and Data Reduction",journal:"SPIE Proceedings",summary:"Detector acquisition, automatic alignment, fringe tracking, and the data pipeline for CHARA's sensitive H/K-band combiner.",url:"https://arxiv.org/abs/2406.17886",image:"assets/silmaril-figure-3.webp",alt:"Figure 3 software architecture of Silmaril, connecting the camera, server, shared memory, alignment, delay lines, and telemetry",credit:"Anugu et al. 2024 · Figure 3",wideImage:true},
  {year:2024,category:"science",title:"Near-infrared Imaging of ρ Cassiopeiae",journal:"The Astrophysical Journal",summary:"Resolved H- and K-band stellar images show prominent surface structure and probe the circumstellar envelope.",url:"https://arxiv.org/abs/2408.02756",image:"https://chara.gsu.edu/files/images/anugu_2024_rho_cas_crop.jpg",alt:"CHARA H- and K-band reconstructed images of rho Cassiopeiae",credit:"CHARA Array · Anugu et al. 2024",art:"disk"},
  {year:2024,category:"science",title:"RW Cephei During Rebrightening",journal:"The Astrophysical Journal Letters",summary:"Time-evolution images follow the hypergiant as it recovers from its Great Dimming.",url:"https://arxiv.org/abs/2408.11906",image:"assets/rw-cep-rebrightening.png",alt:"RW Cephei CHARA reconstructions during December 2022 dimming and July 2023 rebrightening",credit:"CHARA Array · Anugu et al. 2024"},
  {year:2023,category:"science",title:"The Great Dimming of RW Cephei",journal:"The Astronomical Journal",summary:"The first close-up CHARA images and spectral analysis point to dust obscuration during a remarkable fading event.",url:"https://arxiv.org/abs/2307.04926",image:"assets/rw-cep-2023-figure-5.jpg",alt:"Figure 5 CHARA H- and K-band reconstructions of RW Cephei during its Great Dimming",credit:"Anugu et al. 2023 · Figure 5"},
  {year:2023,category:"science",title:"The Three-dimensional Orbit of AC Herculis",journal:"The Astrophysical Journal",summary:"A resolved binary orbit shows that binary-induced truncation alone cannot explain the large disk cavity.",url:"https://arxiv.org/abs/2305.02408",image:"assets/ac-her-orbit-figure-2.png",alt:"Figure 2 CHARA astrometric measurements and best-fit visual orbit of the AC Herculis binary",credit:"Anugu et al. 2023 · Figure 2"},
  {year:2020,category:"instrumentation",title:"MIRC-X: A Six-telescope Interferometric Imager",journal:"The Astronomical Journal",summary:"Design, commissioning, and performance of the sensitive near-infrared CHARA beam combiner.",url:"https://arxiv.org/abs/2007.12320",image:"assets/mirc-x-figure-2.jpeg",alt:"Figure 2 photograph of the MIRC-X bench with labeled injection module, fibers, beam combiner, spectrograph, and C-RED ONE camera",credit:"Anugu et al. 2020 · Figure 2",wideImage:true},
  {year:2018,category:"instrumentation",title:"Near-infrared Beam Imaging and Guiding for GRAVITY",journal:"Monthly Notices of the Royal Astronomical Society",summary:"Acquisition-camera methods for multiple-telescope beam imaging and guiding at the VLTI.",url:"https://arxiv.org/abs/1801.10596",art:"guiding"}
];

const additionalPublications = [
  {year:2018,title:"Peak-locking Bias in Shack–Hartmann Wavefront Sensing",journal:"Monthly Notices of the Royal Astronomical Society",url:"https://arxiv.org/abs/1801.06836"}
];

function illustration(kind, title) {
  const background = '<defs><radialGradient id="glow"><stop stop-color="#cfb19a"/><stop offset=".48" stop-color="#a27370"/><stop offset="1" stop-color="#223c4a"/></radialGradient><linearGradient id="line"><stop stop-color="#95d0c0"/><stop offset="1" stop-color="#769aaf"/></linearGradient></defs><rect width="540" height="300" fill="#102b39"/><path d="M0 48H540M0 105H540M0 162H540M0 219H540M0 276H540" stroke="#8eb3ae" opacity=".08"/>';
  const star = '<circle cx="275" cy="145" r="89" fill="url(#glow)"/><circle cx="275" cy="145" r="106" fill="none" stroke="#b7d5c8" opacity=".25"/><circle cx="275" cy="145" r="125" fill="none" stroke="#b7d5c8" opacity=".13"/>';
  const orbit = '<ellipse cx="274" cy="155" rx="159" ry="65" transform="rotate(-24 274 155)" fill="none" stroke="url(#line)" stroke-width="2"/><circle cx="274" cy="155" r="35" fill="url(#glow)"/><circle cx="405" cy="94" r="11" fill="#d4b59c"/><circle cx="108" cy="210" r="4" fill="#96c9bb"/>';
  const beams = '<g stroke="url(#line)" stroke-width="2" opacity=".85"><path d="M23 40L273 150M23 80L273 150M23 120L273 150M23 180L273 150M23 230L273 150M23 275L273 150"/><path d="M273 150L508 150"/></g><g fill="#d4b59c"><circle cx="23" cy="40" r="7"/><circle cx="23" cy="80" r="7"/><circle cx="23" cy="120" r="7"/><circle cx="23" cy="180" r="7"/><circle cx="23" cy="230" r="7"/><circle cx="23" cy="275" r="7"/></g><circle cx="273" cy="150" r="22" fill="none" stroke="#d4b59c" stroke-width="2"/><path d="M380 123l17 54m20-54 17 54m20-54 17 54" stroke="#d4b59c" opacity=".75"/>';
  const rails = '<g stroke="#85b6b6" stroke-width="2"><path d="M50 45L490 118M50 240L490 177M50 65L490 130M50 221L490 165"/><path d="M50 45v195M490 118v59" opacity=".5"/></g><path d="M174 92l43 6v95l-43 7zM323 117l34 5v48l-34 5z" fill="#a5c6bc" opacity=".7"/><circle cx="214" cy="148" r="19" fill="#d6ad90"/>';
  const sensor = '<g stroke="#87b8b9" opacity=".35"><path d="M110 35V265M170 35V265M230 35V265M290 35V265M350 35V265M410 35V265M80 65H440M80 125H440M80 185H440M80 245H440"/></g><g fill="#e5c29c"><circle cx="146" cy="91" r="13"/><circle cx="205" cy="145" r="14"/><circle cx="323" cy="207" r="12"/><circle cx="382" cy="89" r="13"/></g><g stroke="#b7ded1"><path d="M126 91h40M146 71v40M185 145h40M205 125v40M303 207h40M323 187v40"/></g>';
  const binary = '<circle cx="183" cy="154" r="56" fill="url(#glow)"/><circle cx="390" cy="154" r="33" fill="#c6a69b"/><circle cx="433" cy="194" r="14" fill="#d8c0a7"/><path d="M40 220C150 60 440 55 510 178" fill="none" stroke="#a6d2c5" stroke-width="2" opacity=".75"/><path d="M273 50V250" stroke="#b3d5c6" stroke-dasharray="4 8" opacity=".3"/>';
  const drawing = ({disk:star,halo:star,binary,orbit,rails,beams,guiding:beams,sensor})[kind] || star;
  return `<svg viewBox="0 0 540 300" role="img" aria-label="Concept illustration for ${title.replaceAll('"','&quot;')}"><title>Concept illustration; not observational data</title>${background}${drawing}<text x="22" y="279" font-size="12" letter-spacing="2" fill="#d0e4dc" font-family="sans-serif">CONCEPT ILLUSTRATION</text></svg>`;
}

const projectCopy = {
  "2610.33373": ["Proxima Centauri", "A revised interferometric radius for our nearest stellar neighbor."],
  "2608.28829": ["V509 Cassiopeiae", "A compact continuum photosphere in a hot yellow hypergiant."],
  "2607.24956": ["Limb darkening in 31 stars", "The observed H-to-K change is stronger than the tested models predict."],
  "2603.09489": ["Dual-field interferometry", "α Piscium demonstrates CHARA's dual-field astrometry."],
  "2602.16009": ["CHARA delay lines", "Modernized optical path control across the array."],
  "2406.17886": ["Silmaril", "Instrument control and reduction software for a sensitive beam combiner."],
  "2408.02756": ["ρ Cassiopeiae", "H- and K-band images resolve structure on a yellow hypergiant."],
  "2408.11906": ["RW Cephei: rebrightening", "A second epoch follows the star's recovery from its Great Dimming."],
  "2307.04926": ["RW Cephei: Great Dimming", "Resolved asymmetry links the fading event to dust obscuration."],
  "2305.02408": ["AC Herculis", "A 3D orbit constrains the origin of its large circumbinary cavity."],
  "2007.12320": ["MIRC-X", "A six-telescope near-infrared imager at CHARA."],
  "1801.10596": ["GRAVITY acquisition camera", "Beam imaging and guiding for the VLTI interferometer."]
};

function card(project) {
  const key = project.url.split('/').pop();
  const [heading, line] = projectCopy[key] || [project.title, project.summary];
  const visual = project.image ? `${project.art ? `<span class="image-fallback">${illustration(project.art, project.title)}</span>` : ''}<img src="${project.image}" alt="${project.alt}" loading="lazy" onerror="this.closest('.project-visual').classList.add('image-unavailable');this.remove()"><span class="image-credit">${project.credit}</span>` : illustration(project.art, project.title);
  const destination = `href="${project.url}" target="_blank" rel="noopener noreferrer"`;
  return `<article class="project-card" data-category="${project.category}"><a class="project-visual${project.wideImage ? ' project-visual--wide' : ''}${project.tallImage ? ' project-visual--tall' : ''}" ${destination} aria-label="Read paper: ${project.title}">${visual}</a><div class="project-info"><p class="card-kicker">${project.category === "science" ? "Science" : "Instrumentation"} · ${project.year}</p><h3><a ${destination}>${heading}</a></h3><p>${line}</p></div></article>`;
}

const featuredIds = ["2408.11906", "2607.24956", "2305.02408", "2603.09489", "2602.16009", "2007.12320"];
const featured = document.querySelector('#featured-grid');
if (featured) {
  featured.innerHTML = featuredIds.map(id => projects.find(project => project.url.endsWith(id))).filter(Boolean).map(card).join('');
}

const grid = document.querySelector('#project-grid');
if (grid) {
  const ordered = [...featuredIds.map(id => projects.find(project => project.url.endsWith(id))).filter(Boolean),
    ...projects.filter(project => !featuredIds.some(id => project.url.endsWith(id)))];
  grid.innerHTML = ordered.map(card).join('');
  document.querySelectorAll('[data-filter]').forEach(button => button.addEventListener('click', () => {
    const filter = button.dataset.filter;
    document.querySelectorAll('[data-filter]').forEach(item => item.setAttribute('aria-pressed', String(item === button)));
    grid.querySelectorAll('.project-card').forEach(item => { item.hidden = filter !== 'all' && item.dataset.category !== filter; });
  }));
}
const journalGallery = document.querySelector('#journal-gallery');
if (journalGallery) {
  fetch('data/publications.json')
    .then(response => {
      if (!response.ok) throw new Error('Publication data unavailable');
      return response.json();
    })
    .then(papers => {
      papers.sort((a, b) => (b.date || String(b.year)).localeCompare(a.date || String(a.year)));
      document.querySelector('#journal-count').textContent = papers.length;
      journalGallery.replaceChildren();
      papers.forEach((paper, index) => {
        const row = document.createElement('article');
        row.className = 'journal-gallery-row';
        const visual = document.createElement('a');
        visual.className = 'journal-figure';
        visual.href = paper.url;
        visual.target = '_blank';
        visual.rel = 'noopener noreferrer';
        visual.setAttribute('aria-label', `Open paper: ${paper.title}`);
        if (paper.image) {
          const img = document.createElement('img');
          img.src = paper.image;
          img.alt = `${paper.figure || 'Figure'} illustrating ${paper.title}`;
          img.loading = index < 2 ? 'eager' : 'lazy';
          img.decoding = 'async';
          visual.append(img);
        } else {
          const unavailable = document.createElement('span');
          unavailable.className = 'figure-unavailable';
          unavailable.textContent = 'Open article ↗';
          visual.append(unavailable);
        }
        const info = document.createElement('div');
        info.className = 'journal-details';
        const meta = document.createElement('p');
        meta.className = 'journal-meta';
        meta.textContent = `${paper.year} · ${paper.venue || 'Journal article'}`;
        const title = document.createElement('h2');
        const link = document.createElement('a');
        link.href = paper.url;
        link.target = '_blank';
        link.rel = 'noopener noreferrer';
        link.textContent = paper.title;
        title.append(link);
        const author = document.createElement('p');
        author.className = 'journal-author';
        author.textContent = paper.first_author ? `${paper.first_author} et al.` : 'Journal article';
        const credit = document.createElement('small');
        credit.className = 'journal-credit';
        credit.textContent = paper.figure || 'Article source';
        info.append(meta, title, author, credit);
        row.append(visual, info);
        journalGallery.append(row);
      });
    })
    .catch(() => {
      journalGallery.textContent = 'Publication list is temporarily unavailable. Browse the full record on SciXplorer or ORCID.';
    });
}
document.querySelectorAll('[data-year]').forEach(el => { el.textContent = new Date().getFullYear(); });
const menu = document.querySelector('.menu-button');
const nav = document.querySelector('#site-nav');
if (menu && nav) menu.addEventListener('click', () => { const expanded = menu.getAttribute('aria-expanded') === 'true'; menu.setAttribute('aria-expanded', String(!expanded)); nav.classList.toggle('open', !expanded); });
