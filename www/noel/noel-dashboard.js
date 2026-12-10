/* Décoration locale du dashboard. Aucun service d'éclairage ou d'alarme. */
class NoelAmbianceCard extends HTMLElement {
  constructor() {
    super(); this.attachShadow({mode:'open'});
    this.shadowRoot.innerHTML = `<style>:host{display:block} .badge{padding:10px 12px;border:1px solid #bca26855;border-radius:14px;background:linear-gradient(120deg,#19382d,#20241f);color:#eed9a6;font:500 14px sans-serif;text-align:center} [hidden]{display:none!important}</style><div class="badge" hidden></div>`;
  }
  setConfig(config) { this.config=config; this.update(); }
  set hass(hass) { this._hass=hass; this.update(); }
  connectedCallback() { this.timer=setInterval(()=>this.update(),60000); this.update(); }
  disconnectedCallback() { clearInterval(this.timer); this.removeDecor(); }
  getCardSize() { return this.active ? 1 : 0; }
  removeDecor() { this.decor?.remove(); this.decor=null; }
  update() {
    if (!this.config || !this._hass || !this.isConnected) return;
    this.active=this._hass.states[this.config.entity]?.state==='on';
    const badge=this.shadowRoot.querySelector('.badge');
    badge.hidden=!this.active;
    if (!this.active) { this.removeDecor(); return; }
    const parts=new Intl.DateTimeFormat('en-CA',{timeZone:'Europe/Zurich',year:'numeric',month:'numeric',day:'numeric'}).formatToParts(new Date());
    const date=Object.fromEntries(parts.map(p=>[p.type,Number(p.value)]));
    const year=date.year+(date.month===12 && date.day>25 ? 1 : 0);
    const days=Math.round((Date.UTC(year,11,25)-Date.UTC(date.year,date.month-1,date.day))/86400000);
    badge.textContent=days===0?'🎄 Joyeux Noël !':`✧ ${days} jour${days>1?'s':''} avant Noël ✧`;
    if (this.decor) return;
    this.decor=document.createElement('div');
    this.decor.setAttribute('aria-hidden','true');
    this.decor.style.cssText='position:fixed;inset:0;pointer-events:none;z-index:3;overflow:hidden;';
    const root=this.decor.attachShadow({mode:'open'});
    root.innerHTML=`<style>
      :host{pointer-events:none} .frame{position:absolute;inset:0;border:1px solid #ceb16a40;box-shadow:inset 0 0 65px #12604326;border-radius:12px}
      .wire{position:absolute;top:-13px;left:0;right:0;height:28px;border-bottom:2px solid #355442;border-radius:0 0 45% 45%;display:flex;justify-content:space-around}
      .bulb{position:relative;top:23px;width:7px;height:11px;border-radius:45%;background:#e6c77f;box-shadow:0 0 9px #e6c77f99}
      .bulb:nth-child(3n){background:#5da68a;box-shadow:0 0 9px #5da68a99}
      .flake{position:absolute;top:-25px;color:#eef9ff;opacity:.45;animation:fall linear infinite;will-change:transform}
      @keyframes fall{from{transform:translate3d(0,-30px,0) rotate(0)}to{transform:translate3d(35px,110vh,0) rotate(160deg)}}
      @media(prefers-reduced-motion:reduce){.flake{display:none}}
    </style><div class="frame"></div><div class="wire">${'<i class="bulb"></i>'.repeat(22)}</div>${Array.from({length:18},(_,i)=>`<span class="flake" style="left:${(i*37)%100}%;font-size:${9+i%4*3}px;animation-duration:${18+i%7*3}s;animation-delay:-${i*2}s">${i%3===0?'❄':'·'}</span>`).join('')}`;
    document.body.append(this.decor);
  }
}
if (!customElements.get('noel-ambiance-card')) customElements.define('noel-ambiance-card',NoelAmbianceCard);
