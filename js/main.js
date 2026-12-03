const VERSION = "0.1.3";

const NAV = [
    { group: "Getting started", items: [
        { id: "index", title: "Introduction", sections: ["Installation", "Quick start", "How it works"] },
    ]},
    { group: "Core", items: [
        { id: "app", title: "The App class", sections: ["Configuration", "Building the UI", "Top bar buttons", "Multiple pages", "Storage", "Useful attributes"] },
        { id: "layout", title: "Alignment & sizing", sections: ["Alignment", "Sizing", "Sizing helpers"] },
        { id: "tools", title: "Tools (widgets)", sections: ["Text", "Buttons", "Inputs", "Progress", "Layout and dialogs", "Table"] },
    ]},
    { group: "Customization", items: [
        { id: "settings", title: "Settings", sections: ["Field types", "Behavior"] },
        { id: "themes", title: "Themes", sections: ["Built-in themes", "Theme attributes", "Adding a theme"] },
    ]},
    { group: "Utilities", items: [
        { id: "logger", title: "Logger", sections: ["Methods"] },
        { id: "audio", title: "Audio", sections: ["Methods"] },
    ]},
    { group: "More", items: [
        { id: "examples", title: "Examples", sections: ["basic.py", "full_element.py"] },
    ]},
];

const ICONS = {
    search: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>',
    sun: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
    moon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>',
    menu: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 6h16M4 12h16M4 18h16"/></svg>',
};



// ---------- Shared helpers ----------

function slugify(text) {
    return text.toLowerCase().replace(/[^\w\s-]/g, "").trim().replace(/[\s_]+/g, "-");
}


function escapeHtml(text) {
    return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}


function allPages() {
    return NAV.flatMap(g => g.items);
}


function currentPageId() {
    return document.body.dataset.page || "index";
}


function showToast(message) {
    let toast = document.querySelector(".toast");
    if (!toast) {
        toast = document.createElement("div");
        toast.className = "toast";
        document.body.appendChild(toast);
    }
    toast.textContent = message;
    toast.classList.add("show");
    clearTimeout(toast.timer);
    toast.timer = setTimeout(() => toast.classList.remove("show"), 1400);
}


function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
        return navigator.clipboard.writeText(text);
    }
    const area = document.createElement("textarea");
    area.value = text;
    area.style.position = "fixed";
    area.style.opacity = "0";
    document.body.appendChild(area);
    area.select();
    document.execCommand("copy");
    area.remove();
    return Promise.resolve();
}



// ---------- Shell builders ----------

function buildTopBar() {
    const bar = document.createElement("header");
    bar.className = "topbar";
    bar.innerHTML = `
        <button class="icon-btn menu-btn" aria-label="Menu">${ICONS.menu}</button>
        <a class="brand" href="index.html"><img class="logo" src="assets/icon.svg" alt="">UnifiedUI <span class="ver">v${VERSION}</span></a>
        <div class="search">
            ${ICONS.search}
            <input type="search" placeholder="Search docs..." aria-label="Search">
            <kbd>/</kbd>
            <div class="search-results"></div>
        </div>
        <button class="icon-btn mode-btn" aria-label="Toggle dark mode"></button>`;
    document.body.prepend(bar);

    bar.querySelector(".menu-btn").addEventListener("click", () => document.body.classList.toggle("nav-open"));
    const modeBtn = bar.querySelector(".mode-btn");
    const paintMode = () => {
        modeBtn.innerHTML = document.documentElement.dataset.mode === "dark" ? ICONS.sun : ICONS.moon;
    };
    modeBtn.addEventListener("click", () => {
        const next = document.documentElement.dataset.mode === "dark" ? "light" : "dark";
        document.documentElement.dataset.mode = next;
        localStorage.setItem("uui-docs-mode", next);
        paintMode();
    });
    paintMode();
}


function buildSidebar() {
    const nav = document.getElementById("sidebar");
    const page = currentPageId();
    nav.innerHTML = NAV.map(g => `
        <h4>${g.group}</h4>
        ${g.items.map(i => `<a href="${i.id}.html" class="${i.id === page ? "active" : ""}">${i.title}</a>`).join("")}
    `).join("");
}


function buildPager() {
    const pages = allPages();
    const index = pages.findIndex(p => p.id === currentPageId());
    const prev = pages[index - 1];
    const next = pages[index + 1];
    const pager = document.createElement("nav");
    pager.className = "pager";
    pager.innerHTML =
        (prev ? `<a class="prev" href="${prev.id}.html"><small>← Previous</small>${prev.title}</a>` : "") +
        (next ? `<a class="next" href="${next.id}.html"><small>Next →</small>${next.title}</a>` : "");
    document.querySelector(".content").appendChild(pager);
}


function buildHeadingAnchors() {
    document.querySelectorAll("article h2, article h3").forEach(h => {
        if (!h.id) h.id = slugify(h.textContent);
        const a = document.createElement("a");
        a.className = "anchor";
        a.href = "#" + h.id;
        a.textContent = "#";
        h.appendChild(a);
    });
}


function buildToc() {
    const toc = document.getElementById("toc");
    const headings = [...document.querySelectorAll("article h2, article h3")];
    if (!toc || headings.length === 0) return;

    toc.innerHTML = "<h5>On this page</h5>" + headings.map(h => {
        const label = h.firstChild.textContent.trim();
        return `<a href="#${h.id}" class="lvl${h.tagName[1]}">${label}</a>`;
    }).join("");

    const links = [...toc.querySelectorAll("a")];
    const observer = new IntersectionObserver(entries => {
        entries.forEach(entry => {
            if (!entry.isIntersecting) return;
            links.forEach(l => l.classList.toggle("active", l.getAttribute("href") === "#" + entry.target.id));
        });
    }, { rootMargin: "-70px 0px -70% 0px" });
    headings.forEach(h => observer.observe(h));
}



// ---------- Search ----------

function buildSearchIndex() {
    const index = [];
    allPages().forEach(p => {
        index.push({ title: p.title, page: p.title, href: `${p.id}.html` });
        p.sections.forEach(s => index.push({ title: s, page: p.title, href: `${p.id}.html#${slugify(s)}` }));
    });
    return index;
}


function setupSearch() {
    const input = document.querySelector(".search input");
    const box = document.querySelector(".search-results");
    const index = buildSearchIndex();
    let active = 0;

    const render = () => {
        const q = input.value.trim().toLowerCase();
        if (!q) { box.classList.remove("open"); return; }
        const hits = index.filter(i => i.title.toLowerCase().includes(q) || i.page.toLowerCase().includes(q)).slice(0, 12);
        active = 0;
        box.innerHTML = hits.length
            ? hits.map((h, n) => `<a href="${h.href}" class="${n === 0 ? "active" : ""}">${escapeHtml(h.title)}<small>${escapeHtml(h.page)}</small></a>`).join("")
            : `<div class="empty">No results for “${escapeHtml(q)}”</div>`;
        box.classList.add("open");
    };

    input.addEventListener("input", render);
    input.addEventListener("focus", render);
    input.addEventListener("keydown", e => {
        const links = [...box.querySelectorAll("a")];
        if (!links.length) return;
        if (e.key === "ArrowDown" || e.key === "ArrowUp") {
            e.preventDefault();
            active = (active + (e.key === "ArrowDown" ? 1 : -1) + links.length) % links.length;
            links.forEach((l, n) => l.classList.toggle("active", n === active));
        } else if (e.key === "Enter") {
            window.location.href = links[active].getAttribute("href");
        } else if (e.key === "Escape") {
            input.blur();
            box.classList.remove("open");
        }
    });
    document.addEventListener("click", e => {
        if (!e.target.closest(".search")) box.classList.remove("open");
    });
    document.addEventListener("keydown", e => {
        if (e.key === "/" && document.activeElement !== input && !e.target.closest("input, textarea")) {
            e.preventDefault();
            input.focus();
        }
    });
}



// ---------- Code blocks ----------

const HIGHLIGHT = {
    python: /(#.*$)|("""[\s\S]*?"""|[rf]?"(?:\\.|[^"\\\n])*"|[rf]?'(?:\\.|[^'\\\n])*')|\b(def|class|return|import|from|as|if|else|elif|for|in|while|await|async|lambda|with|try|except|None|True|False|and|or|not|pass|is)\b|\b(\d+(?:\.\d+)?)\b|\b([A-Za-z_]\w*)(?=\()/gm,
    json: /("(?:\\.|[^"\\])*")(\s*:)|("(?:\\.|[^"\\])*")|\b(true|false|null)\b|(-?\d+(?:\.\d+)?)/g,
    bash: /(#.*$)|("(?:\\.|[^"\\])*"|'[^']*')|^(\s*\w[\w-]*)/gm,
};


function highlight(code, lang) {
    const re = HIGHLIGHT[lang];
    if (!re) return escapeHtml(code);
    let out = "";
    let last = 0;
    re.lastIndex = 0;
    code.replace(re, (match, ...groups) => {
        const offset = groups[groups.length - 2];
        out += escapeHtml(code.slice(last, offset));
        last = offset + match.length;
        const [g1, g2, g3, g4, g5] = groups;
        const wrap = (cls, text) => `<span class="${cls}">${escapeHtml(text)}</span>`;
        if (lang === "python") {
            if (g1) out += wrap("tok-com", g1);
            else if (g2) out += wrap("tok-str", g2);
            else if (g3) out += wrap("tok-kw", g3);
            else if (g4) out += wrap("tok-num", g4);
            else if (g5) out += wrap("tok-fn", g5);
        } else if (lang === "json") {
            if (g1) out += wrap("tok-key", g1) + escapeHtml(g2);
            else if (g3) out += wrap("tok-str", g3);
            else if (g4) out += wrap("tok-kw", g4);
            else if (g5) out += wrap("tok-num", g5);
        } else if (lang === "bash") {
            if (g1) out += wrap("tok-com", g1);
            else if (g2) out += wrap("tok-str", g2);
            else if (g3) out += wrap("tok-fn", g3);
        }
        return match;
    });
    return out + escapeHtml(code.slice(last));
}


function enhanceCodeBlocks() {
    document.querySelectorAll("article pre > code").forEach(code => {
        const pre = code.parentElement;
        const lang = (code.className.match(/lang-(\w+)/) || [])[1] || "";
        const raw = code.textContent.replace(/^\n/, "").replace(/\s+$/, "");
        code.innerHTML = highlight(raw, lang);

        const wrap = document.createElement("div");
        wrap.className = "code-block";
        wrap.innerHTML = `<div class="code-head"><span>${pre.dataset.title || lang}</span><button class="copy-btn">Copy</button></div>`;
        pre.replaceWith(wrap);
        wrap.appendChild(pre);

        const btn = wrap.querySelector(".copy-btn");
        btn.addEventListener("click", () => copyText(raw).then(() => {
            btn.textContent = "Copied";
            btn.classList.add("done");
            setTimeout(() => { btn.textContent = "Copy"; btn.classList.remove("done"); }, 1200);
        }));
    });
}


function wrapTables() {
    document.querySelectorAll("article table").forEach(t => {
        const wrap = document.createElement("div");
        wrap.className = "table-wrap";
        t.replaceWith(wrap);
        wrap.appendChild(t);
    });
}



// ---------- Start ----------

buildTopBar();
buildSidebar();
wrapTables();
enhanceCodeBlocks();
buildHeadingAnchors();
buildToc();
buildPager();
setupSearch();

document.querySelectorAll(".sidebar a").forEach(a => a.addEventListener("click", () => document.body.classList.remove("nav-open")));
