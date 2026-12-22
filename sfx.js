/* Card Shop Sim v5.1 — Zero-File Procedural Web Audio SFX & Android Haptics */
(function (root) {
  "use strict";

  const AudioCtx = root.AudioContext || root.webkitAudioContext || null;

  const state = {
    sfx: true,
    haptics: true,
    ctx: null,
    master: null,
    noiseBuf: null,
    unlocked: false,
    lastDedicatedMs: 0,
    lastRegisterMs: 0,
    lastUiTapMs: 0
  };

  function nowMs() {
    return (typeof performance !== "undefined" && performance.now) ? performance.now() : Date.now();
  }

  function ensureContext() {
    if (!AudioCtx) return null;
    if (!state.ctx) {
      try {
        const ctx = new AudioCtx();
        const master = ctx.createGain();
        master.gain.value = 0.34;
        if (typeof ctx.createDynamicsCompressor === "function") {
          const comp = ctx.createDynamicsCompressor();
          comp.threshold.value = -14;
          comp.knee.value = 18;
          comp.ratio.value = 4;
          comp.attack.value = 0.004;
          comp.release.value = 0.12;
          master.connect(comp);
          comp.connect(ctx.destination);
        } else {
          master.connect(ctx.destination);
        }
        state.ctx = ctx;
        state.master = master;
      } catch (e) {
        return null;
      }
    }
    return state.ctx;
  }

  function getNoiseBuffer(ctx) {
    if (state.noiseBuf && state.noiseBuf.sampleRate === ctx.sampleRate) {
      return state.noiseBuf;
    }
    const len = Math.floor(ctx.sampleRate * 0.38);
    const buf = ctx.createBuffer(1, len, ctx.sampleRate);
    const data = buf.getChannelData(0);
    let last = 0;
    for (let i = 0; i < len; i++) {
      const white = Math.random() * 2 - 1;
      // Gently shaped noise for crisp paper/foil/wood transients
      last = (last + 0.24 * white) / 1.24;
      data[i] = white * 0.55 + last * 0.75;
    }
    state.noiseBuf = buf;
    return buf;
  }

  function unlock() {
    if (!AudioCtx) return false;
    const ctx = ensureContext();
    if (!ctx) return false;
    if (ctx.state === "suspended") {
      try {
        const p = ctx.resume();
        if (p && typeof p.catch === "function") p.catch(function () {});
      } catch (e) {}
    }
    state.unlocked = true;
    return true;
  }

  function bindAutoUnlock() {
    if (typeof root.addEventListener !== "function") return;
    const onGesture = function () {
      unlock();
      if (state.ctx && state.ctx.state === "running") {
        root.removeEventListener("pointerdown", onGesture, true);
        root.removeEventListener("touchstart", onGesture, true);
        root.removeEventListener("keydown", onGesture, true);
        root.removeEventListener("click", onGesture, true);
      }
    };
    root.addEventListener("pointerdown", onGesture, { capture: true, passive: true });
    root.addEventListener("touchstart", onGesture, { capture: true, passive: true });
    root.addEventListener("keydown", onGesture, { capture: true, passive: true });
    root.addEventListener("click", onGesture, { capture: true, passive: true });
  }

  function readyCtx() {
    if (!state.sfx || !AudioCtx) return null;
    const ctx = ensureContext();
    if (!ctx) return null;
    if (ctx.state === "suspended") {
      try {
        const p = ctx.resume();
        if (p && typeof p.catch === "function") p.catch(function () {});
      } catch (e) {}
      if (!state.unlocked) return null;
    }
    return ctx;
  }

  function tone(ctx, opts) {
    const t0 = opts.t;
    const dur = opts.dur || 0.12;
    const osc = ctx.createOscillator();
    const g = ctx.createGain();
    osc.type = opts.type || "sine";
    osc.frequency.setValueAtTime(opts.f0, t0);
    if (opts.f1 && opts.f1 !== opts.f0) {
      osc.frequency.exponentialRampToValueAtTime(Math.max(20, opts.f1), t0 + dur);
    }
    const peak = Math.max(0.0005, opts.gain || 0.12);
    const atk = opts.attack || 0.005;
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(peak, t0 + atk);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    osc.connect(g);
    g.connect(state.master);
    osc.start(t0);
    osc.stop(t0 + dur + 0.015);
  }

  function noiseBurst(ctx, opts) {
    const t0 = opts.t;
    const dur = opts.dur || 0.1;
    const src = ctx.createBufferSource();
    src.buffer = getNoiseBuffer(ctx);
    const flt = ctx.createBiquadFilter();
    flt.type = opts.filterType || "bandpass";
    flt.frequency.setValueAtTime(opts.f0 || 1800, t0);
    if (opts.f1 && opts.f1 !== opts.f0) {
      flt.frequency.exponentialRampToValueAtTime(Math.max(60, opts.f1), t0 + dur);
    }
    flt.Q.value = opts.q || 1.4;
    const g = ctx.createGain();
    const peak = Math.max(0.0005, opts.gain || 0.12);
    const atk = opts.attack || 0.008;
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(peak, t0 + atk);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    src.connect(flt);
    flt.connect(g);
    g.connect(state.master);
    src.start(t0, Math.random() * 0.08, dur + 0.02);
  }

  // 1. Soft pack foil tear (Pack Ripper)
  function packTear() {
    state.lastDedicatedMs = nowMs();
    const ctx = readyCtx();
    if (!ctx) return;
    const t = ctx.currentTime;
    // Main wrapper tear sweep
    noiseBurst(ctx, { t: t, dur: 0.18, filterType: "bandpass", f0: 1350, f1: 4400, q: 1.8, gain: 0.22, attack: 0.012 });
    // Secondary crisp foil crinkle tail
    noiseBurst(ctx, { t: t + 0.065, dur: 0.11, filterType: "highpass", f0: 3600, f1: 5400, q: 0.9, gain: 0.12, attack: 0.006 });
    // Soft low snap of sealed edge opening
    tone(ctx, { t: t + 0.01, dur: 0.05, type: "triangle", f0: 340, f1: 150, gain: 0.07, attack: 0.003 });
  }

  // 2. Crisp card flip click (Pack Ripper)
  function cardFlip() {
    state.lastDedicatedMs = nowMs();
    const ctx = readyCtx();
    if (!ctx) return;
    const t = ctx.currentTime;
    noiseBurst(ctx, { t: t, dur: 0.036, filterType: "highpass", f0: 2100, f1: 3800, q: 1.0, gain: 0.13, attack: 0.002 });
    tone(ctx, { t: t, dur: 0.042, type: "triangle", f0: 540, f1: 230, gain: 0.09, attack: 0.002 });
  }

  // 3. Bright shimmer chime (Holo / Mythic / SIR pulls & Gem Mint 10 slab reveals)
  function chaseShimmer(tier) {
    state.lastDedicatedMs = nowMs();
    const ctx = readyCtx();
    if (!ctx) return;
    const t = ctx.currentTime;
    const isGem10 = tier === "gem10";
    const notes = isGem10
      ? [1046.5, 1318.5, 1568.0, 2093.0, 2637.0] // C6 E6 G6 C7 E7
      : [1046.5, 1318.5, 1568.0, 1975.5, 2349.3]; // C6 E6 G6 B6 D7 (major 9th sparkle)
    const step = isGem10 ? 0.062 : 0.052;
    notes.forEach(function (freq, idx) {
      const nt = t + idx * step;
      const dur = isGem10 ? 0.44 : 0.34;
      tone(ctx, { t: nt, dur: dur, type: "triangle", f0: freq, f1: freq, gain: isGem10 ? 0.12 : 0.095, attack: 0.006 });
      tone(ctx, { t: nt + 0.008, dur: dur * 0.9, type: "sine", f0: freq * 2.003, f1: freq * 2.0, gain: isGem10 ? 0.055 : 0.042, attack: 0.008 });
    });
    if (isGem10) {
      // Extra crystalline crown bell on Gem Mint 10
      tone(ctx, { t: t + notes.length * step + 0.02, dur: 0.58, type: "sine", f0: 3135.96, f1: 3135.96, gain: 0.075, attack: 0.01 });
    }
  }

  // 4. Era-evolving cash register chime (1999-2008 mechanical bell -> 2009+ modern POS scanner)
  function register(year, isBigHit) {
    const ms = nowMs();
    const minGap = isBigHit ? 160 : 320;
    if (ms - state.lastRegisterMs < minGap) return;
    state.lastRegisterMs = ms;
    const ctx = readyCtx();
    if (!ctx) return;
    const t = ctx.currentTime;
    const y = Number(year) || 1999;

    if (y <= 2008) {
      // 1999-2008 Classic Mechanical Cash Register Bell
      noiseBurst(ctx, { t: t, dur: 0.026, filterType: "bandpass", f0: 950, f1: 600, q: 1.5, gain: 0.09, attack: 0.002 });
      const bellAt = function (bt, gainScale) {
        tone(ctx, { t: bt, dur: 0.36, type: "sine", f0: 1480, f1: 1476, gain: 0.11 * gainScale, attack: 0.003 });
        tone(ctx, { t: bt, dur: 0.24, type: "triangle", f0: 2990, f1: 2985, gain: 0.055 * gainScale, attack: 0.003 });
        tone(ctx, { t: bt, dur: 0.16, type: "sine", f0: 4435, f1: 4425, gain: 0.025 * gainScale, attack: 0.002 });
      };
      bellAt(t + 0.018, 1.0);
      if (isBigHit) {
        bellAt(t + 0.135, 0.85);
      }
    } else {
      // 2009+ Crisp Modern POS Barcode Scanner Beep
      if (isBigHit) {
        tone(ctx, { t: t, dur: 0.055, type: "sine", f0: 2380, f1: 2380, gain: 0.10, attack: 0.003 });
        tone(ctx, { t: t + 0.068, dur: 0.085, type: "sine", f0: 3160, f1: 3160, gain: 0.115, attack: 0.003 });
      } else {
        tone(ctx, { t: t, dur: 0.058, type: "sine", f0: 2640, f1: 2640, gain: 0.095, attack: 0.003 });
        tone(ctx, { t: t, dur: 0.048, type: "triangle", f0: 5280, f1: 5280, gain: 0.018, attack: 0.003 });
      }
    }
  }

  // 5. Subtle wooden gavel tap on Sunday Auctions
  function gavel() {
    state.lastDedicatedMs = nowMs();
    const ctx = readyCtx();
    if (!ctx) return;
    const t = ctx.currentTime;
    const knock = function (kt, scale) {
      tone(ctx, { t: kt, dur: 0.085, type: "triangle", f0: 205, f1: 92, gain: 0.20 * scale, attack: 0.002 });
      tone(ctx, { t: kt, dur: 0.05, type: "sine", f0: 460, f1: 240, gain: 0.08 * scale, attack: 0.002 });
      noiseBurst(ctx, { t: kt, dur: 0.032, filterType: "bandpass", f0: 780, f1: 420, q: 2.2, gain: 0.12 * scale, attack: 0.002 });
    };
    knock(t, 0.85);
    knock(t + 0.115, 1.05);
  }

  function bidTick() {
    const ctx = readyCtx();
    if (!ctx) return;
    const t = ctx.currentTime;
    tone(ctx, { t: t, dur: 0.032, type: "sine", f0: 780, f1: 620, gain: 0.038, attack: 0.002 });
  }

  // 6. Warm storefront bell for 11 AM counter walk-ins
  function walkIn() {
    state.lastDedicatedMs = nowMs();
    const ctx = readyCtx();
    if (!ctx) return;
    const t = ctx.currentTime;
    tone(ctx, { t: t, dur: 0.24, type: "sine", f0: 659.25, f1: 659.25, gain: 0.095, attack: 0.005 }); // E5
    tone(ctx, { t: t + 0.11, dur: 0.34, type: "sine", f0: 523.25, f1: 523.25, gain: 0.10, attack: 0.005 }); // C5
  }

  // 7. Soft muted UI button tick
  function uiTap() {
    const ms = nowMs();
    if (ms - state.lastDedicatedMs < 95 || ms - state.lastUiTapMs < 55) return;
    state.lastUiTapMs = ms;
    const ctx = readyCtx();
    if (!ctx) return;
    const t = ctx.currentTime;
    tone(ctx, { t: t, dur: 0.022, type: "triangle", f0: 660, f1: 410, gain: 0.042, attack: 0.002 });
  }

  // 8. Optional Android haptics via navigator.vibrate()
  const HAPTIC_PATTERNS = {
    chase: [18, 35, 28],
    gem10: [25, 40, 25, 40, 45],
    walkin: [20, 45, 20],
    tap: [12]
  };

  function haptic(kind) {
    if (!state.haptics) return false;
    if (typeof navigator === "undefined" || typeof navigator.vibrate !== "function") return false;
    const pattern = HAPTIC_PATTERNS[kind] || HAPTIC_PATTERNS.tap;
    try {
      return !!navigator.vibrate(pattern);
    } catch (e) {
      return false;
    }
  }

  function configure(opts) {
    if (!opts || typeof opts !== "object") return;
    if (typeof opts.sfx === "boolean") state.sfx = opts.sfx;
    if (typeof opts.haptics === "boolean") state.haptics = opts.haptics;
  }

  bindAutoUnlock();

  root.SFX = {
    configure: configure,
    unlock: unlock,
    isSfxEnabled: function () { return state.sfx; },
    isHapticsEnabled: function () { return state.haptics; },
    packTear: packTear,
    cardFlip: cardFlip,
    chaseShimmer: chaseShimmer,
    register: register,
    gavel: gavel,
    bidTick: bidTick,
    walkIn: walkIn,
    uiTap: uiTap,
    haptic: haptic
  };
})(typeof window !== "undefined" ? window : globalThis);
