UI_CSS = r"""
:root {
  --bg: #070910;
  --card: rgba(15, 20, 34, 0.9);
  --card-hover: rgba(21, 28, 47, 0.96);
  --border: rgba(255, 255, 255, 0.085);
  --accent: #ff3355;
  --accent-soft: rgba(255, 51, 85, 0.22);
  --cyan: #06d6f0;
  --green: #22c55e;
  --text: #f3f6fb;
  --muted: #8d9bb5;
  --ease: cubic-bezier(0.16, 1, 0.3, 1);
}
* { box-sizing: border-box; margin: 0; padding: 0; user-select: none; }
body {
  font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
  background: var(--bg); color: var(--text);
  height: 100vh; overflow: hidden; display: flex; flex-direction: column;
}

.bg-layer {
  position: fixed; inset: 0; z-index: 0; pointer-events: none; background-size: cover; background-position: center;
  background-image:
    radial-gradient(620px circle at 16% 18%, var(--accent-soft), transparent 65%),
    radial-gradient(640px circle at 84% 80%, rgba(6, 214, 240, 0.13), transparent 65%),
    linear-gradient(155deg, #070910 0%, #0b101d 55%, #070a12 100%);
}
.bg-glow {
  position: fixed; width: 420px; height: 420px; border-radius: 50%; filter: blur(120px);
  background: var(--accent); opacity: 0.16; top: -140px; left: 22%; pointer-events: none; z-index: 0;
  will-change: transform; animation: floatGlow 18s ease-in-out infinite alternate;
}
@keyframes floatGlow {
  0% { transform: translate3d(0, 0, 0) scale(1); }
  100% { transform: translate3d(52px, 30px, 0) scale(1.1); }
}

#splash {
  position: fixed; inset: 0; z-index: 300; background: #070910;
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 14px;
  transition: opacity 0.45s var(--ease), transform 0.45s var(--ease), visibility 0.45s;
}
#splash.hide { opacity: 0; transform: scale(1.03); visibility: hidden; pointer-events: none; }
.splash-badge {
  width: 68px; height: 68px; border-radius: 22px; background: linear-gradient(135deg, var(--accent), var(--cyan));
  display: flex; align-items: center; justify-content: center; font-size: 28px; font-weight: 900;
  animation: popIn 0.5s var(--ease);
}
@keyframes popIn { from { opacity: 0; transform: scale(0.9) translateY(10px); } to { opacity: 1; transform: scale(1) translateY(0); } }

.topbar {
  position: relative; z-index: 30; height: 52px; padding: 0 14px 0 18px;
  background: rgba(9, 12, 21, 0.88); backdrop-filter: blur(20px);
  border-bottom: 1px solid var(--border);
  display: flex; align-items: center; justify-content: space-between; gap: 12px;
}
.brand-left { display: flex; align-items: center; gap: 10px; cursor: pointer; font-weight: 900; font-size: 13px; letter-spacing: 1.3px; }
.brand-icon {
  width: 26px; height: 26px; border-radius: 9px; background: linear-gradient(135deg, var(--accent), var(--cyan));
  display: flex; align-items: center; justify-content: center; font-size: 12px; font-weight: 900;
}
.top-right-hud { display: flex; align-items: center; gap: 8px; }
.hud-icon-btn {
  position: relative; height: 34px; min-width: 34px; padding: 0 10px; border-radius: 12px;
  background: rgba(255,255,255,0.05); border: 1px solid var(--border); color: #e2e8f0;
  display: inline-flex; align-items: center; justify-content: center; gap: 7px;
  font-size: 12px; font-weight: 800; cursor: pointer;
  transition: transform 0.22s var(--ease), background 0.2s ease-out, border-color 0.2s ease-out;
}
.hud-icon-btn:hover { transform: scale(1.04); background: rgba(255,255,255,0.1); border-color: var(--accent); }
.notif-badge {
  position: absolute; top: -5px; right: -5px; min-width: 17px; height: 17px; padding: 0 4px;
  border-radius: 99px; background: var(--accent); color: #fff; font-size: 10px; font-weight: 900;
  display: flex; align-items: center; justify-content: center;
}
.session-chip {
  height: 34px; padding: 0 13px; border-radius: 12px;
  background: rgba(255,255,255,0.045); border: 1px solid var(--border);
  display: inline-flex; align-items: center; gap: 8px; font-size: 11.5px; font-weight: 800; color: #cbd5e1;
}
.session-chip.live { border-color: rgba(34, 197, 94, 0.5); background: rgba(34, 197, 94, 0.12); color: #86efac; }
.hud-avatar { width: 20px; height: 20px; border-radius: 6px; object-fit: cover; }

.win-controls { display: flex; gap: 5px; margin-left: 6px; }
.win-btn {
  width: 30px; height: 28px; border: none; border-radius: 9px; background: rgba(255,255,255,0.05);
  color: var(--muted); font-weight: 800; cursor: pointer; transition: transform 0.18s var(--ease), background 0.18s;
}
.win-btn:hover { transform: scale(1.06); background: rgba(255,255,255,0.13); color: #fff; }
.win-btn.close:hover { background: #dc2626; color: #fff; }

.shell { position: relative; z-index: 5; flex: 1; display: flex; overflow: hidden; }
.sidebar {
  width: 230px; background: rgba(10, 13, 23, 0.84); backdrop-filter: blur(22px);
  border-right: 1px solid var(--border); padding: 14px 12px;
  display: flex; flex-direction: column; gap: 6px; flex-shrink: 0;
}
.nav-btn {
  display: flex; align-items: center; justify-content: space-between;
  padding: 10px 13px; border-radius: 13px; border: 1px solid transparent;
  background: transparent; color: #b5c2d9; font-weight: 700; font-size: 13px; cursor: pointer;
  transition: transform 0.22s var(--ease), background 0.2s ease-out, color 0.2s ease-out, border-color 0.2s ease-out;
}
.nav-btn:hover { background: rgba(255,255,255,0.06); color: #fff; transform: translateX(4px); }
.nav-btn.active {
  background: linear-gradient(90deg, var(--accent-soft), rgba(6, 214, 240, 0.12));
  border-color: var(--accent); color: #fff;
}
.pill-count { font-size: 10.5px; font-weight: 800; padding: 2px 7px; border-radius: 99px; background: rgba(255,255,255,0.1); color: var(--cyan); }

.main { flex: 1; overflow-y: auto; padding: 22px 26px; display: flex; flex-direction: column; }
.main::-webkit-scrollbar { width: 7px; }
.main::-webkit-scrollbar-thumb { background: rgba(148,163,184,0.22); border-radius: 99px; }

.tab { display: none; flex-direction: column; gap: 16px; min-height: 100%; }
.tab.active { display: flex; animation: panelIn 0.34s var(--ease); }
@keyframes panelIn { from { opacity: 0; transform: translate3d(0, 12px, 0) scale(0.992); } to { opacity: 1; transform: translate3d(0, 0, 0) scale(1); } }

.btn {
  border: none; border-radius: 12px; padding: 9px 15px; font-weight: 800; font-size: 12.5px; cursor: pointer;
  display: inline-flex; align-items: center; justify-content: center; gap: 7px;
  transition: transform 0.22s var(--ease), filter 0.2s ease-out, box-shadow 0.2s ease-out, background 0.2s ease-out;
}
.btn:hover:not(:disabled) { transform: scale(1.03); }
.btn:active:not(:disabled) { transform: scale(0.98); }
.btn:disabled { opacity: 0.5; cursor: not-allowed; }
.btn-accent { background: var(--accent); color: #fff; box-shadow: 0 6px 20px var(--accent-soft); }
.btn-cyan { background: linear-gradient(135deg, #0891b2, #0284c7); color: #fff; }
.btn-ghost { background: rgba(255,255,255,0.06); color: #e2e8f0; border: 1px solid var(--border); }
.btn-ghost:hover:not(:disabled) { border-color: var(--accent); color: #fff; }
.btn-danger { background: rgba(239, 68, 68, 0.16); color: #fca5a5; border: 1px solid rgba(239, 68, 68, 0.35); }
.btn-danger:hover:not(:disabled) { background: #dc2626; color: #fff; }

.switch { position: relative; display: inline-block; width: 46px; height: 26px; flex-shrink: 0; }
.switch input { opacity: 0; width: 0; height: 0; position: absolute; }
.slider {
  position: absolute; inset: 0; cursor: pointer; border-radius: 999px;
  background: #1b2236; border: 1px solid rgba(255,255,255,0.14); transition: background 0.24s ease-out;
}
.slider:before {
  content: ""; position: absolute; width: 18px; height: 18px; left: 3px; top: 3px;
  border-radius: 50%; background: #cbd5e1; transition: transform 0.26s var(--ease), background 0.2s;
}
.switch input:checked + .slider { background: var(--accent); border-color: transparent; }
.switch input:checked + .slider:before { transform: translateX(20px); background: #fff; }

.home-stage {
  flex: 1; border-radius: 26px; background: var(--card); border: 1px solid var(--border);
  padding: 24px 28px; display: flex; flex-direction: column; justify-content: space-between; align-items: center;
  position: relative; overflow: hidden; box-shadow: 0 22px 50px rgba(0, 0, 0, 0.42);
}
.home-top-bar { width: 100%; display: flex; justify-content: space-between; align-items: center; z-index: 2; }
.nametag-pill {
  padding: 7px 16px; border-radius: 13px; background: rgba(8, 11, 20, 0.85);
  border: 1px solid var(--accent); font-size: 14px; font-weight: 900; letter-spacing: 0.6px;
}
.skin-center { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px; z-index: 2; }
.skin-img {
  height: 225px; width: auto; image-rendering: pixelated;
  filter: drop-shadow(0 20px 28px rgba(0,0,0,0.68)); transition: transform 0.35s var(--ease);
}
.skin-img.anim { animation: floatSkin 4.2s ease-in-out infinite; }
@keyframes floatSkin {
  0%, 100% { transform: translate3d(0, 0, 0) rotateY(-8deg); }
  50% { transform: translate3d(0, -10px, 0) rotateY(8deg); }
}
.home-bottom-dock { width: 100%; max-width: 680px; display: flex; flex-direction: column; gap: 10px; z-index: 2; }
.launch-split { display: grid; grid-template-columns: 1.25fr 0.75fr 1fr; gap: 9px; }
.launch-big-btn {
  height: 56px; border: none; border-radius: 15px; background: var(--accent); color: #fff;
  font-size: 16px; font-weight: 900; letter-spacing: 0.8px; cursor: pointer;
  box-shadow: 0 10px 28px var(--accent-soft); transition: transform 0.22s var(--ease), filter 0.2s ease-out;
}
.launch-big-btn:hover:not(:disabled) { transform: scale(1.025); filter: brightness(1.12); }
.launch-sp-btn {
  height: 56px; border: 1px solid rgba(6, 214, 240, 0.45); border-radius: 15px;
  background: rgba(6, 214, 240, 0.14); color: #e0faff; font-size: 13.5px; font-weight: 900; cursor: pointer;
  transition: transform 0.22s var(--ease), background 0.2s ease-out;
}
.launch-sp-btn:hover:not(:disabled) { transform: scale(1.025); background: rgba(6, 214, 240, 0.26); }
.prog-track { height: 7px; border-radius: 99px; background: rgba(255,255,255,0.08); overflow: hidden; }
.prog-fill { height: 100%; width: 0%; background: linear-gradient(90deg, var(--accent), var(--cyan)); transition: width 0.3s var(--ease); }

.card { background: var(--card); border: 1px solid var(--border); border-radius: 20px; padding: 18px 20px; }
.section-head { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }
.section-title { font-size: 21px; font-weight: 900; }
input[type="text"], input[type="password"], select {
  background: rgba(9, 13, 24, 0.94); color: #fff; border: 1px solid rgba(255,255,255,0.14);
  border-radius: 11px; padding: 9px 12px; font-size: 13px; font-weight: 600; outline: none;
}
input:focus, select:focus { border-color: var(--accent); }

.prof-list { display: flex; flex-direction: column; gap: 10px; }
.prof-row {
  background: var(--card); border: 1px solid var(--border); border-radius: 18px; padding: 15px 18px;
  display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px; cursor: pointer;
  transition: transform 0.22s var(--ease), border-color 0.2s ease-out, background 0.2s ease-out;
}
.prof-row:hover { transform: scale(1.015); border-color: rgba(255,255,255,0.22); background: var(--card-hover); }
.prof-row.active { border-color: var(--accent); box-shadow: 0 10px 28px var(--accent-soft); }
.prof-stats { display: flex; flex-wrap: wrap; gap: 8px; font-size: 11.5px; color: var(--muted); margin-top: 5px; }
.stat-tag { padding: 3px 9px; border-radius: 8px; background: rgba(255,255,255,0.05); color: #dce5f5; font-weight: 700; }

.inspector-panel {
  background: var(--card); border: 1px solid var(--accent); border-radius: 22px; padding: 20px;
  display: flex; flex-direction: column; gap: 14px; animation: panelIn 0.3s var(--ease);
}
.sub-tabs { display: flex; gap: 6px; flex-wrap: wrap; border-bottom: 1px solid var(--border); padding-bottom: 10px; }
.sub-tab {
  padding: 7px 13px; border-radius: 10px; border: 1px solid var(--border); background: rgba(255,255,255,0.04);
  color: var(--muted); font-size: 12px; font-weight: 800; cursor: pointer;
  transition: transform 0.18s var(--ease), background 0.18s, color 0.18s;
}
.sub-tab:hover { transform: scale(1.03); color: #fff; }
.sub-tab.active { background: var(--accent); border-color: transparent; color: #fff; }

.list-stack { display: flex; flex-direction: column; gap: 8px; }
.list-row {
  background: rgba(10, 14, 24, 0.78); border: 1px solid var(--border); border-radius: 14px;
  padding: 11px 15px; display: flex; align-items: center; justify-content: space-between; gap: 12px;
}
.mod-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(225px, 1fr)); gap: 10px; }
.mod-card {
  background: rgba(10, 14, 24, 0.8); border: 1px solid var(--border); border-radius: 16px;
  padding: 14px; display: flex; flex-direction: column; gap: 8px;
  transition: transform 0.2s var(--ease), border-color 0.2s;
}
.mod-card:hover { transform: scale(1.022); border-color: var(--accent); }
.mod-card.enabled { border-color: var(--accent); background: rgba(255, 51, 85, 0.08); }

.ss-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 10px; }
.ss-card { border-radius: 14px; overflow: hidden; border: 1px solid var(--border); background: #090c14; }
.ss-card img { width: 100%; height: 115px; object-fit: cover; display: block; }

.settings-layout { display: grid; grid-template-columns: 210px 1fr; gap: 16px; flex: 1; }
.set-nav { display: flex; flex-direction: column; gap: 6px; }
.set-cat {
  padding: 11px 14px; border-radius: 13px; border: 1px solid transparent; background: rgba(255,255,255,0.03);
  color: var(--muted); font-weight: 800; font-size: 12.5px; text-align: left; cursor: pointer;
}
.set-cat.active { background: var(--accent-soft); border-color: var(--accent); color: #fff; }
.color-swatches { display: flex; flex-wrap: wrap; gap: 8px; }
.c-swatch { width: 32px; height: 32px; border-radius: 10px; border: 2px solid rgba(255,255,255,0.2); cursor: pointer; transition: transform 0.18s var(--ease); }
.c-swatch:hover { transform: scale(1.14); }
.c-swatch.selected { border-color: #fff; box-shadow: 0 0 14px #fff; }

.console-box {
  background: #04060c; border: 1px solid var(--border); border-radius: 14px; padding: 13px;
  font-family: Consolas, monospace; font-size: 11.5px; color: #b8c7e0; height: 280px; overflow-y: auto; user-select: text;
}

.popover {
  position: fixed; top: 58px; right: 16px; z-index: 120; width: 340px;
  background: #0e1322; border: 1px solid var(--accent); border-radius: 20px; padding: 16px;
  box-shadow: 0 22px 50px rgba(0,0,0,0.65); display: none; flex-direction: column; gap: 10px;
}
.popover.open { display: flex; animation: panelIn 0.24s var(--ease); }

.modal-backdrop {
  position: fixed; inset: 0; z-index: 150; background: rgba(3, 5, 11, 0.78); backdrop-filter: blur(10px);
  display: flex; align-items: center; justify-content: center; padding: 20px;
  opacity: 0; visibility: hidden; pointer-events: none; transition: opacity 0.25s var(--ease), visibility 0.25s;
}
.modal-backdrop.open { opacity: 1; visibility: visible; pointer-events: auto; }
.modal {
  width: 100%; max-width: 560px; background: #0d1220; border: 1px solid var(--accent);
  border-radius: 22px; padding: 22px; display: flex; flex-direction: column; gap: 13px;
  transform: translateY(12px) scale(0.97); transition: transform 0.28s var(--ease);
}
.modal-backdrop.open .modal { transform: translateY(0) scale(1); }

.version-browser {
  max-height: 180px; overflow-y: auto; border: 1px solid var(--border); border-radius: 12px;
  background: #060912; padding: 6px; display: grid; grid-template-columns: repeat(auto-fill, minmax(120px, 1fr)); gap: 5px;
}
.ver-item {
  padding: 7px 9px; border-radius: 8px; border: 1px solid transparent; background: rgba(255,255,255,0.04);
  color: #cbd5e1; font-size: 11.5px; font-weight: 700; cursor: pointer; text-align: left;
}
.ver-item.selected { background: var(--accent-soft); border-color: var(--accent); color: #fff; }

#totemCanvas {
  width: 240px; height: 240px; border-radius: 14px; cursor: crosshair; background: #090e1a;
  border: 2px solid var(--accent); image-rendering: pixelated;
}
.toast {
  position: fixed; bottom: 20px; right: 22px; z-index: 250; background: #101628; border: 1px solid var(--accent);
  color: #fff; padding: 11px 17px; border-radius: 12px; font-size: 12.5px; font-weight: 700;
  opacity: 0; transform: translateY(12px); pointer-events: none; transition: all 0.25s var(--ease);
}
.toast.show { opacity: 1; transform: translateY(0); }
"""
