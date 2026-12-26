// The page content is written into the HTML by tools/build.py. This script adds
// tabs, the carousel, the lightbox, and the publication filters.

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

// ── Publication filters ───────────────────────────────────────────────────────
// #publication?author=<slug> and #publication?keyword=<slug> show matching papers,
// newest first, in place of the full list. The slugs are in the data attributes.
function filterPublications() {
    const container = document.querySelector('#publication .container');
    const all = document.getElementById('pub-all');
    const query = new URLSearchParams(window.location.hash.split('?')[1] || '');
    const kind = query.get('author') ? 'author' : query.get('keyword') ? 'keyword' : null;

    container.querySelectorAll('.pub-filter-result').forEach(el => el.remove());
    all.hidden = Boolean(kind);
    if (!kind) return;

    const slug = query.get(kind);
    const matches = [...all.querySelectorAll('.publication')]
        .filter(li => li.dataset[kind + 's'].split(' ').includes(slug))
        .sort((a, b) => b.dataset.year - a.dataset.year);

    // The visible name comes from the link that carries this filter.
    const source = [...all.querySelectorAll('a')]
        .find(a => a.getAttribute('href') === `#publication?${kind}=${slug}`);

    const result = document.createElement('div');
    result.className = 'pub-filter-result';
    result.innerHTML = `
        <div class="pub-filter-banner">
            <span>${kind === 'author' ? 'Publications by <strong></strong> in the Visual Intelligence Lab' : 'Publications tagged <strong></strong>'}</span>
            <a href="#publication" class="pub-filter-clear">&larr; All publications</a>
        </div>`;
    result.querySelector('strong').textContent = source ? source.textContent : slug;

    if (matches.length) {
        const ul = document.createElement('ul');
        ul.className = 'publication-list';
        matches.forEach(li => ul.appendChild(li.cloneNode(true)));
        result.appendChild(ul);
    } else {
        const none = document.createElement('p');
        none.textContent = 'No publications found.';
        result.appendChild(none);
    }
    container.appendChild(result);
}

// ── Research videos ───────────────────────────────────────────────────────────
// A clip loads and plays only while it is on screen. With reduced motion it
// waits for the button.
function initResearchVideos() {
    const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    document.querySelectorAll('.research-card video').forEach(video => {
        const button = video.parentElement.querySelector('.research-pause');
        let wanted = !still;

        function play() {
            if (!video.src) video.src = video.dataset.src;
            video.play().catch(() => { button.textContent = 'Play'; });
        }

        button.hidden = false;
        button.textContent = 'Play';
        video.addEventListener('play', () => { button.textContent = 'Pause'; });
        button.addEventListener('click', () => {
            wanted = video.paused;
            if (wanted) {
                play();
            } else {
                video.pause();
                button.textContent = 'Play';
            }
        });

        new IntersectionObserver(([entry]) => {
            if (!entry.isIntersecting) video.pause();
            else if (wanted) play();
        }, { threshold: 0.25 }).observe(video);
    });
}

// Navigation functionality
document.addEventListener('DOMContentLoaded', function() {
    // Initialise hero image carousel
    initCarousel();
    initResearchVideos();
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
        // No hash means Home (e.g. going back to the bare URL)
        const raw = window.location.hash.substring(1) || 'home';

        // Hash may carry a query, e.g. "publication?author=yuyang-ji"
        const name = raw.split('?')[0];
        const sec = document.getElementById(name)?.classList.contains('section') ? name : 'home';

        // Remove active class
        navLinks.forEach(l => l.classList.remove('active'));
        sections.forEach(s => s.classList.remove('active'));

        // Add active class to matching section and nav link
        const targetSection = document.getElementById(sec);
        const targetLink = document.querySelector(`.nav-link[href="#${sec}"]`);

        if (targetSection) {
            targetSection.classList.add('active');
        }
        if (targetLink) {
            targetLink.classList.add('active');
        }

        // Re-render publications so author filters apply/clear
        if (sec === 'publication') {
            filterPublications();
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
