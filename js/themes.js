const THEMES = {
    "Dark": {
        "background": "#121418",
        "background_2": "#1d222b",
        "additional_color": "#1b1f26",
        "button": "#2c323d",
        "button_additional": "#22272f",
        "entry": "#171a20",
        "ok_button": "#4ade80",
        "cancel_button": "#f87171",
        "primary": "#f3f4f6",
        "secondary": "#9aa3b2",
        "accent": "#60a5fa",
        "shadow": "#000000",
        "outline": "#2b313b",
        "error": "#ff6b6b",
        "warning": "#ffd166",
        "info": "#9aa3b2",
        "fail": "#ff4d4d",
        "success": "#6cf08a"
    },
    "Light": {
        "background": "#f5f6fa",
        "background_2": "#e6ebf5",
        "additional_color": "#ffffff",
        "button": "#dfe5f3",
        "button_additional": "#edf0f6",
        "entry": "#ffffff",
        "ok_button": "#1f9d55",
        "cancel_button": "#e5484d",
        "primary": "#111827",
        "secondary": "#6b7280",
        "accent": "#4f6bed",
        "shadow": "#000000",
        "outline": "#d9dee8",
        "error": "#ef4444",
        "warning": "#f59e0b",
        "info": "#6b7280",
        "fail": "#dc2626",
        "success": "#22c55e"
    },
    "Midnight": {
        "background": "#0b141e",
        "background_2": "#1a2a40",
        "additional_color": "#142030",
        "button": "#2a3b55",
        "button_additional": "#1b2838",
        "entry": "#111b27",
        "ok_button": "#4db5ea",
        "cancel_button": "#f0336e",
        "primary": "#eaf2fb",
        "secondary": "#8fa3ba",
        "accent": "#f0336e",
        "shadow": "#000000",
        "outline": "#263548",
        "error": "#ff6b6b",
        "warning": "#ffd166",
        "info": "#8fa3ba",
        "fail": "#ff4d4d",
        "success": "#6cf08a"
    },
    "Emerald": {
        "background": "#051209",
        "background_2": "#0f3a18",
        "additional_color": "#0e2214",
        "button": "#1f5a2c",
        "button_additional": "#12301b",
        "entry": "#0c1e12",
        "ok_button": "#8cf58a",
        "cancel_button": "#ff7a7a",
        "primary": "#f1ffef",
        "secondary": "#8db78f",
        "accent": "#a0ff9b",
        "shadow": "#000000",
        "outline": "#1e3d26",
        "error": "#ff6b6b",
        "warning": "#ffd166",
        "info": "#8db78f",
        "fail": "#ff4d4d",
        "success": "#6cf08a"
    },
    "Amethyst": {
        "background": "#170b22",
        "background_2": "#341a4b",
        "additional_color": "#24142f",
        "button": "#5b3a7e",
        "button_additional": "#2e1b3d",
        "entry": "#1e1029",
        "ok_button": "#c9a2f0",
        "cancel_button": "#ff6b7f",
        "primary": "#f6eeff",
        "secondary": "#ae97c6",
        "accent": "#b98be0",
        "shadow": "#000000",
        "outline": "#3a2550",
        "error": "#ff6b6b",
        "warning": "#ffd166",
        "info": "#ae97c6",
        "fail": "#ff4d4d",
        "success": "#6cf08a"
    },
    "Graphite": {
        "background": "#0e0f11",
        "background_2": "#2a2d33",
        "additional_color": "#1a1c20",
        "button": "#30343b",
        "button_additional": "#212429",
        "entry": "#16181b",
        "ok_button": "#7fe3ff",
        "cancel_button": "#ff6b6b",
        "primary": "#f4f6f8",
        "secondary": "#9298a2",
        "accent": "#7fe3ff",
        "shadow": "#000000",
        "outline": "#2c3036",
        "error": "#ff6b6b",
        "warning": "#ffd166",
        "info": "#9298a2",
        "fail": "#ff4d4d",
        "success": "#6cf08a"
    },
    "DeepOcean": {
        "background": "#071a30",
        "background_2": "#103057",
        "additional_color": "#0f2440",
        "button": "#2c4f95",
        "button_additional": "#15305a",
        "entry": "#0c1f38",
        "ok_button": "#4fd1c5",
        "cancel_button": "#c86bf0",
        "primary": "#dcebff",
        "secondary": "#7f95c2",
        "accent": "#4fd1c5",
        "shadow": "#000000",
        "outline": "#1d3a63",
        "error": "#ff6b6b",
        "warning": "#ffd166",
        "info": "#7f95c2",
        "fail": "#ff4d4d",
        "success": "#6cf08a"
    },
    "Desert": {
        "background": "#fbf6e4",
        "background_2": "#f1e3b8",
        "additional_color": "#fffbef",
        "button": "#f2d88a",
        "button_additional": "#f6ebc4",
        "entry": "#fffdf5",
        "ok_button": "#6a8f1e",
        "cancel_button": "#c4621b",
        "primary": "#5b4a12",
        "secondary": "#9c8641",
        "accent": "#d9a21b",
        "shadow": "#000000",
        "outline": "#e6d7a6",
        "error": "#ef4444",
        "warning": "#f59e0b",
        "info": "#9c8641",
        "fail": "#dc2626",
        "success": "#22c55e"
    },
    "Limy": {
        "background": "#ecfbea",
        "background_2": "#d0f3d3",
        "additional_color": "#ffffff",
        "button": "#bdf1b4",
        "button_additional": "#dcf6d9",
        "entry": "#f7fff6",
        "ok_button": "#2f9e44",
        "cancel_button": "#e5534b",
        "primary": "#1f4d25",
        "secondary": "#5e8b62",
        "accent": "#3fb950",
        "shadow": "#000000",
        "outline": "#c5e8c8",
        "error": "#ef4444",
        "warning": "#f59e0b",
        "info": "#5e8b62",
        "fail": "#dc2626",
        "success": "#22c55e"
    }
};

const THEME_FILES = {
    "Dark": "dark.json",
    "Light": "light.json",
    "Midnight": "midnight.json",
    "Emerald": "emerald.json",
    "Amethyst": "amethyst.json",
    "Graphite": "graphite.json",
    "DeepOcean": "deep_ocean.json",
    "Desert": "desert.json",
    "Limy": "limy.json"
};

const GEAR = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg>';
const LOGS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 6h16M4 12h16M4 18h10"/></svg>';



// ---------- Preview builders ----------

function renderPreview(name) {
    const c = THEMES[name];
    const radius = "12px";
    const accent = c.accent || c.ok_button;
    const soft = (hex, alpha) => hex + Math.round(alpha * 255).toString(16).padStart(2, "0");
    const btn = (bg, fg, text) => `<span class="pv-btn" style="background:${bg};color:${fg}">${text}</span>`;
    const pill = (color, text) => `<span class="pv-pill" style="background:${soft(color, 0.15)};color:${color}">${text}</span>`;

    return `
        <div class="pv-titlebar"><i style="background:#ff5f57"></i><i style="background:#febc2e"></i><i style="background:#28c840"></i></div>
        <div class="pv-window" style="background:linear-gradient(135deg, ${c.background_2 || c.background}, ${c.background} 60%);color:${c.primary}">
            <div class="pv-top" style="border-bottom:1px solid ${c.outline}">
                <span>My App</span>
                <span class="pv-icons">
                    <span class="pv-icon" style="color:${c.secondary};border-color:${c.outline}">${LOGS}</span>
                    <span class="pv-icon" style="color:${c.secondary};border-color:${c.outline}">${GEAR}</span>
                </span>
            </div>
            <div class="pv-body">
                <div class="pv-card" style="background:${c.additional_color};border-color:${c.outline};border-radius:${radius}">
                    <div class="pv-row">
                        <span style="font-size:20px;font-weight:800;color:${c.primary}">Primary text</span>
                        <span style="font-size:20px;color:${c.secondary}">Secondary text</span>
                        ${pill(c.success, "ready")}${pill(c.warning, "review")}
                    </div>
                    <div class="pv-row">
                        ${btn(c.button, c.primary, "Main button")}
                        ${btn(c.button_additional, c.secondary, "Additional")}
                        ${btn(c.ok_button, c.background, "Okay")}
                        ${btn(c.cancel_button, c.background, "Cancel")}
                    </div>
                    <div class="pv-row">
                        <span class="pv-entry" style="background:${c.entry};color:${c.secondary};border:1px solid ${c.outline};border-radius:${radius}">Entry...</span>
                        <span class="pv-switch" style="background:${accent}"></span>
                        <span class="pv-bar" style="background:${soft(c.primary, 0.1)}"><div style="background:${accent}"></div></span>
                    </div>
                </div>
                <div class="pv-logs" style="background:${c.additional_color};border:1px solid ${c.outline};border-radius:${radius}">
                    <div style="color:${c.info}">● Logger initialized.</div>
                    <div style="color:${c.warning}">▲ Testing the warn system.</div>
                    <div style="color:${c.error}">✕ Testing the error.</div>
                    <div style="color:${c.success}">✓ You did it!</div>
                    <div style="color:${c.fail}">⊘ Oh no, again fail...</div>
                </div>
            </div>
            <div class="pv-foot" style="color:${c.secondary}">v1.0.0</div>
        </div>`;
}


function renderSwatches(name) {
    return Object.entries(THEMES[name]).map(([key, hex]) => `
        <button class="swatch" data-hex="${hex}" title="Copy ${hex}">
            <span class="chip" style="background:${hex}"></span>
            <span><b>${key}</b><small>${hex}</small></span>
        </button>`).join("");
}


function selectTheme(name) {
    document.querySelectorAll(".theme-tab").forEach(t => t.classList.toggle("active", t.dataset.theme === name));
    document.getElementById("theme-preview").innerHTML = renderPreview(name);
    document.getElementById("theme-swatches").innerHTML = renderSwatches(name);
    document.getElementById("theme-file").textContent = "unified_ui/themes/" + THEME_FILES[name];
    document.querySelectorAll(".swatch").forEach(s => s.addEventListener("click", () =>
        copyText(s.dataset.hex).then(() => showToast("Copied " + s.dataset.hex))));
}



// ---------- Start ----------

(function initThemes() {
    const tabs = document.getElementById("theme-tabs");
    if (!tabs) return;
    tabs.innerHTML = Object.keys(THEMES).map(name => `
        <button class="theme-tab" data-theme="${name}">
            <span class="dot" style="background:linear-gradient(135deg, ${THEMES[name].background} 50%, ${THEMES[name].accent || THEMES[name].button} 50%)"></span>${name}
        </button>`).join("");
    tabs.querySelectorAll(".theme-tab").forEach(t => t.addEventListener("click", () => selectTheme(t.dataset.theme)));
    selectTheme("Dark");
})();
