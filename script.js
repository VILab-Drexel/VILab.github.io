// Load data from info.json
let siteData = {};
let isDataLoaded = false;
let isGoogleMapsLoaded = false;

// Fetch and load data with cache-busting parameter
fetch('info.json?v=' + new Date().getTime())
    .then(response => response.json())
    .then(data => {
        siteData = data;
        isDataLoaded = true;
        loadContent();
        // Try to initialize map if Google Maps is already loaded
        tryInitMap();
    })
    .catch(error => console.error('Error loading data:', error));

function loadContent() {
    // Load lab info
    loadLabInfo();

    // Load highlights
    loadHighlights();

    // Load news
    loadNews();

    // Load team
    loadTeam();

    // Load publications
    loadPublications();

    // Load research (directions, impact areas, projects)
    loadResearch();

    // Load FAQ
    loadFAQ();

    // Load photos
    loadPhotos();

    // Load contact
    loadContact();
}

function loadLabInfo() {
    if (siteData.lab) {
        const logoText = document.querySelector('.logo-text');
        if (logoText) logoText.textContent = siteData.lab.name;
        document.querySelector('title').textContent = siteData.lab.name;
        document.querySelector('.intro').textContent = siteData.lab.description;
    }
}

// ── Hero Image Carousel ───────────────────────────────────────────────────────
function initCarousel() {
    const slides = Array.from(document.querySelectorAll('.carousel-slide'));
    const dots   = Array.from(document.querySelectorAll('.carousel-dots .dot'));
    const prevBtn = document.querySelector('.prev-btn');
    const nextBtn = document.querySelector('.next-btn');

    if (!slides.length) return;

    let current = 0;
    let autoTimer = null;

    function showSlide(index) {
        slides[current].classList.remove('active');
        if (dots[current]) dots[current].classList.remove('active');

        current = (index + slides.length) % slides.length;

        slides[current].classList.add('active');
        if (dots[current]) dots[current].classList.add('active');
    }

    function startAuto() {
        autoTimer = setInterval(() => showSlide(current + 1), 4500);
    }

    function resetAuto() {
        clearInterval(autoTimer);
        startAuto();
    }

    if (prevBtn) {
        prevBtn.addEventListener('click', () => { showSlide(current - 1); resetAuto(); });
    }
    if (nextBtn) {
        nextBtn.addEventListener('click', () => { showSlide(current + 1); resetAuto(); });
    }
    dots.forEach((dot, i) => {
        dot.addEventListener('click', () => { showSlide(i); resetAuto(); });
    });

    startAuto();
}

function loadAboutHome() {
    if (siteData.about) {
        const aboutContentHome = document.querySelector('.about-content-home');
        aboutContentHome.innerHTML = '';

        // Mission statement
        if (siteData.about.mission) {
            const missionDiv = document.createElement('div');
            missionDiv.className = 'about-mission';
            missionDiv.textContent = siteData.about.mission;
            aboutContentHome.appendChild(missionDiv);
        }

        // Research areas
        if (siteData.about.research_areas && siteData.about.research_areas.length > 0) {
            const researchSection = document.createElement('div');
            researchSection.className = 'about-section';
            researchSection.innerHTML = '<h3>Research Areas</h3><div class="research-areas"></div>';

            const researchAreasContainer = researchSection.querySelector('.research-areas');
            siteData.about.research_areas.forEach(area => {
                const div = document.createElement('div');
                div.className = 'research-area';
                div.innerHTML = `
                    <h4>${area.title}</h4>
                    <p>${area.description}</p>
                `;
                researchAreasContainer.appendChild(div);
            });

            aboutContentHome.appendChild(researchSection);
        }
    }
}

function loadHighlights() {
    if (siteData.highlights) {
        const highlightsContainer = document.querySelector('.highlights');
        highlightsContainer.innerHTML = '';

        siteData.highlights.forEach(highlight => {
            const div = document.createElement('div');
            div.className = 'highlight-item';
            div.innerHTML = `
                <h3>${highlight.title}</h3>
                <p>${highlight.description}</p>
            `;
            highlightsContainer.appendChild(div);
        });
    }
}

function loadNews() {
    if (siteData.news) {
        const newsContainer = document.querySelector('.news-list');
        newsContainer.innerHTML = '';

        siteData.news.forEach(item => {
            const div = document.createElement('div');
            div.className = 'news-item';

            // Format date as "Oct 2025"
            const date = new Date(item.date);
            const formattedDate = date.toLocaleDateString('en-US', { month: 'short', year: 'numeric' });

            div.innerHTML = `
                <span class="news-date">${formattedDate}</span>
                <p class="news-title">${item.title}</p>
            `;
            newsContainer.appendChild(div);
        });
    }
}

function loadAbout() {
    if (siteData.about) {
        const aboutContent = document.querySelector('.about-content');
        aboutContent.innerHTML = '';

        // Mission statement
        if (siteData.about.mission) {
            const missionDiv = document.createElement('div');
            missionDiv.className = 'about-mission';
            missionDiv.textContent = siteData.about.mission;
            aboutContent.appendChild(missionDiv);
        }

        // Research areas
        if (siteData.about.research_areas && siteData.about.research_areas.length > 0) {
            const researchSection = document.createElement('div');
            researchSection.className = 'about-section';
            researchSection.innerHTML = '<h2>Research Areas</h2><div class="research-areas"></div>';

            const researchAreasContainer = researchSection.querySelector('.research-areas');
            siteData.about.research_areas.forEach(area => {
                const div = document.createElement('div');
                div.className = 'research-area';
                div.innerHTML = `
                    <h3>${area.title}</h3>
                    <p>${area.description}</p>
                `;
                researchAreasContainer.appendChild(div);
            });

            aboutContent.appendChild(researchSection);
        }

        // Values
        if (siteData.about.values && siteData.about.values.length > 0) {
            const valuesSection = document.createElement('div');
            valuesSection.className = 'about-section';
            valuesSection.innerHTML = '<h2>Our Values</h2><ul class="values-list"></ul>';

            const valuesList = valuesSection.querySelector('.values-list');
            siteData.about.values.forEach(value => {
                const li = document.createElement('li');
                li.textContent = value;
                valuesList.appendChild(li);
            });

            aboutContent.appendChild(valuesSection);
        }
    }
}

function loadTeam() {
    if (!siteData.team) return;

    const container = document.querySelector('#team .container');
    const title = container.querySelector('h1');
    container.innerHTML = '';
    container.appendChild(title);

    const sections = [
        { key: 'faculty', label: 'Faculty' },
        { key: 'phd_students', label: 'PhD Students' },
        { key: 'masters_students', label: 'Masters Students' },
        { key: 'undergraduate_students', label: 'Undergraduate Students' }
    ];

    sections.forEach(section => {
        const members = siteData.team[section.key];
        if (!members || members.length === 0) return;

        const heading = document.createElement('h2');
        heading.textContent = section.label;
        container.appendChild(heading);

        const table = document.createElement('table');
        table.className = 'people-table';
        table.innerHTML = '<colgroup><col width="30%"><col width="70%"></colgroup>';
        const tbody = document.createElement('tbody');

        members.forEach(member => {
            const tr = document.createElement('tr');
            const tdName = document.createElement('td');
            const tdDesc = document.createElement('td');

            const link = member.website || member.linkedin || member.google_scholar;
            if (link) {
                tdName.innerHTML = `<a href="${link}" target="_blank">${member.name}</a>`;
            } else {
                tdName.textContent = member.name;
            }

            // Faculty (and anyone with a role/affiliations) get a richer cell:
            // title, affiliations with links, then research interests.
            if (member.role || member.affiliations) {
                let html = '';
                if (member.role) html += `<div class="member-role">${member.role}</div>`;
                (member.affiliations || []).forEach(a => {
                    const txt = a.url
                        ? `<a href="${a.url}" target="_blank" rel="noopener">${a.text}</a>`
                        : a.text;
                    html += `<div class="member-affil">${txt}</div>`;
                });
                if (member.description) {
                    html += `<div class="member-interests"><span class="member-interests-label">Research interests:</span> ${member.description}</div>`;
                }
                tdDesc.innerHTML = html;
            } else {
                tdDesc.textContent = member.description || '';
            }

            tr.appendChild(tdName);
            tr.appendChild(tdDesc);
            tbody.appendChild(tr);
        });

        table.appendChild(tbody);
        container.appendChild(table);
    });

    // Alumni
    const allAlumni = [];
    if (siteData.team.former_members) allAlumni.push(...siteData.team.former_members);
    if (siteData.team.alumni) allAlumni.push(...siteData.team.alumni);

    if (allAlumni.length > 0) {
        const heading = document.createElement('h2');
        heading.textContent = 'Alumni';
        container.appendChild(heading);

        const table = document.createElement('table');
        table.className = 'people-table';
        table.innerHTML = '<colgroup><col width="30%"><col width="70%"></colgroup>';
        const tbody = document.createElement('tbody');

        allAlumni.forEach(person => {
            const tr = document.createElement('tr');
            const tdName = document.createElement('td');
            const tdDesc = document.createElement('td');

            const link = person.website || person.linkedin || person.google_scholar;
            if (link) {
                tdName.innerHTML = `<a href="${link}" target="_blank">${person.name}</a>`;
            } else {
                tdName.textContent = person.name;
            }

            let desc = '';
            if (person.degree) desc += person.degree + ' ';
            if (person.duration) desc += '(' + person.duration + ')';
            if (person.current_position) {
                desc += (desc ? ' ' : '') + 'Now: ' + person.current_position;
            }
            if (!desc && person.description) desc = person.description;
            tdDesc.textContent = desc.trim();

            tr.appendChild(tdName);
            tr.appendChild(tdDesc);
            tbody.appendChild(tr);
        });

        table.appendChild(tbody);
        container.appendChild(table);
    }
}

// ── Publication author helpers (internal author pages) ────────────────────────
// Slug drops middle initials so "Anil K. Jain" == "Anil Jain" == "anil-jain".
function slugifyAuthor(name) {
    return name.toLowerCase()
        .replace(/[´'’]/g, '')
        .split(/[^a-z0-9]+/)
        .filter(w => w.length > 1)
        .join('-');
}

// Split a plain author string into individual names (drops trailing * markers).
function authorNameList(authorsStr) {
    return authorsStr
        .split(/,\s*and\s+|,\s*|\s+and\s+|\s*&\s*/)
        .map(s => s.replace(/\*+$/, '').trim())
        .filter(Boolean);
}

function pubAuthorSlugs(pub) {
    return new Set(authorNameList(pub.authors).map(slugifyAuthor));
}

// Wrap every author name in an internal link to that author's in-lab page.
function linkifyAuthors(authorsStr) {
    const parts = authorsStr.split(/(,\s*and\s+|,\s*|\s+and\s+|\s*&\s*)/);
    return parts.map((p, i) => {
        if (i % 2 === 1) return p; // captured separator
        const m = p.match(/^(.*?)(\*+)?$/);
        const name = (m[1] || '').trim();
        const star = m[2] || '';
        const slug = name ? slugifyAuthor(name) : '';
        if (!slug) return p;
        return `<a href="#publication?author=${slug}" class="author-link">${name}</a>${star}`;
    }).join('');
}

function currentPubAuthorFilter() {
    const q = (window.location.hash.split('?')[1]) || '';
    return new URLSearchParams(q).get('author');
}

function slugifyKeyword(k) {
    return k.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
}

function currentPubKeywordFilter() {
    const q = (window.location.hash.split('?')[1]) || '';
    return new URLSearchParams(q).get('keyword');
}

function loadPublications() {
    if (siteData.publications && siteData.publications.length > 0) {
        const pubContainer = document.querySelector('#publication .container');

        const title = pubContainer.querySelector('h1');
        pubContainer.innerHTML = '';
        pubContainer.appendChild(title);

        // ── Internal author page: when #publication?author=<slug>, show only that
        //    author's publications within the lab (no external links). ───────────
        const authorFilter = currentPubAuthorFilter();
        if (authorFilter) {
            const matches = siteData.publications
                .filter(p => pubAuthorSlugs(p).has(authorFilter))
                .sort((a, b) => (b.year || 0) - (a.year || 0));

            let displayName = authorFilter;
            for (const p of matches) {
                const hit = authorNameList(p.authors).find(n => slugifyAuthor(n) === authorFilter);
                if (hit) { displayName = hit; break; }
            }

            const banner = document.createElement('div');
            banner.className = 'pub-filter-banner';
            banner.innerHTML =
                `<span>Publications by <strong>${displayName}</strong> in the Visual Intelligence Lab</span>` +
                `<a href="#publication" class="pub-filter-clear">&larr; All publications</a>`;
            pubContainer.appendChild(banner);

            if (matches.length === 0) {
                const none = document.createElement('p');
                none.textContent = 'No publications found for this author.';
                pubContainer.appendChild(none);
            } else {
                const ul = document.createElement('ul');
                ul.className = 'publication-list';
                matches.forEach(pub => ul.appendChild(buildPubItem(pub)));
                pubContainer.appendChild(ul);
            }
            return;
        }

        // ── Keyword page: #publication?keyword=<slug> shows only tagged papers ──
        const keywordFilter = currentPubKeywordFilter();
        if (keywordFilter) {
            const matches = siteData.publications
                .filter(p => (p.keywords || []).some(k => slugifyKeyword(k) === keywordFilter))
                .sort((a, b) => (b.year || 0) - (a.year || 0));

            let displayKw = keywordFilter;
            for (const p of siteData.publications) {
                const hit = (p.keywords || []).find(k => slugifyKeyword(k) === keywordFilter);
                if (hit) { displayKw = hit; break; }
            }

            const banner = document.createElement('div');
            banner.className = 'pub-filter-banner';
            banner.innerHTML =
                `<span>Publications tagged <strong>${displayKw}</strong></span>` +
                `<a href="#publication" class="pub-filter-clear">&larr; All publications</a>`;
            pubContainer.appendChild(banner);

            const ul = document.createElement('ul');
            ul.className = 'publication-list';
            matches.forEach(pub => ul.appendChild(buildPubItem(pub)));
            pubContainer.appendChild(ul);
            return;
        }

        // ── Keyword index bar at the top of the full publications list ──────────
        // Order follows siteData.keyword_order; any extras are appended alphabetically.
        const presentKw = new Set(siteData.publications.flatMap(p => p.keywords || []));
        const kwOrder = siteData.keyword_order || [];
        const allKeywords = [
            ...kwOrder.filter(k => presentKw.has(k)),
            ...[...presentKw].filter(k => !kwOrder.includes(k)).sort((a, b) => a.localeCompare(b))
        ];
        if (allKeywords.length > 0) {
            const bar = document.createElement('div');
            bar.className = 'pub-keyword-bar';
            bar.innerHTML = allKeywords
                .map(k => `<a href="#publication?keyword=${slugifyKeyword(k)}" class="pub-keyword">${k}</a>`)
                .join('<span class="pub-keyword-sep"> | </span>');
            pubContainer.appendChild(bar);
        }

        function buildPubItem(pub) {
            const li = document.createElement('li');
            li.className = 'publication';

            const linkOrder = [
                { key: 'project', label: 'Project' },
                { key: 'pdf', label: 'PDF' },
                { key: 'arxiv', label: 'arXiv' },
                { key: 'code', label: 'Code' }
            ];
            const linkParts = [];
            linkOrder.forEach(item => {
                const url = pub.links && pub.links[item.key];
                if (url) {
                    // PDF, arXiv and Code are external — open in a new tab.
                    const external = item.key === 'pdf' || item.key === 'arxiv' || item.key === 'code';
                    const target = external ? ' target="_blank"' : '';
                    linkParts.push(`<a href="${url}"${target}>${item.label}</a>`);
                } else {
                    linkParts.push(`<span class="link-placeholder">${item.label}</span>`);
                }
            });
            const linksHTML = `<span class="links">${linkParts.join(' | ')}</span>`;

            // Show the year on every item: inject it into the trailing "(ACRONYM)".
            // e.g. "(CVPR)" -> "(CVPR 2026)". A qualifier like Oral/Spotlight stays last:
            // "(NeurIPS Oral)" -> "(NeurIPS 2020 Oral)". No parens -> ", 2026" appended.
            let venueText = pub.venue;
            if (pub.year && !venueText.includes(String(pub.year))) {
                if (/\([^)]+\)\s*$/.test(venueText)) {
                    venueText = venueText.replace(/\(([^)]+)\)\s*$/, (m, inner) => {
                        const q = inner.match(/\s+(Oral|Spotlight|Highlight|Poster)$/i);
                        return q
                            ? `(${inner.slice(0, q.index)} ${pub.year}${q[0]})`
                            : `(${inner} ${pub.year})`;
                    });
                } else {
                    venueText = `${venueText}, ${pub.year}`;
                }
            }

            // Venue badge (acronym only, no year), e.g. CVPR, TPAMI, NeurIPS Oral.
            const badgeHTML = pub.badge
                ? `<span class="pub-badge">${pub.badge}</span>`
                : '';

            li.innerHTML = `
                <span class="pub-title">${badgeHTML}${pub.title}</span>
                <span class="authors">${linkifyAuthors(pub.authors)}</span>
                <span class="venue">${venueText}</span>
                ${linksHTML}
            `;
            return li;
        }

        // Preprints — a single section, no year split (newest first)
        const preprints = siteData.publications
            .filter(pub => pub.type === 'preprint')
            .sort((a, b) => (b.year || 0) - (a.year || 0));

        if (preprints.length > 0) {
            const section = document.createElement('div');
            section.className = 'pub-section';

            const heading = document.createElement('h2');
            heading.className = 'pub-section-title';
            heading.textContent = 'Preprints';
            section.appendChild(heading);

            const ul = document.createElement('ul');
            ul.className = 'publication-list';
            preprints.forEach(pub => ul.appendChild(buildPubItem(pub)));
            section.appendChild(ul);

            pubContainer.appendChild(section);
        }

        // Published — grouped by year (descending)
        const publishedYears = [...new Set(
            siteData.publications.filter(pub => pub.type === 'published').map(pub => pub.year)
        )].sort((a, b) => (b || 0) - (a || 0));

        if (publishedYears.length > 0) {
            const section = document.createElement('div');
            section.className = 'pub-section';

            const heading = document.createElement('h2');
            heading.className = 'pub-section-title';
            heading.textContent = 'Published';
            section.appendChild(heading);

            publishedYears.forEach(year => {
                const pubs = siteData.publications
                    .filter(pub => pub.type === 'published' && pub.year === year);
                if (pubs.length === 0) return;

                const yearHeading = document.createElement('h3');
                yearHeading.className = 'pub-year';
                yearHeading.textContent = year;
                section.appendChild(yearHeading);

                const ul = document.createElement('ul');
                ul.className = 'publication-list';
                pubs.forEach(pub => ul.appendChild(buildPubItem(pub)));
                section.appendChild(ul);
            });

            pubContainer.appendChild(section);
        }

    }
}

// Build a card for a research direction / impact area.
// Renders as a clickable <a> when a url is present, otherwise a plain <div>.
function buildResearchCard(item) {
    const card = document.createElement(item.url ? 'a' : 'div');
    card.className = 'research-card';
    if (item.url) {
        card.href = item.url;
        card.target = '_blank';
        card.rel = 'noopener noreferrer';
    }

    let tagsHTML = '';
    if (item.tags && item.tags.length > 0) {
        tagsHTML = '<div class="research-tags">' +
            item.tags.map(t => `<span class="research-tag">${t}</span>`).join('') +
            '</div>';
    }

    card.innerHTML = `
        <h3>${item.title}</h3>
        <p>${item.description}</p>
        ${tagsHTML}
    `;
    return card;
}

function loadResearch() {
    const projContainer = document.querySelector('#research .container');
    if (!projContainer) return;

    const title = projContainer.querySelector('h1');
    projContainer.innerHTML = '';
    projContainer.appendChild(title);

    // Research Directions
    if (siteData.research_directions && siteData.research_directions.length > 0) {
        const heading = document.createElement('h2');
        heading.textContent = 'Research Directions';
        projContainer.appendChild(heading);

        const grid = document.createElement('div');
        grid.className = 'research-grid';
        siteData.research_directions.forEach(item => grid.appendChild(buildResearchCard(item)));
        projContainer.appendChild(grid);
    }

    // Impact Areas
    if (siteData.impact_areas && siteData.impact_areas.length > 0) {
        const heading = document.createElement('h2');
        heading.textContent = 'Impact Areas';
        projContainer.appendChild(heading);

        const grid = document.createElement('div');
        grid.className = 'research-grid research-grid--impact';
        siteData.impact_areas.forEach(item => grid.appendChild(buildResearchCard(item)));
        projContainer.appendChild(grid);
    }

    // Selected Projects
    if (siteData.projects && siteData.projects.length > 0) {
        const heading = document.createElement('h2');
        heading.textContent = 'Selected Projects';
        projContainer.appendChild(heading);

        const grid = document.createElement('div');
        grid.className = 'project-grid';

        siteData.projects.forEach(project => {
            const card = document.createElement('a');
            card.className = 'project-card';
            card.href = project.url;

            let linksHTML = '';
            if (project.links) {
                linksHTML = '<div class="project-links">';
                if (project.links.paper) {
                    linksHTML += `<a href="${project.links.paper}" onclick="event.stopPropagation()">Paper</a>`;
                }
                if (project.links.arxiv) {
                    linksHTML += `<a href="${project.links.arxiv}" target="_blank" onclick="event.stopPropagation()">arXiv</a>`;
                }
                if (project.links.code) {
                    linksHTML += `<a href="${project.links.code}" target="_blank" onclick="event.stopPropagation()">Code</a>`;
                }
                if (project.links.data) {
                    linksHTML += `<a href="${project.links.data}" target="_blank" onclick="event.stopPropagation()">Data</a>`;
                }
                linksHTML += '</div>';
            }

            card.innerHTML = `
                <img src="${project.image}" alt="${project.title}">
                <div class="project-card-content">
                    <h3>${project.title}</h3>
                    <p>${project.description}</p>
                </div>
                ${linksHTML}
            `;

            grid.appendChild(card);
        });

        projContainer.appendChild(grid);
    }
}

function loadFAQ() {
    if (siteData.faq) {
        const faqContainer = document.querySelector('#faq .container');

        // Keep the title
        const title = faqContainer.querySelector('h1');
        faqContainer.innerHTML = '';
        faqContainer.appendChild(title);

        siteData.faq.forEach(item => {
            const div = document.createElement('div');
            div.className = 'faq-item';
            div.innerHTML = `
                <h3>${item.question}</h3>
                <p>${item.answer}</p>
            `;
            faqContainer.appendChild(div);
        });
    }
}

function loadPhotos() {
    if (siteData.photos && siteData.photos.length > 0) {
        const photoGallery = document.querySelector('.photo-gallery');
        if (!photoGallery) return;
        photoGallery.innerHTML = '';

        siteData.photos.forEach(photo => {
            const photoItem = document.createElement('div');
            photoItem.className = 'photo-item';

            photoItem.innerHTML = `
                <img src="${photo.url}" alt="${photo.caption}" loading="lazy">
                <div class="photo-caption">
                    ${photo.category ? `<span class="photo-category">${photo.category}</span>` : ''}
                    <div>${photo.caption}</div>
                </div>
            `;

            photoGallery.appendChild(photoItem);
        });
    }
}

function loadContact() {
    if (siteData.contact) {
        const contactInfo = document.querySelector('.contact-info');
        contactInfo.innerHTML = '';

        // Name
        if (siteData.contact.name) {
            const div = document.createElement('div');
            div.className = 'info-item';
            div.innerHTML = `
                <div class="info-icon"><i class="fas fa-user"></i></div>
                <div class="info-content">
                    <h3>Contact</h3>
                    <p>${siteData.contact.name}</p>
                </div>
            `;
            contactInfo.appendChild(div);
        }

        // Address
        if (siteData.contact.address) {
            const addr = siteData.contact.address;
            const div = document.createElement('div');
            div.className = 'info-item';
            div.innerHTML = `
                <div class="info-icon"><i class="fas fa-location-dot"></i></div>
                <div class="info-content">
                    <h3>Office Address</h3>
                    <p>${addr.building}, ${addr.department}<br>
                    ${addr.university}<br>
                    ${addr.street}<br>
                    ${addr.city}</p>
                </div>
            `;
            contactInfo.appendChild(div);
        }

        // Email
        if (siteData.contact.email) {
            const div = document.createElement('div');
            div.className = 'info-item';
            const email = siteData.contact.email.trim();
            div.innerHTML = `
                <div class="info-icon"><i class="fas fa-envelope"></i></div>
                <div class="info-content">
                    <h3>Email</h3>
                    <p><a href="mailto:${email}">${email}</a></p>
                </div>
            `;
            contactInfo.appendChild(div);
        }
    }
}

// Called by Google Maps API when it's ready
function initMap() {
    isGoogleMapsLoaded = true;
    tryInitMap();
}

// Try to initialize the map only when both data and Google Maps are loaded
function tryInitMap() {
    if (!isDataLoaded || !isGoogleMapsLoaded) {
        return; // Wait for both to be ready
    }

    if (!siteData.contact || !siteData.contact.map) {
        return;
    }

    const mapElement = document.getElementById('map');
    if (!mapElement) {
        return;
    }

    const mapData = siteData.contact.map;
    const location = {
        lat: mapData.latitude,
        lng: mapData.longitude
    };

    const map = new google.maps.Map(mapElement, {
        zoom: mapData.zoom || 16,
        center: location,
        styles: [
            {
                featureType: 'poi',
                elementType: 'labels',
                stylers: [{ visibility: 'on' }]
            }
        ]
    });

    // Add marker
    const marker = new google.maps.Marker({
        position: location,
        map: map,
        title: siteData.lab.name || 'Visual Intelligence Lab',
        animation: google.maps.Animation.DROP
    });

    // Add info window
    const infoWindow = new google.maps.InfoWindow({
        content: `
            <div style="padding: 10px;">
                <h3 style="margin: 0 0 10px 0; color: #07294d;">${siteData.lab.name || 'Visual Intelligence Lab'}</h3>
                <p style="margin: 0; color: #666;">
                    ${siteData.contact.address.building}<br>
                    ${siteData.contact.address.street}<br>
                    ${siteData.contact.address.city}
                </p>
            </div>
        `
    });

    marker.addListener('click', function() {
        infoWindow.open(map, marker);
    });
}

// Navigation functionality
document.addEventListener('DOMContentLoaded', function() {
    // Initialise hero image carousel
    initCarousel();
    const navLinks = document.querySelectorAll('.nav-link');
    const sections = document.querySelectorAll('.section');
    const hamburger = document.querySelector('.hamburger');
    const navMenu = document.querySelector('.nav-menu');

    // Hamburger menu toggle
    hamburger.addEventListener('click', function() {
        hamburger.classList.toggle('active');
        navMenu.classList.toggle('active');
    });

    // Navigation links
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            const href = this.getAttribute('href');

            // Only handle internal section links (those starting with #)
            if (!href.startsWith('#')) {
                return; // Let external links work normally
            }

            e.preventDefault();

            const targetId = href.substring(1);

            // Remove active class
            navLinks.forEach(l => l.classList.remove('active'));
            sections.forEach(s => s.classList.remove('active'));

            // Add active class
            this.classList.add('active');
            document.getElementById(targetId).classList.add('active');

            // Update URL hash
            window.location.hash = targetId;

            // Close mobile menu
            hamburger.classList.remove('active');
            navMenu.classList.remove('active');

            // Scroll to top
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    });

    // Close menu when clicking outside
    document.addEventListener('click', function(e) {
        if (!hamburger.contains(e.target) && !navMenu.contains(e.target)) {
            hamburger.classList.remove('active');
            navMenu.classList.remove('active');
        }
    });

    // Handle initial hash on page load
    function handleHashChange() {
        const raw = window.location.hash.substring(1);
        if (!raw) return;

        // Hash may carry a query, e.g. "publication?author=yuyang-ji"
        const sec = raw.split('?')[0];

        // Remove active class
        navLinks.forEach(l => l.classList.remove('active'));
        sections.forEach(s => s.classList.remove('active'));

        // Add active class to matching section and nav link
        const targetSection = document.getElementById(sec);
        const targetLink = document.querySelector(`a[href="#${sec}"]`);

        if (targetSection) {
            targetSection.classList.add('active');
        }
        if (targetLink) {
            targetLink.classList.add('active');
        }

        // Re-render publications so author filters apply/clear
        if (sec === 'publication') {
            loadPublications();
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }
    }

    // Handle hash changes (back/forward navigation)
    window.addEventListener('hashchange', handleHashChange);

    // Handle initial load
    handleHashChange();

    // Initialize carousel
    initCarousel();

    // Close lightbox on Escape key
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') closeLightbox();
    });
});

function openLightbox(src) {
    document.getElementById('lightbox-img').src = src;
    document.getElementById('lightbox').classList.add('active');
    document.body.style.overflow = 'hidden';
}

function closeLightbox() {
    document.getElementById('lightbox').classList.remove('active');
    document.body.style.overflow = '';
}
