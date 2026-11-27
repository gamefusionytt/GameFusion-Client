from ui_theme import UI_CSS


def build_html_ui():
    return r"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>GameFusion Client</title>
<style>""" + UI_CSS + r"""</style>
</head>
<body>
  <div class="bg-layer" id="bgLayer"></div>
  <div class="bg-glow"></div>

  <div id="splash">
    <div class="splash-badge">GF</div>
    <div style="font-size:22px;font-weight:900;letter-spacing:3px;">GAMEFUSION</div>
  </div>

  <header class="topbar pywebview-drag-region">
    <div class="brand-left" onclick="secretLogoClick()">
      <div class="brand-icon">GF</div>
      <span>GAMEFUSION CLIENT</span>
    </div>
    <div class="top-right-hud">
      <button class="hud-icon-btn" onclick="togglePopover('notifPop')">🔔 <span class="notif-badge" id="notifCount">0</span></button>
      <div class="session-chip" id="sessionChip"><span id="sessionText">KEINE AKTIVEN SESSIONS</span></div>
      <button class="hud-icon-btn" onclick="handleLoginClick()">
        <img class="hud-avatar" id="topAvatar" src="https://mc-heads.net/avatar/GameFusion_YT/32" alt="" />
        <span id="topUserName">LOGIN</span>
      </button>
      <button class="hud-icon-btn" title="Freunde" onclick="togglePopover('friendsPop')">👥</button>
      <button class="hud-icon-btn" title="Soziale Konten" onclick="togglePopover('socialsPop')">🔗</button>
      <div class="win-controls">
        <button class="win-btn" onclick="apiPost('/api/window/minimize')">—</button>
        <button class="win-btn" onclick="apiPost('/api/window/fullscreen')">⛶</button>
        <button class="win-btn close" onclick="apiPost('/api/window/close')">✕</button>
      </div>
    </div>
  </header>

  <div class="popover" id="notifPop">
    <div style="display:flex;justify-content:space-between;align-items:center;"><strong>🔔 Hinweise</strong><button class="btn btn-ghost" style="padding:4px 8px;font-size:11px;" onclick="apiPost('/api/notifications/read').then(refreshState)">Gelesen</button></div>
    <div id="notifList" class="list-stack"></div>
  </div>

  <div class="popover" id="friendsPop">
    <strong>👥 Freunde</strong>
    <div style="display:flex;gap:6px;"><input type="text" id="friendNameIn" style="flex:1;padding:7px 9px;" placeholder="Minecraft-Name..." /><button class="btn btn-accent" style="padding:7px 11px;" onclick="addFriend()">+ Adden</button></div>
    <div id="friendsList" class="list-stack" style="max-height:220px;overflow-y:auto;"></div>
  </div>

  <div class="popover" id="socialsPop">
    <strong>🔗 Soziale Konten</strong>
    <div id="socialsLinks" style="display:flex;flex-wrap:wrap;gap:6px;"></div>
    <input type="text" id="socDiscord" placeholder="Discord URL..." />
    <input type="text" id="socTwitch" placeholder="Twitch URL..." />
    <input type="text" id="socYoutube" placeholder="YouTube URL..." />
    <input type="text" id="socGithub" placeholder="GitHub URL..." />
    <button class="btn btn-accent" onclick="saveSocials()">Speichern</button>
  </div>

  <div class="shell">
    <aside class="sidebar">
      <button class="nav-btn active" data-tab="home" onclick="switchTab('home')"><span>▶ Startseite</span></button>
      <button class="nav-btn" data-tab="profiles" onclick="switchTab('profiles')"><span>🗂 Profile</span><span class="pill-count" id="profCountPill">2</span></button>
      <button class="nav-btn" data-tab="skins" onclick="switchTab('skins')"><span>🧥 Eigene Skins</span></button>
      <button class="nav-btn" data-tab="cosmetics" onclick="switchTab('cosmetics')"><span>✨ Capes &amp; Totems</span></button>
      <button class="nav-btn" data-tab="servers" onclick="switchTab('servers')"><span>🌐 Server</span></button>
      <button class="nav-btn" data-tab="settings" onclick="switchTab('settings')"><span>⚙ Einstellungen</span></button>
    </aside>

    <main class="main">
      <section id="tab-home" class="tab active">
        <div class="home-stage">
          <div class="home-top-bar">
            <span style="font-size:11.5px;font-weight:800;color:var(--muted);" id="homeStatsLine">Main • 1.21.11</span>
            <label style="display:flex;align-items:center;gap:8px;font-size:12px;font-weight:800;color:var(--muted);">
              <span>Skin-Animation</span>
              <label class="switch"><input type="checkbox" id="skinAnimToggle" checked onchange="toggleSkinAnim(this.checked)"><span class="slider"></span></label>
            </label>
          </div>

          <div class="skin-center">
            <div class="nametag-pill">⚡ <span id="homeTagName">GameFusion_YT</span></div>
            <img id="homeSkinImg" class="skin-img anim" src="https://mc-heads.net/body/GameFusion_YT/right" alt="Skin" />
          </div>

          <div class="home-bottom-dock">
            <div style="display:flex;justify-content:space-between;font-size:12px;color:var(--muted);">
              <span id="statusText">Bereit zum Starten.</span>
              <span id="statusPct" style="color:var(--cyan);font-weight:900;">0%</span>
            </div>
            <div class="prog-track"><div class="prog-fill" id="progFill"></div></div>
            <div class="launch-split">
              <button id="playBtn" class="launch-big-btn" onclick="launchGame('normal')">STARTEN</button>
              <select id="homeProfSelect" onchange="selectProfile(this.value)"></select>
              <button id="spBtn" class="launch-sp-btn" onclick="launchGame('singleplayer')">🌍 Singleplayer starten</button>
            </div>
          </div>
        </div>
      </section>

      <section id="tab-profiles" class="tab">
        <div class="section-head">
          <div>
            <div class="section-title">Profile</div>
            <div style="font-size:12px;color:var(--muted);">Doppelklick auf ein Profil öffnet darunter alle Mods, Pakete, Welten, Screenshots &amp; Logs.</div>
          </div>
          <button class="btn btn-accent" onclick="openProfileModal(null)">+ Neues Profil</button>
        </div>

        <div id="profilesList" class="prof-list"></div>

        <div id="profileInspector" class="inspector-panel" style="display:none;">
          <div class="section-head">
            <div>
              <div style="font-size:18px;font-weight:900;" id="inspTitle">Profil</div>
              <div style="font-size:12px;color:var(--muted);" id="inspMeta"></div>
            </div>
            <div style="display:flex;gap:7px;flex-wrap:wrap;">
              <button class="btn btn-cyan" onclick="launchGame('singleplayer', null, inspectedProfId)">🌍 Singleplayer starten</button>
              <button class="btn btn-ghost" onclick="checkUpdates()">↻ Updates prüfen</button>
              <button class="btn btn-accent" id="applyUpdatesBtn" style="display:none;" onclick="applyUpdates()">⬆ Aktualisieren</button>
              <button class="btn btn-ghost" onclick="document.getElementById('profileInspector').style.display='none'">✕</button>
            </div>
          </div>

          <div class="sub-tabs">
            <button class="sub-tab active" onclick="setInspTab('mods', this)">🧩 Mods</button>
            <button class="sub-tab" onclick="setInspTab('gfmods', this)">⚡ GameFusion-Mods</button>
            <button class="sub-tab" onclick="setInspTab('store', this)">➕ Mods installieren</button>
            <button class="sub-tab" onclick="setInspTab('rp', this)">🎨 Ressourcenpakete</button>
            <button class="sub-tab" onclick="setInspTab('shaders', this)">🌅 Shader-Pakete</button>
            <button class="sub-tab" onclick="setInspTab('dp', this)">📦 Datenpakete</button>
            <button class="sub-tab" onclick="setInspTab('worlds', this)">🌍 Welten</button>
            <button class="sub-tab" onclick="setInspTab('shots', this)">📸 Screenshots</button>
            <button class="sub-tab" onclick="setInspTab('logs', this)">📄 Logs</button>
          </div>
          <div id="inspBody"></div>
        </div>
      </section>

      <section id="tab-skins" class="tab">
        <div class="section-head">
          <div class="section-title">Eigene Skins</div>
          <div><input type="file" id="skinFileIn" accept="image/png" style="display:none;" onchange="uploadSkinFile(event)" /><button class="btn btn-accent" onclick="document.getElementById('skinFileIn').click()">+ Skin hochladen</button></div>
        </div>
        <div id="skinsGrid" class="mod-grid"></div>
      </section>

      <section id="tab-cosmetics" class="tab">
        <div class="section-title">Capes &amp; Totems (Kostenlos)</div>
        <div style="display:grid;grid-template-columns:1fr 1.2fr;gap:14px;">
          <div class="card" style="display:flex;flex-direction:column;gap:12px;">
            <div style="display:flex;justify-content:space-between;align-items:center;"><strong>🧥 Eigenes Cape</strong><label class="switch"><input type="checkbox" id="capeToggle" onchange="toggleCosmetic('cape', this.checked)"><span class="slider"></span></label></div>
            <div id="capePreview" style="height:160px;border-radius:14px;border:1px dashed var(--border);display:flex;align-items:center;justify-content:center;color:var(--muted);">Kein Cape geladen</div>
            <input type="file" id="capeFileIn" accept="image/png" style="display:none;" onchange="uploadCapeFile(event)" />
            <button class="btn btn-accent" onclick="document.getElementById('capeFileIn').click()">⬆ Cape hochladen</button>
          </div>
          <div class="card" style="display:flex;flex-direction:column;gap:12px;">
            <div style="display:flex;justify-content:space-between;align-items:center;"><strong>🗿 Eigener Totem-Creator (16×16)</strong><label class="switch"><input type="checkbox" id="totemToggle" onchange="toggleCosmetic('totem', this.checked)"><span class="slider"></span></label></div>
            <div style="display:flex;gap:14px;flex-wrap:wrap;align-items:center;">
              <canvas id="totemCanvas" width="16" height="16"></canvas>
              <div style="display:flex;flex-direction:column;gap:8px;flex:1;">
                <input type="color" id="totemColor" value="#ff3355" style="width:46px;height:34px;border:none;background:transparent;" />
                <button class="btn btn-ghost" onclick="loadTotemTemplate()">Vorlage</button>
                <button class="btn btn-ghost" onclick="tCtx.clearRect(0,0,16,16)">Leeren</button>
                <button class="btn btn-accent" onclick="saveTotem()">💾 Totem speichern</button>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section id="tab-servers" class="tab">
        <div class="section-head"><div class="section-title">Server</div><button class="btn btn-ghost" onclick="loadServers(true)">↻ Aktualisieren</button></div>
        <div id="serversList" class="list-stack"></div>
      </section>

      <section id="tab-settings" class="tab">
        <div class="section-title">Einstellungen</div>
        <div class="settings-layout">
          <div class="set-nav">
            <button class="set-cat active" onclick="setSettingsCat('general', this)">⚙ Allgemein &amp; Farbe</button>
            <button class="set-cat" onclick="setSettingsCat('bg', this)">🎨 Hintergrund</button>
            <button class="set-cat" onclick="setSettingsCat('clips', this)">🎥 Clips</button>
            <button class="set-cat" onclick="setSettingsCat('music', this)">🎵 Musik</button>
            <button class="set-cat" onclick="setSettingsCat('adv', this)">🛠 Erweitert</button>
            <button class="set-cat" id="adminCatBtn" style="display:none;" onclick="setSettingsCat('admin', this)">🔐 Admin-Testmodus</button>
          </div>
          <div class="card" id="settingsContent" style="display:flex;flex-direction:column;gap:14px;"></div>
        </div>
      </section>
    </main>
  </div>

  <div id="profileModal" class="modal-backdrop">
    <div class="modal">
      <div style="display:flex;justify-content:space-between;align-items:center;"><strong style="font-size:18px;" id="profModalTitle">Neues Profil</strong><button class="win-btn" onclick="closeProfileModal()">✕</button></div>
      <input type="hidden" id="editProfId" />
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
        <input type="text" id="editProfName" placeholder="Profilname..." />
        <select id="editProfLoader"><option value="fabric">Fabric</option><option value="vanilla">Vanilla</option><option value="forge">Forge</option><option value="neoforge">NeoForge</option><option value="quilt">Quilt</option></select>
      </div>
      <div style="display:flex;gap:6px;">
        <input type="text" id="verSearchIn" style="flex:1;" placeholder="Version suchen (z. B. 1.21.11, 25w, 1.8.9)..." oninput="renderVerBrowser()" />
        <select id="verTypeSel" onchange="renderVerBrowser()"><option value="release">Releases</option><option value="snapshot">Snapshots</option><option value="all">Alle</option></select>
      </div>
      <div id="versionBrowser" class="version-browser"></div>
      <div><div style="display:flex;justify-content:space-between;font-size:12px;"><span>RAM</span><strong id="editRamLbl">4 GB</strong></div><input type="range" id="editProfRam" min="2" max="16" value="4" style="width:100%;" oninput="document.getElementById('editRamLbl').textContent=this.value+' GB'" /></div>
      <button class="btn btn-accent" onclick="saveProfileModal()">Speichern</button>
    </div>
  </div>

  <div id="adminModal" class="modal-backdrop">
    <div class="modal" style="max-width:380px;">
      <strong>🔐 Admin-Zugang</strong>
      <input type="password" id="adminPassIn" placeholder="Passwort..." onkeydown="if(event.key==='Enter') unlockAdmin()" />
      <div style="display:flex;justify-content:flex-end;gap:8px;"><button class="btn btn-ghost" onclick="document.getElementById('adminModal').classList.remove('open')">Abbrechen</button><button class="btn btn-accent" onclick="unlockAdmin()">Entsperren</button></div>
    </div>
  </div>

  <div id="toast" class="toast"></div>

<script>
let state = null, allVersions = [], selectedModalVer = '1.21.11', inspectedProfId = null, inspTab = 'mods', inspData = null, settingsCat = 'general', storeTimer = null, logoClicks = 0, logoTimer = null, toastTimer = null;
const apiGet = async (u) => (await fetch(u)).json();
const apiPost = async (u, b = {}) => (await fetch(u, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(b) })).json();

function showToast(msg) { const t = document.getElementById('toast'); t.textContent = msg; t.classList.add('show'); clearTimeout(toastTimer); toastTimer = setTimeout(() => t.classList.remove('show'), 3000); }
function togglePopover(id) { ['notifPop', 'friendsPop', 'socialsPop'].forEach(pid => document.getElementById(pid).classList.toggle('open', pid === id && !document.getElementById(pid).classList.contains('open'))); }
function switchTab(id) { document.querySelectorAll('.tab').forEach(t => t.classList.remove('active')); document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active')); document.getElementById('tab-' + id).classList.add('active'); document.querySelector(`.nav-btn[data-tab="${id}"]`).classList.add('active'); if (id === 'servers') loadServers(); if (id === 'settings') renderSettingsPanel(); }
document.addEventListener('keydown', (e) => { if (e.key === 'F11') { e.preventDefault(); apiPost('/api/window/fullscreen'); } if (e.ctrlKey && e.shiftKey && e.key.toLowerCase() === 'a') { e.preventDefault(); document.getElementById('adminModal').classList.add('open'); } });
function secretLogoClick() { logoClicks++; clearTimeout(logoTimer); logoTimer = setTimeout(() => logoClicks = 0, 1500); if (logoClicks >= 5) { logoClicks = 0; document.getElementById('adminModal').classList.add('open'); } }
async function unlockAdmin() { const r = await apiPost('/api/admin/unlock', { password: document.getElementById('adminPassIn').value }); showToast(r.message); if (r.ok) { document.getElementById('adminModal').classList.remove('open'); await refreshState(); switchTab('settings'); setSettingsCat('admin', document.getElementById('adminCatBtn')); } }

async function refreshState() { try { state = await apiGet('/api/state'); renderAll(); } catch (e) {} }

function renderAll() {
  if (!state) return;
  const prof = state.active_profile, acc = state.account, accent = (state.ui && state.ui.accent) || '#ff3355';
  document.documentElement.style.setProperty('--accent', accent); document.documentElement.style.setProperty('--accent-soft', accent + '38');
  if (state.ui && state.ui.custom_bg && state.ui.bg_style === 'custom') document.getElementById('bgLayer').style.backgroundImage = `linear-gradient(rgba(7,9,16,0.72), rgba(7,9,16,0.85)), url('/api/ui/custom_bg')`;
  document.getElementById('notifCount').textContent = state.unread_notifications || 0;
  document.getElementById('notifList').innerHTML = (state.notifications || []).map(n => `<div class="list-row" style="padding:8px 10px;font-size:12px;"><span>${n.title}</span><span style="color:var(--muted);">${n.time}</span></div>`).join('');
  const sc = document.getElementById('sessionChip');
  if (state.running_sessions && state.running_sessions.length) { sc.classList.add('live'); document.getElementById('sessionText').textContent = 'IM SPIEL: ' + state.running_sessions[0]; }
  else { sc.classList.remove('live'); document.getElementById('sessionText').textContent = 'KEINE AKTIVEN SESSIONS'; }
  const user = (acc.logged_in || state.admin.offline_test) ? acc.display_name : 'GAMEFUSION_YT';
  document.getElementById('topUserName').textContent = (acc.logged_in || state.admin.offline_test) ? user : 'LOGIN';
  document.getElementById('homeTagName').textContent = user;
  document.getElementById('topAvatar').src = `https://mc-heads.net/avatar/${encodeURIComponent(user)}/32`;
  const activeSkin = (state.skins.items || []).find(s => s.id === state.skins.active_id);
  const skinImg = document.getElementById('homeSkinImg');
  skinImg.src = activeSkin ? `/api/skins/image?id=${activeSkin.id}` : `https://mc-heads.net/body/${encodeURIComponent(user)}/right`;
  skinImg.classList.toggle('anim', !!(state.ui && state.ui.skin_animation));
  document.getElementById('skinAnimToggle').checked = !!(state.ui && state.ui.skin_animation);
  document.getElementById('homeStatsLine').textContent = `${prof.name} • ${prof.version} • Spielzeit: ${prof.playtime_label} • ${prof.storage}`;
  document.getElementById('statusText').textContent = state.status;
  const pct = Math.round((state.progress || 0) * 100);
  document.getElementById('statusPct').textContent = pct + '%'; document.getElementById('progFill').style.width = pct + '%';
  document.getElementById('playBtn').disabled = !!state.is_launching; document.getElementById('spBtn').disabled = !!state.is_launching;
  const hp = document.getElementById('homeProfSelect');
  hp.innerHTML = state.profiles.map(p => `<option value="${p.id}">${p.name} (${p.version})</option>`).join(''); hp.value = prof.id;
  document.getElementById('profCountPill').textContent = state.profiles.length;
  document.getElementById('adminCatBtn').style.display = state.admin.unlocked ? 'block' : 'none';
  document.getElementById('friendsList').innerHTML = (state.friends || []).map(f => `<div class="list-row" style="padding:7px 10px;"><div><strong>${f.name}</strong> <span style="font-size:11px;color:var(--green);">${f.status}</span></div><button class="btn btn-danger" style="padding:4px 8px;font-size:11px;" onclick="apiPost('/api/friends/remove',{id:'${f.id}'}).then(refreshState)">✕</button></div>`).join('');
  document.getElementById('socialsLinks').innerHTML = Object.entries(state.socials || {}).filter(([,v]) => v).map(([k,v]) => `<button class="btn btn-ghost" style="padding:5px 9px;font-size:11px;" onclick="apiPost('/api/open_url',{url:'${v}'})">${k.toUpperCase()} ↗</button>`).join('');
  renderProfilesList(); renderSkinsGrid();
}

function renderProfilesList() {
  document.getElementById('profilesList').innerHTML = state.profiles.map(p => {
    const act = p.id === state.active_profile.id;
    return `<div class="prof-row ${act ? 'active' : ''}" onclick="selectProfile('${p.id}')" ondblclick="inspectProfile('${p.id}')">
      <div>
        <div style="font-size:16px;font-weight:900;">${p.name} ${act ? '<span style="color:var(--accent);font-size:11px;">● AKTIV</span>' : ''}</div>
        <div class="prof-stats">
          <span class="stat-tag">${p.version} • ${p.loader.toUpperCase()}</span>
          <span class="stat-tag">🕒 Zuletzt: ${p.last_played}</span>
          <span class="stat-tag">⏱ Spielzeit: ${p.playtime_label}</span>
          <span class="stat-tag">💾 Speicher: ${p.storage}</span>
        </div>
      </div>
      <div style="display:flex;gap:7px;flex-wrap:wrap;" onclick="event.stopPropagation()">
        <button class="btn btn-accent" onclick="launchGame('normal',null,'${p.id}')">▶ Starten</button>
        <button class="btn btn-cyan" onclick="launchGame('singleplayer',null,'${p.id}')">🌍 Singleplayer</button>
        <button class="btn btn-ghost" onclick="inspectProfile('${p.id}')">📂 Öffnen</button>
        <button class="btn btn-ghost" onclick="openProfileModal('${p.id}')">⚙</button>
        ${state.profiles.length > 1 ? `<button class="btn btn-danger" onclick="deleteProfile('${p.id}')">✕</button>` : ''}
      </div>
    </div>`;
  }).join('');
}

async function inspectProfile(pid) {
  inspectedProfId = pid; inspData = await apiGet('/api/profile/details?id=' + encodeURIComponent(pid));
  const panel = document.getElementById('profileInspector'); panel.style.display = 'flex';
  document.getElementById('inspTitle').textContent = `${inspData.profile.name} — Inhalt`;
  document.getElementById('inspMeta').textContent = `${inspData.profile.version} • ${inspData.profile.loader.toUpperCase()} • ${inspData.profile.ram} GB RAM`;
  renderInspectorBody(); panel.scrollIntoView({ behavior: 'smooth' });
}

function setInspTab(tab, btn) { inspTab = tab; document.querySelectorAll('.sub-tab').forEach(b => b.classList.remove('active')); btn.classList.add('active'); renderInspectorBody(); }

function renderInspectorBody() {
  if (!inspData) return;
  const box = document.getElementById('inspBody'), pid = inspData.profile.id;
  if (inspTab === 'mods') {
    box.innerHTML = `<div style="margin-bottom:8px;"><button class="btn btn-ghost" onclick="apiPost('/api/mods/import',{profile_id:'${pid}'}).then(()=>inspectProfile('${pid}'))">+ .jar hinzufügen</button></div>` +
      (inspData.mods.length ? `<div class="list-stack">` + inspData.mods.map(m => `<div class="list-row"><div><strong>${m.display}</strong><div style="font-size:11px;color:var(--muted);">${m.size} ${m.has_update ? `<span style="color:#4ade80;">• Update (${m.update_info.version_number})</span>` : ''}</div></div><div style="display:flex;align-items:center;gap:10px;"><label class="switch"><input type="checkbox" ${m.enabled?'checked':''} onchange="apiPost('/api/mods/toggle_file',{filename:'${m.filename}',profile_id:'${pid}'}).then(()=>inspectProfile('${pid}'))"><span class="slider"></span></label><button class="btn btn-danger" onclick="apiPost('/api/mods/delete_file',{filename:'${m.filename}',profile_id:'${pid}'}).then(()=>inspectProfile('${pid}'))">✕</button></div></div>`).join('') + `</div>` : `<div style="color:var(--muted);">Keine Mods.</div>`);
  } else if (inspTab === 'gfmods') {
    box.innerHTML = `<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px;">` + state.packs.map(pk => `<button class="btn btn-ghost" onclick="apiPost('/api/mods/pack',{pack_id:'${pk.id}',profile_id:'${pid}'}).then(r=>{showToast(r.message);inspectProfile('${pid}');})">⚡ ${pk.name}</button>`).join('') + `</div><div class="mod-grid">` + inspData.client_mods.map(m => `<div class="mod-card ${m.enabled?'enabled':''}"><div style="display:flex;justify-content:space-between;"><strong>${m.name}</strong><span class="stat-tag">${m.tag}</span></div><div style="font-size:11.5px;color:var(--muted);">${m.desc}</div><div style="display:flex;justify-content:space-between;align-items:center;margin-top:auto;"><span style="font-size:11px;">${m.enabled?'Aktiv':'Aus'}</span><label class="switch"><input type="checkbox" ${m.enabled?'checked':''} onchange="apiPost('/api/mods/toggle',{slug:'${m.slug}',enabled:this.checked,profile_id:'${pid}'}).then(r=>{showToast(r.message);inspectProfile('${pid}');})"><span class="slider"></span></label></div></div>`).join('') + `</div>`;
  } else if (inspTab === 'store') {
    box.innerHTML = `<div style="display:flex;gap:8px;margin-bottom:10px;"><input type="text" id="inspStoreQ" style="flex:1;" placeholder="Mod suchen (live)..." oninput="clearTimeout(storeTimer);storeTimer=setTimeout(searchInspStore,300)" /><select id="inspStoreSrc" onchange="searchInspStore()"><option value="modrinth">Modrinth</option><option value="curseforge">CurseForge</option></select></div><div id="inspStoreRes" class="list-stack"></div>`;
    searchInspStore();
  } else if (inspTab === 'rp') {
    box.innerHTML = `<button class="btn btn-ghost" style="margin-bottom:8px;" onclick="apiPost('/api/open_folder',{kind:'resourcepacks',profile_id:'${pid}'})">📂 Ordner öffnen</button>` + (inspData.resourcepacks.length ? `<div class="list-stack">` + inspData.resourcepacks.map(r => `<div class="list-row"><strong>${r.name}</strong><span class="stat-tag">${r.type}</span></div>`).join('') + `</div>` : `<div style="color:var(--muted);">Leer.</div>`);
  } else if (inspTab === 'shaders') {
    box.innerHTML = `<button class="btn btn-ghost" style="margin-bottom:8px;" onclick="apiPost('/api/open_folder',{kind:'shaderpacks',profile_id:'${pid}'})">📂 Ordner öffnen</button>` + (inspData.shaderpacks.length ? `<div class="list-stack">` + inspData.shaderpacks.map(s => `<div class="list-row"><strong>${s.name}</strong><span class="stat-tag">${s.size}</span></div>`).join('') + `</div>` : `<div style="color:var(--muted);">Leer.</div>`);
  } else if (inspTab === 'dp') {
    box.innerHTML = inspData.datapacks.length ? `<div class="list-stack">` + inspData.datapacks.map(d => `<div class="list-row"><strong>${d.name}</strong><span class="stat-tag">${d.world}</span></div>`).join('') + `</div>` : `<div style="color:var(--muted);">Keine Datenpakete.</div>`;
  } else if (inspTab === 'worlds') {
    box.innerHTML = `<button class="btn btn-cyan" style="margin-bottom:8px;" onclick="launchGame('singleplayer',null,'${pid}')">🌍 Singleplayer starten</button>` + (inspData.worlds.length ? `<div class="list-stack">` + inspData.worlds.map(w => `<div class="list-row"><div><strong>${w.folder}</strong><div style="font-size:11px;color:var(--muted);">${w.updated}</div></div><button class="btn btn-accent" onclick="launchGame('singleplayer',null,'${pid}','${w.folder.replace(/'/g,"\\'")}')">Welt starten ▶</button></div>`).join('') + `</div>` : `<div style="color:var(--muted);">Keine Welten.</div>`);
  } else if (inspTab === 'shots') {
    box.innerHTML = `<button class="btn btn-ghost" style="margin-bottom:8px;" onclick="apiPost('/api/open_folder',{kind:'screenshots',profile_id:'${pid}'})">📂 Ordner öffnen</button>` + (inspData.screenshots.length ? `<div class="ss-grid">` + inspData.screenshots.map(s => `<div class="ss-card"><img src="/api/profile/screenshot?id=${pid}&file=${encodeURIComponent(s.name)}" /><div style="padding:6px;font-size:11px;">${s.name}</div></div>`).join('') + `</div>` : `<div style="color:var(--muted);">Keine Screenshots.</div>`);
  } else if (inspTab === 'logs') {
    box.innerHTML = `<button class="btn btn-ghost" style="margin-bottom:8px;" onclick="apiPost('/api/open_folder',{kind:'logs',profile_id:'${pid}'})">📂 Logs-Ordner</button><pre class="console-box">${inspData.latest_log.replace(/</g,'&lt;')}</pre>`;
  }
}

async function searchInspStore() {
  const q = (document.getElementById('inspStoreQ') || {}).value || '', src = (document.getElementById('inspStoreSrc') || {}).value || 'modrinth';
  const r = await apiPost('/api/store/search', { query: q, source: src, profile_id: inspectedProfId });
  const box = document.getElementById('inspStoreRes'); if (!box) return;
  box.innerHTML = (r.hits || []).map(h => `<div class="list-row"><div><strong>${h.title}</strong><div style="font-size:11.5px;color:var(--muted);">${h.desc}</div></div><button class="btn btn-accent" onclick="apiPost('/api/store/install',{project_id:'${h.id}',title:'${h.title.replace(/'/g,"\\'")}',source:'${h.source}',web_url:'${h.web_url||''}',profile_id:'${inspectedProfId}'}).then(res=>{showToast(res.message);inspectProfile('${inspectedProfId}');})">Installieren</button></div>`).join('') || `<div style="color:var(--muted);">Keine Mods gefunden.</div>`;
}

async function checkUpdates() { const r = await apiPost('/api/profile/check_updates', { profile_id: inspectedProfId }); showToast(r.message); document.getElementById('applyUpdatesBtn').style.display = r.updates > 0 ? 'inline-flex' : 'none'; inspectProfile(inspectedProfId); }
async function applyUpdates() { const r = await apiPost('/api/profile/apply_updates', { profile_id: inspectedProfId }); showToast(r.message); document.getElementById('applyUpdatesBtn').style.display = 'none'; inspectProfile(inspectedProfId); }

function renderSkinsGrid() {
  document.getElementById('skinsGrid').innerHTML = `<div class="mod-card ${state.skins.active_id==='default'?'enabled':''}"><strong>Standard-Skin</strong><button class="btn btn-accent" onclick="apiPost('/api/skins/select',{id:'default'}).then(refreshState)">Nutzen</button></div>` +
    (state.skins.items || []).map(s => `<div class="mod-card ${state.skins.active_id===s.id?'enabled':''}"><strong>${s.name}</strong><img src="/api/skins/image?id=${s.id}" style="height:85px;object-fit:contain;image-rendering:pixelated;" /><div style="display:flex;gap:6px;"><button class="btn btn-accent" style="flex:1;" onclick="apiPost('/api/skins/select',{id:'${s.id}'}).then(refreshState)">Nutzen</button><button class="btn btn-danger" onclick="apiPost('/api/skins/delete',{id:'${s.id}'}).then(refreshState)">✕</button></div></div>`).join('');
}
function uploadSkinFile(ev) { const f = ev.target.files[0]; if (!f) return; const r = new FileReader(); r.onload = async () => { const res = await apiPost('/api/skins/upload', { data_url: r.result, name: f.name }); showToast(res.message); refreshState(); }; r.readAsDataURL(f); }
async function addFriend() { const r = await apiPost('/api/friends/add', { name: document.getElementById('friendNameIn').value }); showToast(r.message); document.getElementById('friendNameIn').value = ''; refreshState(); }
async function saveSocials() { const r = await apiPost('/api/socials/save', { discord: document.getElementById('socDiscord').value, twitch: document.getElementById('socTwitch').value, youtube: document.getElementById('socYoutube').value, github: document.getElementById('socGithub').value }); showToast(r.message); refreshState(); }
function uploadCapeFile(ev) { const f = ev.target.files[0]; if (!f) return; const r = new FileReader(); r.onload = async () => { const res = await apiPost('/api/cosmetics/save', { kind: 'cape', data_url: r.result }); showToast(res.message); document.getElementById('capePreview').innerHTML = `<img src="${r.result}" style="max-height:140px;image-rendering:pixelated;" />`; refreshState(); }; r.readAsDataURL(f); }
async function toggleCosmetic(kind, enabled) { const r = await apiPost('/api/cosmetics/toggle', { kind, enabled }); showToast(r.message); refreshState(); }

const tCanvas = document.getElementById('totemCanvas'), tCtx = tCanvas.getContext('2d'); let painting = false;
tCanvas.addEventListener('mousedown', e => { painting = true; paintPx(e); }); window.addEventListener('mouseup', () => painting = false); tCanvas.addEventListener('mousemove', e => { if (painting) paintPx(e); });
function paintPx(e) { const r = tCanvas.getBoundingClientRect(), x = Math.floor(((e.clientX - r.left)/r.width)*16), y = Math.floor(((e.clientY - r.top)/r.height)*16); if (x>=0&&x<16&&y>=0&&y<16) { tCtx.fillStyle = document.getElementById('totemColor').value; tCtx.fillRect(x,y,1,1); tCtx.fillRect(15-x,y,1,1); } }
function loadTotemTemplate() { tCtx.clearRect(0,0,16,16); tCtx.fillStyle='#ff3355'; tCtx.fillRect(5,3,6,8); tCtx.fillStyle='#06d6f0'; tCtx.fillRect(6,4,1,1); tCtx.fillRect(9,4,1,1); }
async function saveTotem() { const r = await apiPost('/api/cosmetics/save', { kind: 'totem', data_url: tCanvas.toDataURL('image/png') }); showToast(r.message); refreshState(); }

function setSettingsCat(cat, btn) { settingsCat = cat; document.querySelectorAll('.set-cat').forEach(b => b.classList.remove('active')); if (btn) btn.classList.add('active'); renderSettingsPanel(); }
function renderSettingsPanel() {
  if (!state) return; const box = document.getElementById('settingsContent');
  if (settingsCat === 'general') {
    const colors = ['#ff3355', '#06d6f0', '#3b82f6', '#8b5cf6', '#22c55e', '#f59e0b'];
    box.innerHTML = `<strong>Akzentfarbe</strong><div class="color-swatches">${colors.map(c => `<div class="c-swatch ${state.ui.accent===c?'selected':''}" style="background:${c}" onclick="apiPost('/api/ui/settings',{accent:'${c}'}).then(refreshState).then(renderSettingsPanel)"></div>`).join('')}</div><div class="list-row"><span>Beim Start minimieren</span><label class="switch"><input type="checkbox" ${state.ui.hide_on_launch?'checked':''} onchange="apiPost('/api/ui/settings',{hide_on_launch:this.checked})"><span class="slider"></span></label></div>`;
  } else if (settingsCat === 'bg') {
    box.innerHTML = `<strong>Hintergrund</strong><input type="file" id="bgFileIn" accept="image/*" style="display:none;" onchange="uploadBg(event)" /><div style="display:flex;gap:8px;"><button class="btn btn-accent" onclick="document.getElementById('bgFileIn').click()">🖼 Bild wählen</button><button class="btn btn-ghost" onclick="apiPost('/api/ui/settings',{bg_style:'obsidian',custom_bg:false}).then(()=>location.reload())">Standard</button></div>`;
  } else if (settingsCat === 'clips') {
    box.innerHTML = `<strong>Clips</strong><div class="list-row"><span>Clips aktiv</span><label class="switch"><input type="checkbox" ${state.clips.enabled?'checked':''} onchange="apiPost('/api/clips/save',{enabled:this.checked})"><span class="slider"></span></label></div><div class="list-row"><span>Länge (Sek.)</span><input type="text" style="width:90px;" value="${state.clips.length_sec}" onchange="apiPost('/api/clips/save',{length_sec:parseInt(this.value)||30})" /></div>`;
  } else if (settingsCat === 'music') {
    box.innerHTML = `<strong>Musik</strong><div class="list-row"><span>Musik aktiv</span><label class="switch"><input type="checkbox" ${state.music.enabled?'checked':''} onchange="apiPost('/api/music/settings',{enabled:this.checked}).then(refreshState)"><span class="slider"></span></label></div>`;
  } else if (settingsCat === 'adv') {
    box.innerHTML = `<strong>Logs</strong><pre class="console-box">${state.logs.join('\n').replace(/</g,'&lt;')}</pre>`;
  } else if (settingsCat === 'admin' && state.admin.unlocked) {
    box.innerHTML = `<strong>🔐 Admin-Testmodus</strong><div class="list-row"><span>Testmodus (ohne Login)</span><label class="switch"><input type="checkbox" ${state.admin.offline_test?'checked':''} onchange="apiPost('/api/admin/settings',{offline_test:this.checked}).then(refreshState)"><span class="slider"></span></label></div><div style="display:flex;gap:8px;"><input type="text" id="admNameIn" value="${state.admin.offline_name}" /><button class="btn btn-accent" onclick="apiPost('/api/admin/settings',{offline_name:document.getElementById('admNameIn').value}).then(r=>{showToast(r.message);refreshState();})">Speichern</button></div>`;
  }
}
function uploadBg(ev) { const f = ev.target.files[0]; if (!f) return; const r = new FileReader(); r.onload = async () => { const res = await apiPost('/api/ui/upload_bg', { data_url: r.result }); showToast(res.message); refreshState(); }; r.readAsDataURL(f); }

async function selectProfile(id) { await apiPost('/api/profiles/select', { id }); refreshState(); }
async function deleteProfile(id) { const r = await apiPost('/api/profiles/delete', { id }); showToast(r.message); refreshState(); }
async function toggleSkinAnim(enabled) { await apiPost('/api/ui/settings', { skin_animation: enabled }); refreshState(); }

async function openProfileModal(editId) {
  if (allVersions.length < 20) { const r = await apiGet('/api/versions'); allVersions = r.versions || []; }
  const p = editId ? state.profiles.find(x => x.id === editId) : null;
  document.getElementById('editProfId').value = p ? p.id : ''; document.getElementById('editProfName').value = p ? p.name : '';
  document.getElementById('editProfLoader').value = p ? p.loader : 'fabric'; document.getElementById('editProfRam').value = p ? p.ram : 4;
  document.getElementById('editRamLbl').textContent = (p ? p.ram : 4) + ' GB'; selectedModalVer = p ? p.version : '1.21.11';
  renderVerBrowser(); document.getElementById('profileModal').classList.add('open');
}
function closeProfileModal() { document.getElementById('profileModal').classList.remove('open'); }
function renderVerBrowser() {
  const q = document.getElementById('verSearchIn').value.toLowerCase(), t = document.getElementById('verTypeSel').value;
  document.getElementById('versionBrowser').innerHTML = allVersions.filter(v => (!q || v.id.toLowerCase().includes(q)) && (t === 'all' || v.type === t)).slice(0, 100).map(v => `<button class="ver-item ${v.id===selectedModalVer?'selected':''}" onclick="selectedModalVer='${v.id}';renderVerBrowser()">${v.id}</button>`).join('');
}
async function saveProfileModal() {
  const r = await apiPost('/api/profiles/save', { id: document.getElementById('editProfId').value, name: document.getElementById('editProfName').value, version: selectedModalVer, loader: document.getElementById('editProfLoader').value, ram: parseInt(document.getElementById('editProfRam').value) });
  showToast(r.message); if (r.ok) { closeProfileModal(); refreshState(); }
}

async function loadServers() { const r = await apiGet('/api/servers'); document.getElementById('serversList').innerHTML = (r.servers || []).map(s => `<div class="list-row"><div><strong>${s.name}</strong> <span class="stat-tag">${s.ip}</span><div style="font-size:11.5px;color:var(--muted);">${s.desc}</div></div><button class="btn btn-accent" onclick="launchGame('normal','${s.ip}')">Joinen ▶</button></div>`).join(''); }
async function handleLoginClick() { const r = await apiPost((state && state.account.logged_in) ? '/api/logout' : '/api/login'); showToast(r.message); refreshState(); }
async function launchGame(mode = 'normal', serverIp = null, profileId = null, worldName = null) { const r = await apiPost('/api/launch', { mode, server_ip: serverIp, profile_id: profileId, world_name: worldName }); showToast(r.message); refreshState(); }

loadTotemTemplate();
refreshState().then(() => setTimeout(() => document.getElementById('splash').classList.add('hide'), 450));
setInterval(refreshState, 1400);
</script>
</body>
</html>
"""


def build_html_ui():
    return _HTML_TEMPLATE
