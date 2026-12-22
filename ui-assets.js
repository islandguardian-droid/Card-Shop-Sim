// =====================================================================
// Card Shop Sim v5.0 — Custom SVG Icon Sprite, Top-Down Fixtures & PWA
// Zero external dependencies · Theme-aware currentColor duotone strokes
// =====================================================================

const UI_SVG_PATHS = {
  // Navigation & Primary Chrome
  store: `<path d="M3 9.5L4.8 4.5h14.4L21 9.5" fill="currentColor" fill-opacity=".14"/><path d="M3 9.5h18M4 9.5V19a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1V9.5M9.5 20v-6h5v6M3 9.5a2.5 2.5 0 0 0 4.5 1.5A2.5 2.5 0 0 0 12 9.5a2.5 2.5 0 0 0 4.5 1.5A2.5 2.5 0 0 0 21 9.5"/>`,
  order: `<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9L12 3z" fill="currentColor" fill-opacity=".14"/><path d="M12 3l8 4.5v9L12 21l-8-4.5v-9L12 3zM12 12l8-4.5M12 12v9M12 12L4 7.5M8 5.25l8 4.5"/>`,
  rip: `<path d="M12 2.5l2.2 6.3L20.5 11l-6.3 2.2L12 19.5l-2.2-6.3L3.5 11l6.3-2.2L12 2.5z" fill="currentColor" fill-opacity=".18"/><path d="M12 2.5l2.2 6.3L20.5 11l-6.3 2.2L12 19.5l-2.2-6.3L3.5 11l6.3-2.2L12 2.5zM19 4.5l.8 1.7 1.7.8-1.7.8-.8 1.7-.8-1.7-1.7-.8 1.7-.8z"/>`,
  binder: `<rect x="5" y="3" width="15" height="18" rx="2.2" fill="currentColor" fill-opacity=".14"/><rect x="5" y="3" width="15" height="18" rx="2.2"/><path d="M9 3v18M3.5 7.5H6M3.5 12H6M3.5 16.5H6M12.5 8h4.5v5.5h-4.5z"/>`,
  settings: `<circle cx="12" cy="12" r="3" fill="currentColor" fill-opacity=".18"/><path d="M12 2.8v2.2M12 19v2.2M4.9 4.9l1.6 1.6M17.5 17.5l1.6 1.6M2.8 12H5M19 12h2.2M4.9 19.1l1.6-1.6M17.5 6.5l1.6-1.6"/><circle cx="12" cy="12" r="3.2"/><circle cx="12" cy="12" r="7.2" stroke-dasharray="3.2 2.6"/>`,

  // Bespoke Hobby-Shop Icons
  pack: `<rect x="6" y="3.5" width="12" height="17" rx="1.6" fill="currentColor" fill-opacity=".14"/><path d="M6 5.5l1.5-2 1.5 2 1.5-2 1.5 2 1.5-2 1.5 2 1.5-2 1.5 2v13l-1.5 2-1.5-2-1.5 2-1.5-2-1.5 2-1.5-2-1.5 2-1.5-2v-13zM6 7.5h12M6 16.5h12M12 9.5l1.1 2.2 2.4.3-1.8 1.6.5 2.4-2.2-1.2-2.2 1.2.5-2.4-1.8-1.6 2.4-.3z"/>`,
  box: `<rect x="3.5" y="8" width="17" height="12" rx="1.8" fill="currentColor" fill-opacity=".14"/><path d="M3.5 8h17v11a1.5 1.5 0 0 1-1.5 1.5H5A1.5 1.5 0 0 1 3.5 19V8zM5.5 8V5a1.5 1.5 0 0 1 1.5-1.5h10A1.5 1.5 0 0 1 18.5 5v3M8.5 13h7M10 16h4"/>`,
  slab: `<rect x="5" y="2.5" width="14" height="19" rx="2.2" fill="currentColor" fill-opacity=".12"/><rect x="5" y="2.5" width="14" height="19" rx="2.2"/><path d="M5 7h14M8 4.8h4.5M15.5 4.8h1"/><rect x="7.8" y="9.5" width="8.4" height="9.2" rx="1.1" fill="currentColor" fill-opacity=".16"/>`,
  d20: `<polygon points="12,2.5 20.2,7.2 20.2,16.8 12,21.5 3.8,16.8 3.8,7.2" fill="currentColor" fill-opacity=".14"/><polygon points="12,2.5 20.2,7.2 20.2,16.8 12,21.5 3.8,16.8 3.8,7.2"/><polygon points="12,6.2 17,15 7,15"/><path d="M12 2.5v3.7M20.2 7.2L17 15M20.2 16.8L17 15M12 21.5L7 15M12 21.5L17 15M3.8 16.8L7 15M3.8 7.2L7 15M3.8 7.2L12 6.2M20.2 7.2L12 6.2"/>`,
  meeple: `<path d="M12 4a2.4 2.4 0 1 0 0 4.8A2.4 2.4 0 0 0 12 4z" fill="currentColor" fill-opacity=".22"/><path d="M12 8.8a2.3 2.3 0 1 0 0-4.6 2.3 2.3 0 0 0 0 4.6zM5.5 11.5l3.6-1.4h5.8l3.6 1.4-1.3 2.8-2.2-.7 1.4 6.4h-3.2L12 16.2 10.8 20H7.6L9 13.6l-2.2.7-1.3-2.8z" fill="currentColor" fill-opacity=".14"/><path d="M12 8.8a2.3 2.3 0 1 0 0-4.6 2.3 2.3 0 0 0 0 4.6zM5.5 11.5l3.6-1.4h5.8l3.6 1.4-1.3 2.8-2.2-.7 1.4 6.4h-3.2L12 16.2 10.8 20H7.6L9 13.6l-2.2.7-1.3-2.8z"/>`,
  tome: `<path d="M5 4.5A2.5 2.5 0 0 1 7.5 2H19v17.5H7.5A2.5 2.5 0 0 0 5 22V4.5z" fill="currentColor" fill-opacity=".14"/><path d="M5 4.5A2.5 2.5 0 0 1 7.5 2H19v17.5H7.5A2.5 2.5 0 0 0 5 22V4.5zM5 19.5A2.5 2.5 0 0 1 7.5 17H19M12 6.5l1.3 2.4 2.7.5-2 1.9.4 2.7-2.4-1.3-2.4 1.3.4-2.7-2-1.9 2.7-.5z"/>`,
  espresso: `<path d="M4.5 9h11.5v5.5a5.2 5.2 0 0 1-5.2 5.2H9.7a5.2 5.2 0 0 1-5.2-5.2V9z" fill="currentColor" fill-opacity=".16"/><path d="M4.5 9h11.5v5.2a5.2 5.2 0 0 1-5.2 5.2H9.7a5.2 5.2 0 0 1-5.2-5.2V9zM16 10.5h2a2.5 2.5 0 0 1 0 5h-2M3.5 21h14M8 5.8c0-1 .8-1.5.8-2.4M12 5.8c0-1 .8-1.5.8-2.4"/>`,
  tankard: `<path d="M5.5 8h10v11.5a1.5 1.5 0 0 1-1.5 1.5H7a1.5 1.5 0 0 1-1.5-1.5V8z" fill="currentColor" fill-opacity=".16"/><path d="M5.5 8h10v11.5a1.5 1.5 0 0 1-1.5 1.5H7a1.5 1.5 0 0 1-1.5-1.5V8zM15.5 10.5h2.2a2.3 2.3 0 0 1 2.3 2.3v2.4a2.3 2.3 0 0 1-2.3 2.3h-2.2M5 8a2.4 2.4 0 0 1 1.7-4.1A2.8 2.8 0 0 1 12 3.5a2.6 2.6 0 0 1 4.2 1.3A2 2 0 0 1 16 8M8.8 11.5v6M12.2 11.5v6"/>`,
  cart: `<path d="M6.5 7h14l-1.6 7.5a1.5 1.5 0 0 1-1.5 1.2H8.6a1.5 1.5 0 0 1-1.5-1.2L5.4 4.5H3" fill="currentColor" fill-opacity=".12"/><path d="M3 4.5h2.4l1.7 10a1.5 1.5 0 0 0 1.5 1.2h8.8a1.5 1.5 0 0 0 1.5-1.2L20.5 7h-14"/><circle cx="9.5" cy="19.5" r="1.4"/><circle cx="17" cy="19.5" r="1.4"/>`,
  handtruck: `<rect x="10.5" y="7.5" width="7.5" height="6.5" rx="1" fill="currentColor" fill-opacity=".16"/><path d="M4 3.5h2.5l3 14.5h9.5M10.5 7.5h7.5v6.5h-7.5zM9.8 14h8.2"/><circle cx="8.2" cy="18.8" r="2.2"/>`,
  dock: `<rect x="2.5" y="7" width="11.5" height="9" rx="1.2" fill="currentColor" fill-opacity=".14"/><path d="M2.5 7h11.5v9H2.5zM14 10h4.2l2.8 3v3H14v-6zM2.5 19.5h19"/><circle cx="6.5" cy="16.5" r="2"/><circle cx="17.5" cy="16.5" r="2"/>`,
  vault: `<rect x="3.5" y="3.5" width="17" height="17" rx="2.5" fill="currentColor" fill-opacity=".14"/><rect x="3.5" y="3.5" width="17" height="17" rx="2.5"/><circle cx="12" cy="12" r="4"/><path d="M12 8v8M8 12h8M6.5 20.5v1M17.5 20.5v1"/>`,
  trophy: `<path d="M7 4h10v5.5a5 5 0 0 1-10 0V4z" fill="currentColor" fill-opacity=".18"/><path d="M7 4h10v5.5a5 5 0 0 1-10 0V4zM7 6H4v2a3 3 0 0 0 3 3M17 6h3v2a3 3 0 0 1-3 3M12 14.5V19M8.5 19h7v1.5h-7z"/>`,
  foil: `<path d="M12 2.5l1.9 5.6 5.6 1.9-5.6 1.9-1.9 5.6-1.9-5.6-5.6-1.9 5.6-1.9L12 2.5z" fill="currentColor" fill-opacity=".22"/><path d="M12 2.5l1.9 5.6 5.6 1.9-5.6 1.9-1.9 5.6-1.9-5.6-5.6-1.9 5.6-1.9L12 2.5zM18.5 15l.9 2.1 2.1.9-2.1.9-.9 2.1-.9-2.1-2.1-.9 2.1-.9z"/>`,
  loupe: `<circle cx="10.5" cy="10.5" r="6" fill="currentColor" fill-opacity=".15"/><circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5.5 5.5M8.5 8.8c.6-.7 1.4-1.1 2.3-1.1"/>`,

  // Extended Domain & UI Icons
  cards: `<rect x="4" y="6" width="11" height="15" rx="1.8" fill="currentColor" fill-opacity=".16"/><rect x="4" y="6" width="11" height="15" rx="1.8"/><path d="M9 6V4.5A1.5 1.5 0 0 1 10.5 3h8A1.5 1.5 0 0 1 20 4.5v12a1.5 1.5 0 0 1-1.5 1.5H15"/>`,
  wizard: `<path d="M12 3l6.5 13H5.5L12 3z" fill="currentColor" fill-opacity=".16"/><path d="M12 3l6.5 13H5.5L12 3zM3 16.5c3 2 15 2 18 0M10.5 11.5l1.5-2.5 1.5 2.5"/>`,
  tree: `<circle cx="12" cy="7" r="3" fill="currentColor" fill-opacity=".18"/><circle cx="6.5" cy="15.5" r="2.5" fill="currentColor" fill-opacity=".14"/><circle cx="17.5" cy="15.5" r="2.5" fill="currentColor" fill-opacity=".14"/><circle cx="12" cy="7" r="3"/><circle cx="6.5" cy="15.5" r="2.5"/><circle cx="17.5" cy="15.5" r="2.5"/><path d="M12 10v3.2M12 13.2L8.4 14.5M12 13.2l3.6 1.3M12 13.2V21"/>`,
  sun: `<circle cx="12" cy="12" r="4" fill="currentColor" fill-opacity=".22"/><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.3M12 19.2v2.3M4.9 4.9l1.6 1.6M17.5 17.5l1.6 1.6M2.5 12h2.3M19.2 12h2.3M4.9 19.1l1.6-1.6M17.5 6.5l1.6-1.6"/>`,
  moon: `<path d="M20 14.5A8 8 0 1 1 9.5 4a6.4 6.4 0 0 0 10.5 10.5z" fill="currentColor" fill-opacity=".18"/><path d="M20 14.5A8 8 0 1 1 9.5 4a6.4 6.4 0 0 0 10.5 10.5z"/>`,
  play: `<polygon points="6.5,4.5 19.5,12 6.5,19.5" fill="currentColor" fill-opacity=".24"/><polygon points="6.5,4.5 19.5,12 6.5,19.5"/>`,
  pause: `<rect x="6" y="4.5" width="4" height="15" rx="1" fill="currentColor" fill-opacity=".22"/><rect x="14" y="4.5" width="4" height="15" rx="1" fill="currentColor" fill-opacity=".22"/><rect x="6" y="4.5" width="4" height="15" rx="1"/><rect x="14" y="4.5" width="4" height="15" rx="1"/>`,
  fast_forward: `<polygon points="4,5.5 12,12 4,18.5" fill="currentColor" fill-opacity=".18"/><polygon points="12.5,5.5 20.5,12 12.5,18.5" fill="currentColor" fill-opacity=".18"/><polygon points="4,5.5 12,12 4,18.5"/><polygon points="12.5,5.5 20.5,12 12.5,18.5"/>`,
  clock: `<circle cx="12" cy="12" r="8.5" fill="currentColor" fill-opacity=".12"/><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3.2 2"/>`,
  flame: `<path d="M12 2.8c2.6 3.2 6.2 6.1 6.2 10.4a6.2 6.2 0 1 1-12.4 0c0-2.5 1.3-4.6 2.8-6.4-.1 1.8.8 3 2.1 3.2-.5-2.6.2-5.1 1.3-7.2z" fill="currentColor" fill-opacity=".2"/><path d="M12 2.8c2.6 3.2 6.2 6.1 6.2 10.4a6.2 6.2 0 1 1-12.4 0c0-2.5 1.3-4.6 2.8-6.4-.1 1.8.8 3 2.1 3.2-.5-2.6.2-5.1 1.3-7.2z"/>`,
  trend_up: `<path d="M3.5 17l5.5-5.5 4 4L20.5 7" /><path d="M15.5 7h5v5"/>`,
  tag: `<path d="M3.5 11.8V4.5a1 1 0 0 1 1-1h7.3l8.4 8.4a1.4 1.4 0 0 1 0 2l-6.3 6.3a1.4 1.4 0 0 1-2 0l-8.4-8.4z" fill="currentColor" fill-opacity=".15"/><path d="M3.5 11.8V4.5a1 1 0 0 1 1-1h7.3l8.4 8.4a1.4 1.4 0 0 1 0 2l-6.3 6.3a1.4 1.4 0 0 1-2 0l-8.4-8.4z"/><circle cx="8" cy="8" r="1.2" fill="currentColor"/>`,
  map: `<path d="M3.5 6l5.5-2 6 2 5.5-2v14l-5.5 2-6-2-5.5 2V6z" fill="currentColor" fill-opacity=".13"/><path d="M3.5 6l5.5-2 6 2 5.5-2v14l-5.5 2-6-2-5.5 2V6zM9 4v14M15 6v14"/>`,
  megaphone: `<path d="M4.5 10v4h3.2l7.8 4.2V5.8L7.7 10H4.5z" fill="currentColor" fill-opacity=".16"/><path d="M4.5 10v4h3.2l7.8 4.2V5.8L7.7 10H4.5zM8 14l1.2 4.8M18.5 9.2a4 4 0 0 1 0 5.6"/>`,
  door: `<rect x="5" y="3" width="12" height="18" rx="1.4" fill="currentColor" fill-opacity=".14"/><path d="M5 21V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v17M3 21h18"/><circle cx="13.8" cy="12" r="1" fill="currentColor"/>`,
  shield: `<path d="M12 3l7.5 3v5.5c0 4.6-3.2 8.2-7.5 9.5-4.3-1.3-7.5-4.9-7.5-9.5V6L12 3z" fill="currentColor" fill-opacity=".15"/><path d="M12 3l7.5 3v5.5c0 4.6-3.2 8.2-7.5 9.5-4.3-1.3-7.5-4.9-7.5-9.5V6L12 3z"/>`,
  crown: `<path d="M3.5 17.5L5.5 7l4.5 4 2-5.5 2 5.5 4.5-4 2 10.5H3.5z" fill="currentColor" fill-opacity=".2"/><path d="M3.5 17.5L5.5 7l4.5 4 2-5.5 2 5.5 4.5-4 2 10.5H3.5zM4 20h16"/>`,
  gem: `<polygon points="7,4 17,4 21,9.5 12,20.5 3,9.5" fill="currentColor" fill-opacity=".18"/><polygon points="7,4 17,4 21,9.5 12,20.5 3,9.5"/><path d="M3 9.5h18M7 4l2.5 5.5L12 20.5l2.5-11L17 4"/>`,
  dollar: `<circle cx="12" cy="12" r="8.5" fill="currentColor" fill-opacity=".14"/><circle cx="12" cy="12" r="8.5"/><path d="M12 6.8v10.4M14.6 9.3c0-1.1-1.1-1.8-2.6-1.8s-2.5.7-2.5 1.8c0 2.3 5.2 1.4 5.2 3.8 0 1.2-1.1 2-2.7 2s-2.7-.8-2.7-2"/>`,
  gavel: `<path d="M13.5 4.5l6 6-2.5 2.5-6-6 2.5-2.5z" fill="currentColor" fill-opacity=".2"/><path d="M13.5 4.5l6 6-2.5 2.5-6-6 2.5-2.5zM12 11l-7.5 7.5M3.5 20.5h9"/>`,
  lock: `<rect x="5" y="10.5" width="14" height="10" rx="2" fill="currentColor" fill-opacity=".16"/><rect x="5" y="10.5" width="14" height="10" rx="2"/><path d="M8.5 10.5V7.5a3.5 3.5 0 0 1 7 0v3M12 14.5v2.2"/>`,
  unlock: `<rect x="5" y="10.5" width="14" height="10" rx="2" fill="currentColor" fill-opacity=".16"/><rect x="5" y="10.5" width="14" height="10" rx="2"/><path d="M8.5 10.5V7.5a3.5 3.5 0 0 1 6.7-1.4M12 14.5v2.2"/>`,
  refresh: `<path d="M20 11a8 8 0 1 0 2 5.3M20 4.5V11h-6.5"/>`,
  rotate: `<path d="M18.5 7.5A7.5 7.5 0 1 0 19.5 14M18.5 3.5v4.5H14"/>`,
  flip: `<path d="M12 3.5v17M8.5 7L4 12l4.5 5V7z" fill="currentColor" fill-opacity=".18"/><path d="M12 3.5v17M8.5 7L4 12l4.5 5V7zM15.5 7L20 12l-4.5 5V7z"/>`,
  download: `<path d="M12 4v11.5M7.5 11.5L12 16l4.5-4.5M4.5 19.5h15"/>`,
  upload: `<path d="M12 16V4.5M7.5 8.5L12 4l4.5 4.5M4.5 19.5h15"/>`,
  trash: `<path d="M5 7h14l-1.2 13a1.5 1.5 0 0 1-1.5 1.3H7.7A1.5 1.5 0 0 1 6.2 20L5 7z" fill="currentColor" fill-opacity=".12"/><path d="M3.5 7h17M9 7V4.5a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1V7M5 7l1.2 13a1.5 1.5 0 0 0 1.5 1.3h8.6a1.5 1.5 0 0 0 1.5-1.3L19 7M10 11v6M14 11v6"/>`,
  check: `<circle cx="12" cy="12" r="8.5" fill="currentColor" fill-opacity=".15"/><path d="M7.5 12.2l3 3 6-6.5"/>`,
  alert: `<path d="M12 3.5L21 19.5H3L12 3.5z" fill="currentColor" fill-opacity=".16"/><path d="M12 3.5L21 19.5H3L12 3.5zM12 9.5v4.5M12 16.8v.4"/>`,
  star: `<path d="M12 3l2.7 5.6 6.2.9-4.5 4.3 1.1 6.1L12 17l-5.5 2.9 1.1-6.1-4.5-4.3 6.2-.9L12 3z" fill="currentColor" fill-opacity=".2"/><path d="M12 3l2.7 5.6 6.2.9-4.5 4.3 1.1 6.1L12 17l-5.5 2.9 1.1-6.1-4.5-4.3 6.2-.9L12 3z"/>`,
  dragon: `<path d="M4.5 17.5c2-4.5 5.2-6.5 9.5-7 1.4-.2 3-1.2 4-2.5-1 3.2-1 5.5.5 8.5-3.2-.5-5.5.3-7.5 2.5-2.5-1-4.5-1-6.5-1.5z" fill="currentColor" fill-opacity=".18"/><path d="M5 17.5c1.5-4.5 4.5-7 8.5-7.5 2-.2 3.8-1.5 5-3.2M13.5 10c1.8-2.2 1.2-5-1.5-6.2 1 2-.5 3.6-2.5 4.2M6 12.5L4 8.5l4.2 1.4M10.5 18.5c2.2-1.8 4.8-2.2 8-1.8"/>`,
  fox: `<path d="M4.5 5l4.5 3.8h6L19.5 5l1 8.5-8.5 7-8.5-7L4.5 5z" fill="currentColor" fill-opacity=".16"/><path d="M4.5 5l4.5 3.8h6L19.5 5l1 8.5-8.5 7-8.5-7L4.5 5zM9 13h.4M15 13h.4M11 16.5l1 1 1-1"/>`,
  sword: `<path d="M18.5 3.5l2 2-9.5 9.5-2-2 9.5-9.5z" fill="currentColor" fill-opacity=".18"/><path d="M18.5 3.5l2 2-9.5 9.5-2-2 9.5-9.5zM7.5 12.5l4 4M6 18l3-3M4.5 19.5l1.5-1.5"/>`,
  users: `<circle cx="9" cy="8.5" r="3" fill="currentColor" fill-opacity=".16"/><path d="M3.5 19a5.5 5.5 0 0 1 11 0M16 11a2.5 2.5 0 1 0 0-5M15.5 19a4.5 4.5 0 0 1 5-4.4"/><circle cx="9" cy="8.5" r="3"/>`,
  calendar: `<rect x="3.5" y="5" width="17" height="15.5" rx="2" fill="currentColor" fill-opacity=".13"/><rect x="3.5" y="5" width="17" height="15.5" rx="2"/><path d="M3.5 9.8h17M8 3v3.5M16 3v3.5M8 14h2M14 14h2"/>`,
  building: `<rect x="4.5" y="3.5" width="15" height="17" rx="1.5" fill="currentColor" fill-opacity=".14"/><rect x="4.5" y="3.5" width="15" height="17" rx="1.5"/><path d="M8.5 7.5h2M13.5 7.5h2M8.5 11.5h2M13.5 11.5h2M10.5 20.5v-4h3v4"/>`,
  install: `<rect x="5.5" y="2.5" width="13" height="19" rx="2.4" fill="currentColor" fill-opacity=".12"/><rect x="5.5" y="2.5" width="13" height="19" rx="2.4"/><path d="M12 7.5v6.5M9.2 11.5L12 14.3l2.8-2.8M10 18h4"/>`,
  share: `<path d="M12 14V4M8.5 7.5L12 4l3.5 3.5M5 12.5v6a1.5 1.5 0 0 0 1.5 1.5h11a1.5 1.5 0 0 0 1.5-1.5v-6"/>`,
  checklist: `<rect x="4.5" y="3.5" width="15" height="17" rx="2" fill="currentColor" fill-opacity=".13"/><rect x="4.5" y="3.5" width="15" height="17" rx="2"/><path d="M8 9l1.2 1.2L11.5 8M13.5 9.5H16M8 14l1.2 1.2L11.5 13M13.5 14.5H16"/>`,
  gift: `<rect x="4" y="10" width="16" height="10.5" rx="1.5" fill="currentColor" fill-opacity=".14"/><path d="M4 10h16v10.5H4zM3 7h18v3H3zM12 7v13.5M12 7c-1.8-3-5.2-2.6-4.6-.4.4 1.3 2.5 1.2 4.6.4zm0 0c1.8-3 5.2-2.6 4.6-.4-.4 1.3-2.5 1.2-4.6.4z"/>`,
  backpack: `<path d="M6 9.5a6 6 0 0 1 12 0V19a1.5 1.5 0 0 1-1.5 1.5h-9A1.5 1.5 0 0 1 6 19V9.5z" fill="currentColor" fill-opacity=".14"/><path d="M6 9.5a6 6 0 0 1 12 0V19a1.5 1.5 0 0 1-1.5 1.5h-9A1.5 1.5 0 0 1 6 19V9.5zM9.5 4.5V3.5a2.5 2.5 0 0 1 5 0v1M8.5 13h7v4h-7z"/>`,
  eye: `<path d="M2.5 12s3.5-6 9.5-6 9.5 6 9.5 6-3.5 6-9.5 6-9.5-6-9.5-6z" fill="currentColor" fill-opacity=".12"/><path d="M2.5 12s3.5-6 9.5-6 9.5 6 9.5 6-3.5 6-9.5 6-9.5-6-9.5-6z"/><circle cx="12" cy="12" r="2.6"/>`,
  camera: `<rect x="3" y="6.5" width="18" height="13" rx="2" fill="currentColor" fill-opacity=".14"/><path d="M3 8.5a2 2 0 0 1 2-2h2.5l1.5-2h6l1.5 2H19a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-9z"/><circle cx="12" cy="13" r="3.2"/>`,
  globe: `<circle cx="12" cy="12" r="8.5" fill="currentColor" fill-opacity=".12"/><circle cx="12" cy="12" r="8.5"/><ellipse cx="12" cy="12" rx="3.8" ry="8.5"/><path d="M3.8 12h16.4"/>`,
  ticket: `<path d="M3.5 7.5h17v3a2 2 0 0 0 0 4v3h-17v-3a2 2 0 0 0 0-4v-3z" fill="currentColor" fill-opacity=".15"/><path d="M3.5 7.5h17v3a2 2 0 0 0 0 4v3h-17v-3a2 2 0 0 0 0-4v-3zM14.5 7.5v10"/>`,
  target: `<circle cx="12" cy="12" r="8.5" fill="currentColor" fill-opacity=".1"/><circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.8"/><circle cx="12" cy="12" r="1.5" fill="currentColor"/>`,
  bolt: `<polygon points="13.2,2.5 5.5,13 11.5,13 10.5,21.5 18.5,11 12.5,11" fill="currentColor" fill-opacity=".22"/><polygon points="13.2,2.5 5.5,13 11.5,13 10.5,21.5 18.5,11 12.5,11"/>`,
  home: `<path d="M4 10.5L12 4l8 6.5V19.5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1v-9z" fill="currentColor" fill-opacity=".14"/><path d="M4 10.5L12 4l8 6.5V19.5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1v-9zM9.5 20.5V14h5v6.5"/>`,
  edit: `<path d="M15.5 4.5l4 4L9 19H5v-4L15.5 4.5z" fill="currentColor" fill-opacity=".16"/><path d="M15.5 4.5l4 4L9 19H5v-4L15.5 4.5zM13 7l4 4"/>`,
  key: `<circle cx="8.5" cy="12" r="4" fill="currentColor" fill-opacity=".18"/><circle cx="8.5" cy="12" r="4"/><path d="M12.5 12h8M17.5 12v3M20.5 12v2.2"/>`,
  scroll: `<path d="M6 4h11a2 2 0 0 1 2 2v11a3 3 0 0 1-3 3H7a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z" fill="currentColor" fill-opacity=".14"/><path d="M7 4h10a2 2 0 0 1 2 2v11a2.5 2.5 0 0 1-2.5 2.5H6.5A2 2 0 0 1 4.5 17.5V6A2 2 0 0 1 6.5 4zM9 9h6M9 13h5"/>`,
  scales: `<path d="M12 4v16M5 7h14M8.5 20h7M5 7l-2.5 6h5L5 7zM19 7l-2.5 6h5L19 7z"/>`,
  wood: `<rect x="3.5" y="6" width="17" height="12" rx="2" fill="currentColor" fill-opacity=".14"/><rect x="3.5" y="6" width="17" height="12" rx="2"/><path d="M3.5 10h17M3.5 14h17M10 6v4M14 10v4M9 14v4"/>`,
  laptop: `<rect x="4" y="5" width="16" height="11" rx="1.5" fill="currentColor" fill-opacity=".14"/><rect x="4" y="5" width="16" height="11" rx="1.5"/><path d="M2.5 19h19"/>`,
  pastry: `<path d="M4 15.5C4 10 7.6 7 12 7s8 3 8 8.5a2.5 2.5 0 0 1-2.5 2.5h-11A2.5 2.5 0 0 1 4 15.5z" fill="currentColor" fill-opacity=".18"/><path d="M4 15.5C4 10 7.6 7 12 7s8 3 8 8.5a2.5 2.5 0 0 1-2.5 2.5h-11A2.5 2.5 0 0 1 4 15.5zM9 8.5l-1 4.5M15 8.5l1 4.5M12 7v5.5"/>`,
  soda: `<path d="M7 7h10l-1.2 13.5H8.2L7 7z" fill="currentColor" fill-opacity=".16"/><path d="M7 7h10l-1.2 13.5H8.2L7 7zM5.5 7h13M13.5 7l1.5-4h2.5"/>`,
  leaf: `<path d="M19.5 4.5C12 4.5 6.5 8 5.5 16.5c6.5 1 12-2 14-12z" fill="currentColor" fill-opacity=".18"/><path d="M19.5 4.5C12 4.5 6.5 8 5.5 16.5c6.5 1 12-2 14-12zM5 19l8-8"/>`,
  water: `<path d="M12 3.5c4 5 6.5 8.2 6.5 11a6.5 6.5 0 1 1-13 0c0-2.8 2.5-6 6.5-11z" fill="currentColor" fill-opacity=".18"/><path d="M12 3.5c4 5 6.5 8.2 6.5 11a6.5 6.5 0 1 1-13 0c0-2.8 2.5-6 6.5-11z"/>`,
  receipt: `<path d="M6 3.5h12v17l-2-1.5-2 1.5-2-1.5-2 1.5-2-1.5-2 1.5v-17z" fill="currentColor" fill-opacity=".14"/><path d="M6 3.5h12v17l-2-1.5-2 1.5-2-1.5-2 1.5-2-1.5-2 1.5v-17zM9 8.5h6M9 12h6M9 15.5h3.5"/>`,
  walk: `<circle cx="13" cy="5.2" r="1.8" fill="currentColor" fill-opacity=".2"/><circle cx="13" cy="5.2" r="1.8"/><path d="M10.5 10l2-1.5 2.5 2.5 2.5.5M12 11.5l-1.5 4-3 3.5M12.5 14l2.8 2.2 1.2 3.8"/>`,
  wall: `<rect x="3.5" y="5" width="17" height="14" rx="1.2" fill="currentColor" fill-opacity=".15"/><rect x="3.5" y="5" width="17" height="14" rx="1.2"/><path d="M3.5 9.7h17M3.5 14.3h17M9.5 5v4.7M14.5 9.7v4.6M9.5 14.3V19"/>`,
  table: `<rect x="3.5" y="7" width="17" height="5" rx="1.2" fill="currentColor" fill-opacity=".18"/><rect x="3.5" y="7" width="17" height="5" rx="1.2"/><path d="M6 12v7M18 12v7M6 15.5h12"/>`,
  chart: `<path d="M4 19.5h16M6.5 19.5V13h3v6.5M10.8 19.5V8.5h3v11M15 19.5V5h3v14.5" fill="currentColor" fill-opacity=".16"/><path d="M4 19.5h16M6.5 19.5V13h3v6.5M10.8 19.5V8.5h3v11M15 19.5V5h3v14.5"/>`,
  spark: `<path d="M12 4v16M4 12h16M6.5 6.5l11 11M17.5 6.5l-11 11"/>`
};

const EMOJI_ICON_MAP = {
  "🏪": "store", "🏘️": "home", "🏙️": "building", "🏢": "building", "🏛️": "building", "🏠": "home",
  "📦": "box", "🗃️": "box", "🪜": "box", "🏗️": "wall",
  "🃏": "cards", "🎴": "pack", "📘": "binder", "📚": "tome", "📖": "tome", "📜": "scroll", "📋": "checklist",
  "🧙": "wizard", "🔮": "gem", "🪷": "foil", "🕯️": "flame", "🐉": "dragon", "🐲": "dragon", "🦊": "fox", "🪽": "foil",
  "🎲": "d20", "♟️": "meeple", "🧩": "meeple", "🎯": "target", "🎭": "meeple",
  "💎": "gem", "💠": "gem", "✨": "foil", "🌟": "star", "⭐": "star", "🌈": "foil", "🍀": "leaf", "💿": "foil",
  "🏅": "slab", "🏆": "trophy", "🥇": "trophy", "🥈": "trophy", "👑": "crown", "🎖️": "slab",
  "☕": "espresso", "🥐": "pastry", "🍺": "tankard", "🥤": "soda",
  "🛒": "cart", "🛍️": "cart", "🚚": "dock", "✈️": "dock", "📬": "dock", "📥": "download", "📤": "upload", "💾": "download",
  "🔐": "vault", "🔒": "lock", "🔓": "unlock", "🔑": "key", "🗝️": "key",
  "🔬": "loupe", "🔍": "loupe", "🔎": "loupe", "👁️": "eye",
  "🌳": "tree", "🌿": "leaf", "🪵": "wood", "🧱": "wall",
  "🔥": "flame", "⚡": "bolt", "💧": "water", "☀️": "sun", "🌅": "sun", "🌙": "moon", "🕰️": "clock", "⏳": "clock", "📅": "calendar",
  "⚙️": "settings", "🔨": "gavel", "⚖️": "scales", "⚔️": "sword", "🛡️": "shield", "🥊": "sword",
  "💵": "dollar", "💰": "dollar", "💸": "dollar", "💳": "dollar", "🧾": "receipt", "🏷️": "tag", "📈": "trend_up", "📊": "chart",
  "🗺️": "map", "🧭": "map", "🚪": "door", "🪟": "slab", "🪑": "table", "🛋️": "table", "🧶": "wood", "🟣": "wood", "🌀": "foil", "🖼️": "slab", "🚩": "megaphone", "✳️": "spark",
  "📣": "megaphone", "💬": "megaphone", "🎉": "gift", "🎁": "gift", "🎟️": "ticket", "🎪": "store", "📸": "camera", "🌐": "globe", "📡": "globe", "💻": "laptop",
  "🎒": "backpack", "💼": "backpack", "🛎️": "store", "🏺": "trophy", "🐋": "gem",
  "🤝": "users", "👥": "users", "😊": "users", "🧒": "users", "🎓": "tome", "🤖": "settings",
  "🏃": "walk", "🚶": "walk", "🐢": "clock",
  "🔄": "rotate", "✏️": "edit", "🗑️": "trash", "🚨": "alert", "⛔": "alert", "✅": "check", "❌": "alert", "🆕": "foil", "🧹": "refresh", "🛟": "shield", "▶": "play", "⏸": "pause", "⏩": "fast_forward"
};

function uiIcon(name, cls = "") {
  const path = UI_SVG_PATHS[name] || UI_SVG_PATHS.spark;
  return `<span class="ui-ico ${cls}" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round">${path}</svg></span>`;
}

function iconFromEmoji(val, cls = "") {
  if (!val) return uiIcon("spark", cls);
  if (UI_SVG_PATHS[val]) return uiIcon(val, cls);
  const mapped = EMOJI_ICON_MAP[String(val).trim()];
  if (mapped) return uiIcon(mapped, cls);
  return uiIcon("spark", cls);
}

// =====================================================================
// TOP-DOWN ARCHITECTURAL FIXTURE GLYPHS (Sales Floor & Backroom Grids)
// =====================================================================
function fixtureGlyphSvg(def, opts = {}) {
  if (!def) return "";
  const id = def.id || "";
  const cat = def.styleCat || "";

  // Special window showcase with featured item
  if (def.isWindow) {
    const featured = !!opts.hasDisplay;
    const isVault = opts.winKind === "vault";
    return `<svg class="fg-svg" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <rect x="4" y="4" width="24" height="24" rx="4" fill="currentColor" fill-opacity=".14"/>
      <path d="M7 12l5-5M20 25l5-5" stroke-opacity=".5"/>
      ${featured
        ? (isVault
            ? `<rect x="10" y="10" width="12" height="12" rx="2" fill="currentColor" fill-opacity=".28"/><circle cx="16" cy="16" r="2.2"/>`
            : `<path d="M16 8l2 5 5 2-5 2-2 5-2-5-5-2 5-2 2-5z" fill="currentColor" fill-opacity=".38"/>`)
        : `<rect x="11" y="10" width="10" height="12" rx="1.5" stroke-dasharray="2.2 2"/>`}
    </svg>`;
  }

  // Partition walls & swing gate
  if (def.isWall) {
    return `<svg class="fg-svg" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.6">
      <rect x="3" y="3" width="26" height="26" rx="2" fill="currentColor" fill-opacity=".22"/>
      <path d="M3 12h26M3 20h26M12 3v9M20 12v8M12 20v9" stroke-opacity=".55"/>
    </svg>`;
  }
  if (def.isDoorway) {
    return `<svg class="fg-svg" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">
      <path d="M6 25V7h14" stroke-opacity=".35" stroke-dasharray="2.5 2.5"/>
      <path d="M6 25h18"/>
      <path d="M6 7a18 18 0 0 1 18 18" stroke-dasharray="3 2.5"/>
      <circle cx="6" cy="25" r="2" fill="currentColor"/>
    </svg>`;
  }

  // Walkable rugs & carpets
  if (def.walkable) {
    return `<svg class="fg-svg" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.5" stroke-opacity=".68">
      <rect x="4" y="4" width="24" height="24" rx="3" stroke-dasharray="3 2.5" fill="currentColor" fill-opacity=".08"/>
      <polygon points="16,9 22,16 16,23 10,16" fill="currentColor" fill-opacity=".15"/>
    </svg>`;
  }

  // Checkout Counters
  if (def.isCounter || cat === "counter") {
    return `<svg class="fg-svg" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <rect x="5" y="7" width="22" height="16" rx="3" fill="currentColor" fill-opacity=".18"/>
      <rect x="9" y="10" width="8" height="6" rx="1" fill="currentColor" fill-opacity=".26"/>
      <path d="M20 11h3M20 15h3M8 20h16"/>
    </svg>`;
  }

  // Glass Singles Cases
  if (def.isSingles || cat === "singles") {
    return `<svg class="fg-svg" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <rect x="4" y="6" width="24" height="20" rx="3" fill="currentColor" fill-opacity=".16"/>
      <path d="M8 10l4-2M20 24l4-2" stroke-opacity=".5"/>
      <polygon points="16,10 21,16 16,22 11,16" fill="currentColor" fill-opacity=".28"/>
    </svg>`;
  }

  // Play Tables & Booths
  if (def.isTable || cat === "play") {
    return `<svg class="fg-svg" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">
      <rect x="7" y="8" width="18" height="16" rx="3" fill="currentColor" fill-opacity=".2"/>
      <path d="M16 10v12M11 5h10M11 27h10M4 13v6M28 13v6" stroke-opacity=".7"/>
    </svg>`;
  }

  // Espresso / Tavern / Pastry / Soda Bars
  if (def.isBar || cat === "bar") {
    if (id.includes("tavern")) return uiIcon("tankard", "fg-ico");
    if (id.includes("pastry")) return uiIcon("pastry", "fg-ico");
    if (id.includes("soda")) return uiIcon("soda", "fg-ico");
    return uiIcon("espresso", "fg-ico");
  }

  // Board Game Shelves
  if (def.isBgShelf || cat === "bg") {
    return `<svg class="fg-svg" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round">
      <rect x="4" y="5" width="24" height="22" rx="3" fill="currentColor" fill-opacity=".14"/>
      <path d="M4 16h24M16 5v22"/>
      <rect x="7" y="8" width="6" height="5" rx="1" fill="currentColor" fill-opacity=".28"/>
      <rect x="19" y="19" width="6" height="5" rx="1" fill="currentColor" fill-opacity=".28"/>
    </svg>`;
  }

  // RPG Bookcases
  if (def.isRpgShelf || cat === "rpg") {
    return `<svg class="fg-svg" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round">
      <rect x="4" y="5" width="24" height="22" rx="3" fill="currentColor" fill-opacity=".14"/>
      <path d="M9.5 8v16M14 8v16M18.5 8v16M23 9l-1 15"/>
    </svg>`;
  }

  // Accessories / Dice Spinner
  if (def.isSpinner || cat === "acc") {
    return uiIcon(id.includes("dice") ? "d20" : "backpack", "fg-ico");
  }

  // Climate Vault Safe
  if (def.isVault) {
    return uiIcon("vault", "fg-ico");
  }

  // Backroom Storage Racks & Pallets
  if (def.isStorageRack || cat === "backroom") {
    return `<svg class="fg-svg" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round">
      <rect x="4" y="5" width="24" height="22" rx="2.5" fill="currentColor" fill-opacity=".15"/>
      <path d="M4 12.5h24M4 19.5h24M12 5v22M20 5v22" stroke-opacity=".55"/>
    </svg>`;
  }

  // Backroom Workstations & Facilities
  if (cat === "work") {
    if (def.isHandTruck) return uiIcon("handtruck", "fg-ico");
    if (def.isBreakNook) return uiIcon("espresso", "fg-ico");
    if (def.isReceivingDesk) return uiIcon("dock", "fg-ico");
    if (def.isCaseBench) return uiIcon("box", "fg-ico");
    if (def.isGradingDesk) return uiIcon("loupe", "fg-ico");
    if (def.isShippingDesk) return uiIcon("laptop", "fg-ico");
    if (def.isRoasteryPrep) return uiIcon("pastry", "fg-ico");
    if (def.isDemoBench) return uiIcon("meeple", "fg-ico");
    if (def.isBrewCellar) return uiIcon("tankard", "fg-ico");
    if (def.isGmWorkshop) return uiIcon("d20", "fg-ico");
    if (def.isJudgeOffice) return uiIcon("scales", "fg-ico");
    if (def.isPrizeLocker) return uiIcon("trophy", "fg-ico");
    if (def.isBulkTable) return uiIcon("cards", "fg-ico");
    if (def.isCommunityDesk) return uiIcon("checklist", "fg-ico");
    return uiIcon("settings", "fg-ico");
  }

  // Decor items
  if (cat === "decor") {
    return iconFromEmoji(def.icon, "fg-ico");
  }

  // Standard Retail Booster Shelves / Gondolas
  return `<svg class="fg-svg" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">
    <rect x="4" y="6" width="24" height="20" rx="3" fill="currentColor" fill-opacity=".16"/>
    <path d="M4 16h24"/>
    <rect x="7.5" y="9" width="4.5" height="4.5" rx=".8" fill="currentColor" fill-opacity=".32"/>
    <rect x="14" y="9" width="4.5" height="4.5" rx=".8" fill="currentColor" fill-opacity=".32"/>
    <rect x="20.5" y="9" width="4" height="4.5" rx=".8" fill="currentColor" fill-opacity=".32"/>
    <rect x="7.5" y="18.5" width="7" height="4.5" rx=".8" fill="currentColor" fill-opacity=".22"/>
    <rect x="17" y="18.5" width="7.5" height="4.5" rx=".8" fill="currentColor" fill-opacity=".22"/>
  </svg>`;
}

// Clean animated vector shopper pips for the live Sales Floor grid
const SHOPPER_PIP_COLORS = ["#18634a", "#1d5bd6", "#c96a08", "#0a857a", "#b45309", "#d41b45"];
function shopperPipHtml(tokenVal) {
  let idx = 0;
  if (typeof tokenVal === "number") idx = tokenVal;
  else if (typeof tokenVal === "string" && tokenVal.length) idx = tokenVal.codePointAt(0) || 0;
  const col = SHOPPER_PIP_COLORS[Math.abs(idx) % SHOPPER_PIP_COLORS.length];
  return `<span class="g-shopper" aria-hidden="true">
    <span class="shopper-pip" style="--pip-c:${col};">
      <svg viewBox="0 0 20 20" fill="none">
        <circle cx="10" cy="7" r="3.4" fill="#fff"/>
        <path d="M4.2 16.5c.7-3 2.8-4.5 5.8-4.5s5.1 1.5 5.8 4.5" fill="#fff" fill-opacity=".92"/>
      </svg>
    </span>
  </span>`;
}

// =====================================================================
// START SCREEN CUSTOM VECTOR CARD FAN ARTWORK (ZERO EMOJIS)
// =====================================================================
function renderHeroCardFanSvg() {
  return `
    <div class="hero-fan-wrap" aria-hidden="true">
      <svg class="hero-fan-svg" viewBox="0 0 260 132" fill="none" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <linearGradient id="hfLeft" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="#e0533c"/>
            <stop offset="100%" stop-color="#9e1f24"/>
          </linearGradient>
          <linearGradient id="hfRight" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="#2f74e8"/>
            <stop offset="100%" stop-color="#173a86"/>
          </linearGradient>
          <linearGradient id="hfGold" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="#fde68a"/>
            <stop offset="50%" stop-color="#e59e1f"/>
            <stop offset="100%" stop-color="#ad6108"/>
          </linearGradient>
          <linearGradient id="hfHolo" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="#ffffff" stop-opacity=".52"/>
            <stop offset="45%" stop-color="#ffffff" stop-opacity=".04"/>
            <stop offset="70%" stop-color="#6ee7b7" stop-opacity=".28"/>
            <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
          </linearGradient>
          <filter id="hfSh" x="-20%" y="-20%" width="140%" height="145%">
            <feDropShadow dx="0" dy="6" stdDeviation="5" flood-color="#0a0f18" flood-opacity=".28"/>
          </filter>
        </defs>

        <!-- Soft pedestal aura -->
        <ellipse cx="130" cy="120" rx="84" ry="8" fill="currentColor" fill-opacity=".10"/>

        <!-- Left card: Base '99 Flame -->
        <g transform="translate(82 70) rotate(-17) translate(-34 -48)" filter="url(#hfSh)">
          <rect width="68" height="96" rx="9" fill="url(#hfLeft)" stroke="#fff4dc" stroke-width="2.5"/>
          <rect x="7" y="8" width="54" height="44" rx="5" fill="#2c0d10" fill-opacity=".35" stroke="#ffffff" stroke-opacity=".3" stroke-width="1"/>
          <path d="M34 15c7 9 11 14 11 21a11 11 0 1 1-22 0c0-5 2.5-9 5.5-12-.4 4.5 2 6.8 4.6 6.8-1.2-5.5-.4-11.2.9-15.8z" fill="#fde08d"/>
          <rect x="8" y="59" width="38" height="4.5" rx="2.2" fill="#fff4dc" fill-opacity=".78"/>
          <rect x="8" y="68" width="52" height="3.5" rx="1.7" fill="#fff4dc" fill-opacity=".36"/>
          <text x="34" y="86" text-anchor="middle" font-size="7.5" font-weight="900" letter-spacing="0.8" fill="#fff4dc" font-family="-apple-system,BlinkMacSystemFont,sans-serif">BASE '99</text>
        </g>

        <!-- Right card: Urza's Arcane -->
        <g transform="translate(178 70) rotate(17) translate(-34 -48)" filter="url(#hfSh)">
          <rect width="68" height="96" rx="9" fill="url(#hfRight)" stroke="#e4efff" stroke-width="2.5"/>
          <rect x="7" y="8" width="54" height="44" rx="5" fill="#0b1a3d" fill-opacity=".38" stroke="#ffffff" stroke-opacity=".3" stroke-width="1"/>
          <polygon points="34,14 46,30 34,46 22,30" fill="#93c5fd"/>
          <polygon points="34,14 40,30 34,46 28,30" fill="#e0f2fe" fill-opacity=".68"/>
          <rect x="8" y="59" width="40" height="4.5" rx="2.2" fill="#e0f2fe" fill-opacity=".78"/>
          <rect x="8" y="68" width="52" height="3.5" rx="1.7" fill="#e0f2fe" fill-opacity=".36"/>
          <text x="34" y="86" text-anchor="middle" font-size="7.5" font-weight="900" letter-spacing="0.8" fill="#e4efff" font-family="-apple-system,BlinkMacSystemFont,sans-serif">URZA'S</text>
        </g>

        <!-- Center Hero Card: Foil Holo Chase -->
        <g transform="translate(130 58) translate(-38 -53)" filter="url(#hfSh)">
          <rect width="76" height="106" rx="10" fill="url(#hfGold)" stroke="#fffbeb" stroke-width="2.8"/>
          <rect width="76" height="106" rx="10" fill="url(#hfHolo)"/>
          <rect x="7.5" y="9" width="61" height="49" rx="5.5" fill="#1e1507" fill-opacity=".32" stroke="#fff9db" stroke-opacity=".55" stroke-width="1.2"/>
          <path d="M38 15l5.4 13.4L57 33.8l-13.6 5.4L38 52.6l-5.4-13.4L19 33.8l13.6-5.4L38 15z" fill="#fffdf2"/>
          <circle cx="54" cy="20" r="2.2" fill="#fef08a"/>
          <circle cx="23" cy="46" r="1.8" fill="#fef08a"/>
          <rect x="9" y="66" width="44" height="5" rx="2.5" fill="#fffdf2" fill-opacity=".92"/>
          <rect x="9" y="76" width="58" height="3.5" rx="1.7" fill="#fffdf2" fill-opacity=".46"/>
          <rect x="9" y="84" width="32" height="3.5" rx="1.7" fill="#fffdf2" fill-opacity=".34"/>
          <rect x="41" y="81" width="28" height="13" rx="4" fill="#18634a" stroke="#fffbeb" stroke-width="1"/>
          <text x="55" y="89.8" text-anchor="middle" font-size="6.1" font-weight="900" letter-spacing="0.2" fill="#fffdf2" font-family="-apple-system,BlinkMacSystemFont,sans-serif">GEM 10</text>
        </g>
      </svg>
    </div>
  `;
}

// =====================================================================
// PWA INSTALL, IOS GUIDE, THEME-COLOR SYNC & SERVICE WORKER LIFECYCLE
// =====================================================================
const THEME_META_COLORS = {
  cozy: "#f5f0e6",
  cardshop: "#eef3f9",
  tavern: "#11141b"
};

function syncThemeColorMeta(theme) {
  const meta = document.getElementById("meta-theme-color");
  if (meta) meta.setAttribute("content", THEME_META_COLORS[theme] || THEME_META_COLORS.cozy);
}

const PWA = {
  deferredPrompt: null,
  waitingWorker: null,
  isStandalone: false,
  isIos: false,
  swRegistered: false,

  detect() {
    this.isStandalone =
      (window.matchMedia && window.matchMedia("(display-mode: standalone)").matches) ||
      window.navigator.standalone === true;
    const ua = window.navigator.userAgent || "";
    this.isIos = /iphone|ipad|ipod/i.test(ua) || (/macintosh/i.test(ua) && "ontouchend" in document);
  },

  init() {
    this.detect();

    window.addEventListener("beforeinstallprompt", (e) => {
      e.preventDefault();
      this.deferredPrompt = e;
      this.refreshInstallUi();
    });

    window.addEventListener("appinstalled", () => {
      this.deferredPrompt = null;
      this.isStandalone = true;
      this.refreshInstallUi();
      if (typeof showToast === "function") showToast("Card Shop Sim installed to your home screen!");
    });

    if ("serviceWorker" in navigator && (location.protocol === "https:" || location.hostname === "localhost" || location.hostname === "127.0.0.1")) {
      window.addEventListener("load", () => {
        navigator.serviceWorker.register("./sw.js", { scope: "./" }).then((reg) => {
          this.swRegistered = true;
          if (reg.waiting && navigator.serviceWorker.controller) {
            this.onUpdateReady(reg.waiting);
          }
          reg.addEventListener("updatefound", () => {
            const nw = reg.installing;
            if (!nw) return;
            nw.addEventListener("statechange", () => {
              if (nw.state === "installed" && navigator.serviceWorker.controller) {
                this.onUpdateReady(nw);
              }
            });
          });
        }).catch(() => {});

        let refreshing = false;
        navigator.serviceWorker.addEventListener("controllerchange", () => {
          if (refreshing) return;
          refreshing = true;
          window.location.reload();
        });
      });
    }
  },

  onUpdateReady(worker) {
    this.waitingWorker = worker;
    const el = document.getElementById("pwa-update-banner");
    if (!el) return;
    el.hidden = false;
    el.innerHTML = `
      <div class="pwa-update-inner">
        <span>${uiIcon("foil", "ico-sm")} <b>Update Ready</b> · New version cached</span>
        <button class="btn xs primary" onclick="PWA.applyUpdate()">Reload</button>
      </div>
    `;
  },

  applyUpdate() {
    if (this.waitingWorker) {
      this.waitingWorker.postMessage({ type: "SKIP_WAITING" });
    } else {
      window.location.reload();
    }
  },

  refreshInstallUi() {
    if (typeof UI !== "undefined") {
      if (UI.onStartScreen && typeof renderStartScreen === "function") renderStartScreen();
      else if (UI.tab === "manage" && typeof renderMain === "function") renderMain();
    }
  },

  canPromptNative() {
    return !!this.deferredPrompt && !this.isStandalone;
  },

  renderInstallButton(context = "start") {
    this.detect();
    if (this.isStandalone) {
      if (context === "manage") {
        return `<div class="pwa-installed-pill">${uiIcon("check", "ico-sm")} Installed Offline App</div>`;
      }
      return "";
    }
    const label = this.canPromptNative()
      ? "Install App (Offline Ready)"
      : this.isIos
      ? "Add to Home Screen (iOS)"
      : "Install App (Offline Ready)";
    const cls = context === "start" ? "btn sm block pwa-install-btn" : "btn sm primary block pwa-install-btn";
    return `<button class="${cls}" onclick="PWA.triggerInstall()">${uiIcon("install", "ico-sm")} ${label}</button>`;
  },

  async triggerInstall() {
    if (this.deferredPrompt) {
      const promptEvent = this.deferredPrompt;
      this.deferredPrompt = null;
      promptEvent.prompt();
      try {
        const res = await promptEvent.userChoice;
        if (res && res.outcome === "accepted") {
          this.isStandalone = true;
        }
      } catch (e) {}
      this.refreshInstallUi();
      return;
    }
    this.openInstallHelpModal();
  },

  openInstallHelpModal() {
    const root = document.getElementById("modal-root");
    if (!root) return;
    const isIos = this.isIos;
    root.innerHTML = `
      <div class="modal-backdrop" onclick="if(event.target===this)closeModal()">
        <div class="modal">
          <div class="modal-handle" aria-hidden="true"></div>
          <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;">
            <div class="shop-icon">${uiIcon("install")}</div>
            <div>
              <h2 class="modal-title" style="margin:0;">Install Card Shop Sim</h2>
              <div class="card-sub">Play full-screen and 100% offline from your home screen</div>
            </div>
          </div>
          ${isIos ? `
            <div class="stat-box" style="margin-bottom:10px;">
              <div style="font-weight:800;font-size:13px;margin-bottom:6px;">On Safari (iPhone &amp; iPad):</div>
              <ol class="pwa-steps">
                <li>Tap the <b>Share</b> button ${uiIcon("share", "ico-xs")} in Safari's toolbar.</li>
                <li>Scroll down and tap <b>Add to Home Screen</b>.</li>
                <li>Tap <b>Add</b> in the top corner to install Card Shop Sim.</li>
              </ol>
            </div>
          ` : `
            <div class="stat-box" style="margin-bottom:10px;">
              <div style="font-weight:800;font-size:13px;margin-bottom:6px;">Install from your browser:</div>
              <ol class="pwa-steps">
                <li>Open your browser menu (<b>⋮</b> or address-bar install icon).</li>
                <li>Choose <b>Install app</b> or <b>Add to Home Screen</b>.</li>
                <li>Launch anytime offline — your saves stay local on this device.</li>
              </ol>
            </div>
          `}
          <button class="btn primary block" onclick="closeModal()">Got It</button>
        </div>
      </div>
    `;
  }
};

PWA.init();
