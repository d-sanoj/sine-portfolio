// Drawing the page on the canvas. Knows how the page sits on the screen; knows nothing
// about time or events (the controllers say when to draw and what is hovered).
// A letter that has finished forming and is not moving is not drawn on the canvas: it is shown as a vector path in an <svg> laid
// over the page instead (see still()), so it stays as sharp as real text at any zoom, pinch or screen. The canvas only ever
// holds what is moving: the beads, and letters while they form.
import { shape, clamp, ease } from '/core/animate/morph.js';
import { Sine } from '/core/index.js';
import { PAD, MAX_EM, LINE, FORM_TIME, MIN_LINE_PX, LOADER_INK, LINE_SEED, LINK_YELLOW, BAND_MARGIN, MAX_PIXEL_RATIO } from '../config.js';

// A line (an underline, a rule) forms from a small circle that swells and stretches out into the line.
// Its terms are the centre and two equal waves going opposite ways (see lineLetter).
const lineShape = (st, p) => {
  if (p >= 1) { if (!st.still) st.still = Sine.trace(st.terms, st.M); return { xy: st.still, hide: 1 }; }
  const a = st.terms[1][1], e = ease(clamp(p));
  const s = Math.min(1, LINE_SEED / a) + (1 - Math.min(1, LINE_SEED / a)) * e; // the circle swells to the line's size ...
  const [dc, w1, w2] = st.terms;
  const xy = Sine.trace([dc, [w1[0], w1[1] * s, w1[2]], [w2[0], w2[1] * s * e, w2[2]]], st.M); // ... as it flattens into it
  return { xy, hide: 1 };
};
const SVG_NS = 'http://www.w3.org/2000/svg';
const shapeOf = (st, p) => (st.line ? lineShape(st, p) : shape(st, p));

// a colour part of the way (k, 0..1) from one #rrggbb colour to another
const rgbOf = (x) => (Array.isArray(x) ? x : [0, 1, 2].map((i) => parseInt(x.slice(1 + 2 * i, 3 + 2 * i), 16))); // '#rrggbb' or [r, g, b]
const blend = (a, b, k) => {
  const A = rgbOf(a), B = rgbOf(b);
  const c = (i) => Math.round(A[i] + (B[i] - A[i]) * k);
  return `rgb(${c(0)},${c(1)},${c(2)})`;
};

export class CanvasView {
  constructor(canvas, model, options = {}) {
    this.canvas = canvas;
    this.g = canvas.getContext('2d');
    this.model = model;
    this.hover = -1; // number of the word under the pointer, or -1
    this.line = options.color || '#e8f1f8';
    this.accent = (model.exact && model.accent) || options.accent || '#ffd9c2';
    this.ruleLetters = [];
    this.geo = { em: 1, ox: 0, oy: 0 }; // pixels per em, and where the page's (0, 0) is
    this.width = 0;
    this.height = 0; // of the whole page
    // The canvas is not as tall as the page (that is tens of millions of pixels on a big screen, cleared and sent to the
    // graphics card every frame). It is a band: the screen plus a margin above and below, placed where the page is being
    // looked at. It scrolls with the page like any element, and is moved (and redrawn) when the screen nears its edge.
    this.bandTop = 0; // where the band's top is, in page pixels
    this.bandH = 0;
    this.ratio = 1; // canvas pixels per CSS pixel
    // the finished letters, as vector paths in page pixels (see still())
    this.svg = document.createElementNS(SVG_NS, 'svg');
    this.svg.id = 'sine-still';
    this.svg.setAttribute('aria-hidden', 'true');
    this.svg.setAttribute('focusable', 'false');
    this.svg.style.cssText = 'position:absolute;left:0;top:0;display:block;overflow:visible;pointer-events:none;';
    canvas.after(this.svg);
    this.shown = new Set(); // the letters whose path is in the svg now
    this.place = ''; // where the page sat when the paths were made
    this.frameNo = 0; // counts frames, so a frame can tell which paths it did not draw (see end())
    // the page colour comes from the plain page, so the two look the same
    if (model.exact && model.background) document.documentElement.style.background = document.body.style.background = model.background;
  }

  // where the page sits on screen
  geometry() {
    const { model, width: w } = this;
    if (model.exact) {
      // like the plain page: its pixel size, centred; only a screen narrower than the page shrinks it
      const contentW = model.page.fitW || model.page.vw;
      const scale = Math.min(1, w / contentW);
      return { em: model.page.px * scale, ox: (w - model.page.vw * scale) / 2, oy: 0, height: model.page.height * scale };
    }
    const [x0, v0, x1, v1] = model.bounds;
    const em = Math.min((w - 2 * w * PAD) / (x1 - x0), MAX_EM);
    const height = em * (v1 - v0) + 2 * w * PAD;
    return { em, ox: (w - em * (x1 - x0)) / 2 - x0 * em, oy: 0, height, flowed: true };
  }

  // Fit to the screen: sizes the canvas, places the page, remakes the width-dependent lines.
  resize() {
    const { canvas, g, model } = this;
    const dpr = window.devicePixelRatio || 1;
    let geo;
    for (let pass = 0; pass < 2; pass++) { // twice: a scrollbar appearing changes the width
      this.width = canvas.clientWidth;
      geo = this.geometry();
      this.height = Math.max(window.innerHeight, geo.height);
      document.body.style.height = this.height + 'px'; // the page is this tall (the canvas no longer is)
    }
    if (geo.flowed) {
      const [, v0, , v1] = model.bounds;
      geo.oy = (this.height - geo.em * (v1 - v0)) / 2 + v1 * geo.em;
    }
    this.geo = geo;
    // lines that run the width of the screen depend on the width
    this.ruleLetters = model.ruleLetters({ left: -geo.ox / geo.em, right: (this.width - geo.ox) / geo.em });
    this.bandH = Math.min(this.height, window.innerHeight + 2 * BAND_MARGIN);
    this.ratio = Math.min(dpr, MAX_PIXEL_RATIO); // a very sharp screen is drawn a little less sharp: far fewer pixels to move
    canvas.style.height = this.bandH + 'px';
    canvas.width = Math.round(this.width * this.ratio);
    canvas.height = Math.round(this.bandH * this.ratio);
    this.bandTop = -1;
    this.follow();
    for (const st of model.letters) st.still = null;
    // The paths are in page pixels, so they are made again only when the page itself has moved or changed size. A phone's address
    // bar sliding in and out changes only the screen's height, which leaves them as they are.
    const place = [geo.em, geo.ox, geo.oy].join();
    if (place !== this.place) {
      this.place = place;
      for (const st of model.letters) st.svg = null;
      this.svg.replaceChildren();
      this.shown.clear();
    }
    this.svg.setAttribute('width', this.width);
    this.svg.setAttribute('height', this.height);
    this.svg.style.width = this.width + 'px';
    this.svg.style.height = this.height + 'px';
  }

  // Keep the band where the screen is. Returns true when it had to move: the canvas is then empty and must be drawn again
  // (in the same frame, so the move never shows).
  follow() {
    const top = window.scrollY, maxTop = Math.max(0, this.height - this.bandH);
    const safe = this.bandTop >= 0 && (top - this.bandTop >= BAND_MARGIN / 3 || this.bandTop === 0)
      && (this.bandTop + this.bandH - (top + window.innerHeight) >= BAND_MARGIN / 3 || this.bandTop >= maxTop);
    if (safe) return false;
    this.bandTop = Math.round(Math.min(maxTop, Math.max(0, top - (this.bandH - window.innerHeight) / 2)));
    this.canvas.style.top = this.bandTop + 'px';
    return true;
  }

  // Start a frame: the band in place, emptied, and set so that drawing is in page pixels.
  begin() {
    const { g, ratio } = this;
    this.follow();
    g.setTransform(ratio, 0, 0, ratio, 0, -this.bandTop * ratio);
    g.clearRect(0, this.bandTop, this.width, this.bandH);
    g.lineCap = 'round';
    g.lineJoin = 'round';
    this.frameNo++;
  }

  // End a frame: a finished letter this frame did not show (it is forming again, or it is away from the screen) leaves the svg.
  end() {
    const { g } = this;
    g.setLineDash([]);
    g.globalAlpha = 1;
    for (const st of this.shown) {
      if (st.svgFrame === this.frameNo) continue;
      st.svg.el.remove();
      this.shown.delete(st);
    }
  }

  // is a letter (or line) anywhere near the band? (the others need no drawing)
  inBand(st) {
    const sy = this.geo.oy - st.cy * this.geo.em, reach = (st.line ? 0.2 : st.rmax) * this.geo.em + 4;
    return sy + reach >= this.bandTop && sy - reach <= this.bandTop + this.bandH;
  }

  // client (screen) coordinates -> page ems
  toPage(clientX, clientY) {
    const r = this.canvas.getBoundingClientRect();
    return { x: (clientX - r.left - this.geo.ox) / this.geo.em, v: (this.geo.oy - (clientY - r.top + this.bandTop)) / this.geo.em };
  }

  colorOf(st) {
    if (st.underline) return LINK_YELLOW; // hyperlinks are underlined in yellow
    const { model } = this;
    return model.exact && model.palette ? model.palette[st.ci] || this.line : this.line;
  }

  // the colour and thickness a letter is drawn with
  inkOf(st, hot, minPx = this.model.exact ? MIN_LINE_PX.exact : MIN_LINE_PX.flowed) {
    const { model } = this;
    const { em } = this.geo;
    return {
      stroke: hot || (!model.exact && st.link) ? this.accent : this.colorOf(st),
      width: Math.max(minPx, em * (hot && !model.exact ? 0.05 : LINE)) * st.lw,
    };
  }

  ink(st, hot, minPx) {
    const { stroke, width } = this.inkOf(st, hot, minPx);
    this.g.strokeStyle = stroke;
    this.g.lineWidth = width;
  }

  // A finished letter, still: its vector path in the svg, in the same place, colour and thickness the canvas would draw it with.
  // The path is made once (from the same points the canvas uses) and kept until the page changes size.
  still(st, hot) {
    const { stroke, width } = this.inkOf(st, hot);
    let s = st.svg;
    if (!s) {
      const { em, ox, oy } = this.geo;
      const { xy } = shapeOf(st, 1);
      let d = '';
      for (const run of st.runs) {
        if (run.hidden) continue; // a finished letter leaves out the stretches where the pen only travels
        for (let j = run.a; j <= run.b; j++) d += (j === run.a ? 'M' : 'L') + (ox + xy[2 * j] * em).toFixed(2) + ' ' + (oy - xy[2 * j + 1] * em).toFixed(2);
      }
      const el = document.createElementNS(SVG_NS, 'path');
      el.setAttribute('d', d);
      if (!st.fill) el.setAttribute('fill', 'none');
      el.setAttribute('stroke-linecap', 'round');
      el.setAttribute('stroke-linejoin', 'round');
      s = st.svg = { el, stroke: '', width: 0 };
    }
    if (s.stroke !== stroke) { s.stroke = stroke; s.el.setAttribute(st.fill ? 'fill' : 'stroke', stroke); }
    if (!st.fill && s.width !== width) { s.width = width; s.el.setAttribute('stroke-width', +width.toFixed(3)); }
    if (!this.shown.has(st)) { this.svg.appendChild(s.el); this.shown.add(st); }
    st.svgFrame = this.frameNo;
  }

  // draw a letter's points (page ems), the stretches where the pen only travels faint; a filled circle is drawn solid, in the same colour
  strokeRuns(st, xy, hide, alpha, dx = 0, dv = 0) {
    const { g } = this;
    const { em, ox, oy } = this.geo;
    for (const run of st.runs) {
      if (run.hidden && hide >= 1) continue;
      g.globalAlpha = alpha * (run.hidden ? 0.3 * (1 - hide) : 1);
      g.setLineDash(run.hidden ? [em * 0.03, em * 0.06] : []);
      g.beginPath();
      for (let j = run.a; j <= run.b; j++) {
        const px = ox + (xy[2 * j] + dx) * em, py = oy - (xy[2 * j + 1] + dv) * em;
        j === run.a ? g.moveTo(px, py) : g.lineTo(px, py);
      }
      if (st.fill) { g.fillStyle = g.strokeStyle; g.fill(); } else g.stroke();
    }
  }

  // The letters arriving: the loader's circle has popped into beads that fly to their places.
  //   circles: [{ st, c: [x, v, r], w, a, k }]  the circle (page ems), its line weight (1 = normal), its
  //            opacity, and how far it is from the loader's colour (k = 0) to its letter's own (k = 1).
  //            `st` lends it a line pattern and a colour. A circle with arc: [a0, a1] is an arc
  //            of the ring, drawn plain over those page angles (v up, so they flip on the canvas).
  //   formed:  [{ st, p }]  letters whose bead has landed; p (0..1) is how far they have formed
  // Lines (underlines, rules) are circles and formed letters too.
  // Nothing here fades: every circle is drawn at full strength, and a solid disc shrinks away
  // instead of fading out. A formed letter is drawn without its fade-in or its travel-stretch fade.
  renderGather({ circles, formed }) {
    const { g } = this;
    this.begin();
    for (const { st, p } of formed) this.drawLetter(st, Math.min(1, p), false, 0, 0, false); // no fade: the gather never fades
    for (const { st, c: [x, v, r], w: weight, a, k = 1, solid = 0, from = LOADER_INK, arc = null } of circles) {
      if (arc) { // an arc of the ring, breaking into its bead
        const { em, ox, oy } = this.geo;
        this.ink(st, false);
        if (k < 1) g.strokeStyle = blend(from, this.colorOf(st), k);
        g.lineWidth *= weight;
        g.globalAlpha = a;
        g.setLineDash([]);
        g.beginPath();
        g.arc(ox + x * em, oy - v * em, r * em, -arc[1], -arc[0]);
        g.stroke();
        continue;
      }
      // the same circle the morph starts from: the position wave plus the strongest wave
      const t1 = st.terms[1];
      const xy = Sine.trace([[0, Math.hypot(x, v), Math.atan2(v, x)], [t1[0], r, t1[2]]], st.M);
      this.ink(st, false);
      if (k < 1) g.strokeStyle = blend(from, this.colorOf(st), k); // from the loader's colour to the letter's own
      if (solid > 0) { // a solid coloured circle of the loader, shrinking into the letter's ring (not fading)
        const { em, ox, oy } = this.geo;
        g.globalAlpha = a;
        g.fillStyle = blend(from, this.colorOf(st), k);
        g.beginPath();
        g.arc(ox + x * em, oy - v * em, r * solid * em, 0, Math.PI * 2);
        g.fill();
      }
      g.lineWidth *= weight;
      this.strokeRuns(st, xy, 0, a);
    }
    this.end();
  }

  // While scrolling: the letters that are on screen (`st.vis`), each forming from its circle from the moment
  // it came into view (`st.enter`, in ms), flying in from `st.shift`. Returns true while any is still moving.
  renderScroll(letters, now, formTime) {
    this.begin();
    let moving = false;
    for (const st of letters) {
      if (!st.vis) continue;
      const p = (now - st.enter) / formTime;
      if (p < 1) moving = true;
      if (p <= 0 || !this.inBand(st)) continue;
      const q = Math.min(1, p), left = q >= 1 ? 0 : 1 - (1 - Math.pow(1 - q, 3));
      this.drawLetter(st, q, st.word >= 0 && st.word === this.hover, st.shift[0] * left, st.shift[1] * left);
    }
    this.end();
    return moving;
  }

  // one letter at progress p (0 = its circle, 1 = the letter), shifted by (dx, dv) page ems; once it has formed and stopped, it is a path
  // With fade, the letter fades in over the first 5% and the stretches where the pen only travels fade away at the end.
  // The gather draws it without either: the travel stretches are left out from the start and it appears at full strength.
  drawLetter(st, p, hot = false, dx = 0, dv = 0, fade = true) {
    if (p >= 1 && !dx && !dv) { this.still(st, hot); return; }
    this.ink(st, hot);
    const { xy, hide } = shapeOf(st, p);
    this.strokeRuns(st, xy, fade ? hide : 1, fade ? clamp(p / 0.05) : 1, dx, dv);
  }

  // time is in seconds since the animation started; Infinity draws the finished page.
  render(time) {
    const { model } = this;
    const { em, oy } = this.geo;
    this.begin();
    // while the letters are forming, only the ones on screen are drawn; afterwards, all that the band holds
    const forming = time < model.end;
    const top = window.scrollY - 40, bottom = window.scrollY + window.innerHeight + 40;
    for (const st of model.letters.concat(this.ruleLetters)) {
      const p = (time - st.start) / FORM_TIME;
      if (p <= 0) continue;
      if (forming) {
        const sy = oy - st.cy * em, reach = st.rmax * em;
        if (sy + reach < top || sy - reach > bottom) continue;
      } else if (!this.inBand(st)) continue;
      const hot = st.word >= 0 && st.word === this.hover; // lines and anything without a word are never "hovered"
      this.drawLetter(st, Math.min(1, p), hot);
    }
    this.end();
  }
}
