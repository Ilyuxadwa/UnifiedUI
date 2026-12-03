const THEMES = {
    "Light": {
        background: "#ffffff", additional_color: "#dbdbdb", button: "#bdbdbd", button_additional: "#e8e8e8",
        entry: "#f7f7f7", ok_button: "#3fff4f", cancel_button: "#ff5757", primary: "#000000", secondary: "#808080",
        shadow: "#ffffff", outline: "#1f1f1f", error: "#ed4242", warning: "#b7a200", info: "#494949",
        fail: "#dd0505", success: "#45e345",
    },
    "Dark": {
        background: "#2e2e2e", additional_color: "#404040", button: "#525252", button_additional: "#a8a8a8",
        entry: "#4a4a4a", ok_button: "#1ebd2b", cancel_button: "#d42a2a", primary: "#ffffff", secondary: "#808080",
        shadow: "#ffffff", outline: "#404040", error: "#be2020", warning: "#c6a41e", info: "#b2b2b2",
        fail: "#b50000", success: "#009500",
    },
    "Deep Ocean": {
        background: "#0b203c", additional_color: "#143055", button: "#3756a6", button_additional: "#2a3960",
        entry: "#273370", ok_button: "#3999af", cancel_button: "#7c2ca3", primary: "#c9e0ff", secondary: "#6777ae",
        shadow: "#0b2408", outline: "#aab8c8", error: "#c64474", warning: "#b1ce2f", info: "#9bc7d2",
        fail: "#a62449", success: "#37cb81",
    },
    "Desert": {
        background: "#f8fed0", additional_color: "#dfe17e", button: "#f6d771", button_additional: "#f5e78f",
        entry: "#fffdb8", ok_button: "#fef65b", cancel_button: "#f8a130", primary: "#948b28", secondary: "#c2ba43",
        shadow: "#656b26", outline: "#c8b316", error: "#be6d21", warning: "#9e7f00", info: "#4b432b",
        fail: "#a34100", success: "#5dc100",
    },
    "Limy": {
        background: "#c1ffcb", additional_color: "#7fda8e", button: "#75fa64", button_additional: "#90fb7d",
        entry: "#b0ffba", ok_button: "#7dc0ff", cancel_button: "#ff685d", primary: "#64af5d", secondary: "#4bb94c",
        shadow: "#3c6c37", outline: "#f2fff1", error: "#d44d4d", warning: "#b09a1f", info: "#415f46",
        fail: "#9d1a00", success: "#006500",
    },
};

const THEME_FILES = {
    "Light": "light.json",
    "Dark": "dark.json",
    "Deep Ocean": "deep_ocean.json",
    "Desert": "desert.json",
    "Limy": "limy.json",
};

const GEAR = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg>';
const LOGS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 6h16M4 12h16M4 18h10"/></svg>';



// ---------- Preview builders ----------

function renderPreview(name) {
    const c = THEMES[name];
    const radius = "10px";
    const btn = (bg, fg, text) => `<span class="pv-btn" style="background:${bg};color:${fg};border-radius:${radius}">${text}</span>`;

    return `
        <div class="pv-titlebar"><i style="background:#ff5f57"></i><i style="background:#febc2e"></i><i style="background:#28c840"></i></div>
        <div class="pv-top" style="background:${c.background};color:${c.primary}">
            <span>My App</span>
            <span class="pv-icons" style="color:${c.primary}">${LOGS}${GEAR}</span>
        </div>
        <div style="background:${c.background};padding:0 12px"><div style="height:4px;border-radius:99px;background:${c.additional_color}"></div></div>
        <div class="pv-body" style="background:${c.background};color:${c.primary}">
            <div class="pv-row">
                <span style="font-size:22px;font-weight:700;color:${c.primary}">Primary text</span>
                <span style="font-size:22px;color:${c.secondary}">Secondary text</span>
            </div>
            <div class="pv-row">
                ${btn(c.button, c.primary, "Main button")}
                ${btn(c.button_additional, c.secondary, "Additional")}
                ${btn(c.ok_button, c.background, "Okay")}
                ${btn(c.cancel_button, c.background, "Cancel")}
            </div>
            <div class="pv-row">
                <span class="pv-entry" style="background:${c.entry};color:${c.secondary};border-radius:${radius}">Entry...</span>
                <span class="pv-switch" style="background:${c.button}"></span>
                <span class="pv-bar" style="background:${c.additional_color}"><div style="background:${c.button}"></div></span>
            </div>
            <div class="pv-logs" style="background:${c.additional_color};border-radius:${radius}">
                <div style="color:${c.info}">[INFO] This is test log.</div>
                <div style="color:${c.warning}">[WARN] Testing the warn system.</div>
                <div style="color:${c.error}">[ERROR] Testing the error.</div>
                <div style="color:${c.success}">[SUCCESS] You did it!</div>
                <div style="color:${c.fail}">[FAIL] Oh no, again fail...</div>
            </div>
        </div>
        <div class="pv-foot" style="background:${c.background};color:${c.additional_color};font-size:16px">v1.0.0</div>`;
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
            <span class="dot" style="background:linear-gradient(135deg, ${THEMES[name].background} 50%, ${THEMES[name].button} 50%)"></span>${name}
        </button>`).join("");
    tabs.querySelectorAll(".theme-tab").forEach(t => t.addEventListener("click", () => selectTheme(t.dataset.theme)));
    selectTheme("Dark");
})();
