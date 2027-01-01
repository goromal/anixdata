const $ = (id) => document.getElementById(id);
const mapView = (() => {
  const map = $("map"),
    drawing = $("drawing");
  const palette = [
    "#db9d72",
    "#8cb9a0",
    "#b8a2c6",
    "#e0bd69",
    "#90acc5",
    "#cf9597",
    "#b3bc7d",
    "#7ab8ba",
    "#c5a286",
  ];
  const colors = {
    "Roman Empire": "#db7859",
    "Parthian Empire": "#dcb04d",
    "Han dynasty": "#78ad94",
    "Kushan Empire": "#ac90b8",
    "Saka Kingdom": "#8aaec6",
    "Hindu kingdoms": "#d69a76",
  };
  let manual = false,
    network = false;
  let data,
    selected,
    entries,
    paths,
    width,
    height,
    x = 480,
    y = -390,
    scale,
    frame;
  const color = (name) => {
    if (byGovernment) return formColor(name);
    let hash = 0;
    for (const char of name) hash = (hash * 31 + char.codePointAt(0)) | 0;
    return colors[name] || palette[Math.abs(hash) % palette.length];
  };
  function svg(parent, tag, attrs, name) {
    const element = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [key, value] of Object.entries(attrs)) element.setAttribute(key, value);
    if (name) element.dataset.name = name;
    parent.append(element);
    return element;
  }
  $("rivers").setAttribute("d", atlas.rivers);
  $("land").setAttribute("d", atlas.land);
  for (let lon = -1800; lon <= 1800; lon += 150)
    svg($("grid"), "path", { d: `M${lon} -1080v2160` });
  for (let lat = -900; lat <= 900; lat += 180) svg($("grid"), "path", { d: `M-1800 ${lat}h3600` });

  function load(layer) {
    data = layer;
    entries = Object.entries(data).sort(
      (a, b) => (b[1].area || b[1].size || 0) - (a[1].area || a[1].size || 0),
    );
    paths = new Map();
    $("areas").replaceChildren();
    for (const [name, entity] of entries) {
      if (!entity.path) continue;
      const fill = color(name);
      const path = svg($("areas"), "path", { d: entity.path, fill, stroke: dark(fill) }, name);
      paths.set(name, path);
    }
  }
  function dark(fill) {
    return (
      "#" +
      fill
        .slice(1)
        .match(/../g)
        .map((c) =>
          Math.floor(parseInt(c, 16) * 0.62)
            .toString(16)
            .padStart(2, "0"),
        )
        .join("")
    );
  }
  function highlight(name, links) {
    selected = name;
    network = links.length > 0;
    for (const [n, path] of paths) {
      const marked = n === name || links.includes(n);
      path.classList.toggle("chosen", marked);
      path.style.opacity = !matchesForm(n) ? 0.15 : network && !marked && !byGovernment ? 0.36 : 1;
    }
    render();
  }
  function labels() {
    const group = $("labels");
    group.replaceChildren();
    const controls = width < 760 ? [0, 0, 48, 116] : [0, 0, 65, 148];
    const occupied = [
      controls,
      [0, height - 58, 180, height],
      [width - 170, height - 40, width, height],
    ];
    function label(name, px, py, ocean = false) {
      const active = selected === name;
      const inset = py < controls[3] + 12 ? controls[2] : 3;
      const w = Math.min(
        (width - inset - 4) / 2,
        name.length * (active ? 5 : ocean ? 6.5 : 4.1) + 6,
      );
      const left = Math.max(inset, Math.min(width - 2 * w - 3, px - w));
      const right = left + 2 * w;
      const blocked = (y) =>
        y < 10 ||
        y > height - 10 ||
        occupied.some(([l, t, r, b]) => l < right && r > left && t < y + 11 && b > y - 11);
      if (!ocean && blocked(py)) {
        const shift = [py + 21, py - 21].find((y) => !blocked(y));
        if (shift !== undefined && (active || profiles[name] || data[name].site)) py = shift;
      }
      if (py < 10 || py > height - 10) return;
      if (
        !active &&
        (Math.abs(px - left - w) > w ||
          occupied.some(([l, t, r, b]) => l < right && r > left && t < py + 11 && b > py - 11))
      )
        return;
      occupied.push([left, py - 11, right, py + 11]);
      svg(
        group,
        "text",
        {
          x: left + w,
          y: py + 5,
          class: ocean ? "ocean" : active ? "selected" : "",
          textLength: Math.min(width - 10, 2 * w - 12),
          lengthAdjust: "spacingAndGlyphs",
        },
        ocean ? null : name,
      ).textContent = name;
    }
    const screen = ([a, b]) => [width / 2 + (a - x) * scale, height / 2 + (b - y) * scale];
    const visible = (px, py) => px > 0 && py > 0 && px < width && py < height;
    const candidates = [];
    for (const [name, item] of entries) {
      if (!matchesForm(name) && selected !== name) continue;
      const [px, py] = screen(item.point);
      if (!visible(px, py)) continue;
      const extent = Math.sqrt(item.size || 0) * scale * 10;
      const active = name === selected;
      const dot = !item.path || extent < 9;
      // Reserve the center so a selected label cannot cover a small country.
      if (active && !dot && extent < 37) occupied.push([px - 8, py - 8, px + 8, py + 8]);
      if (dot && (!item.size || active || profiles[name] || scale > 0.9)) {
        occupied.push([px - 6, py - 6, px + 6, py + 6]);
        svg(
          group,
          "circle",
          {
            cx: px,
            cy: py,
            r: active ? 7 : 5,
            fill: byGovernment ? color(name) : dark(color(name)),
          },
          name,
        );
      }
      if (active || item.path === undefined || extent > (profiles[name] ? 18 : 37)) {
        candidates.push({
          name,
          px,
          py: dot ? py - 18 : py,
          priority: active ? Infinity : extent + (profiles[name] ? 65 : 0),
        });
      }
    }
    for (const [name, item] of entries) {
      if (!item.marker || !item.path || !matchesForm(name)) continue;
      const [cx, cy] = screen(item.marker);
      if (visible(cx, cy)) {
        occupied.push([cx - 5, cy - 5, cx + 5, cy + 5]);
        svg(
          group,
          "circle",
          { cx, cy, r: 4, fill: byGovernment ? color(name) : dark(color(name)) },
          name,
        );
      }
    }
    for (const c of candidates.sort((a, b) => b.priority - a.priority)) label(c.name, c.px, c.py);
    // Small regions and city markers must stay clickable above neighboring labels.
    for (const marker of group.querySelectorAll("circle")) group.append(marker);
    for (const [name, a, b] of [
      ["Atlantic Ocean", -395, -268],
      ["Indian Ocean", 740, 220],
      ["Pacific Ocean", -1430, 60],
      ["Pacific Ocean", 1550, 80],
      ["Arctic Ocean", 420, -968],
    ]) {
      const [px, py] = screen([a, b]);
      if (visible(px, py) && scale > 0.24 && scale < 1.55) label(name, px, py, true);
    }
  }
  function worldScale() {
    return Math.min(width / 3680, height / 1810);
  }
  function render() {
    if (!data) return;
    width = map.clientWidth;
    height = map.clientHeight;
    if (!width || !height) return;
    if (!scale) scale = Math.min(width / 1860, height / 970);
    scale = Math.max(worldScale(), Math.min(14, scale));
    const dx = Math.max(0, 1840 - width / (2 * scale));
    const dy = Math.max(0, 915 - height / (2 * scale));
    x = Math.max(-dx, Math.min(dx, x));
    y = -145 + Math.max(-dy, Math.min(dy, y + 145));
    $("surface").setAttribute(
      "transform",
      `translate(${width / 2} ${height / 2}) scale(${scale}) translate(${-x} ${-y})`,
    );
    $("rivers").style.opacity = Math.min(0.85, scale * 0.78);
    labels();
  }
  function schedule() {
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(render);
  }
  function onDate(year) {
    if (manual) return;
    if (selected && year !== "present" && !network) {
      locate();
      return;
    }
    if (year <= -3200) {
      x = 410;
      y = -352;
      scale = Math.min(width / 315, height / 250);
    } else if (year <= -2000) {
      x = 515;
      y = -345;
      scale = Math.min(width / 620, height / 420);
    } else if (year < -400 || (year < 1500 && width < 760)) {
      x = 510;
      y = -384;
      scale = Math.min(width / 1650, height / 900);
    } else {
      x = 0;
      y = -145;
      scale = worldScale();
    }
    render();
  }
  function world() {
    manual = true;
    x = 0;
    y = -145;
    scale = worldScale();
    render();
  }
  function locate() {
    if (!selected) return;
    if (network) {
      world();
      manual = false;
      return;
    }
    manual = false;
    const item = data[selected];
    [x, y] = item.point;
    const extent = Math.max(110, Math.sqrt(item.size || 100) * 10);
    scale = Math.min(width / (4 * extent), height / (3 * extent));
    render();
  }
  function zoom(factor, px = width / 2, py = height / 2) {
    manual = true;
    const next = Math.max(worldScale(), Math.min(14, scale * factor));
    x += (px - width / 2) * (1 / scale - 1 / next);
    y += (py - height / 2) * (1 / scale - 1 / next);
    scale = next;
    schedule();
  }
  $("world").onclick = world;
  $("plus").onclick = () => zoom(1.5);
  $("minus").onclick = () => zoom(1 / 1.5);
  drawing.addEventListener(
    "wheel",
    (e) => {
      e.preventDefault();
      const r = drawing.getBoundingClientRect();
      zoom(Math.exp(-Math.sign(e.deltaY) * 0.18), e.clientX - r.left, e.clientY - r.top);
    },
    { passive: false },
  );
  map.onkeydown = (e) => {
    if (e.target !== map) return;
    switch (e.key) {
      case "ArrowLeft":
        x -= 70 / scale;
        break;
      case "ArrowRight":
        x += 70 / scale;
        break;
      case "ArrowUp":
        y -= 70 / scale;
        break;
      case "ArrowDown":
        y += 70 / scale;
        break;
      case "+":
      case "=":
        zoom(1.5);
        break;
      case "-":
        zoom(1 / 1.5);
        break;
      default:
        return;
    }
    manual = true;
    e.preventDefault();
    schedule();
  };
  const pointers = new Map();
  let pressed;
  const distance = () => {
    const [a, b] = pointers.values();
    return Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
  };
  const tip = $("tip");
  drawing.onpointerdown = (e) => {
    drawing.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, e);
    pressed = pointers.size === 1 ? e : null;
    tip.hidden = true;
  };
  drawing.onpointermove = (e) => {
    const old = pointers.get(e.pointerId);
    const rect = drawing.getBoundingClientRect();
    if (!old) {
      const name = e.target.dataset.name;
      tip.hidden = !name || e.pointerType !== "mouse";
      if (!tip.hidden) {
        tip.textContent = byGovernment ? name + " · " + forms[governmentFor(name)[0]][0] : name;
        tip.style.left = Math.min(width - tip.offsetWidth - 4, e.clientX - rect.left + 15) + "px";
        tip.style.top = Math.max(0, e.clientY - rect.top - tip.offsetHeight - 12) + "px";
      }
      return;
    }
    if (pressed && Math.hypot(e.clientX - pressed.clientX, e.clientY - pressed.clientY) < 5) return;
    pressed = null;
    manual = true;
    const before = pointers.size === 2 && distance();
    pointers.set(e.pointerId, e);
    if (before) {
      const [a, b] = pointers.values();
      zoom(
        distance() / before,
        (a.clientX + b.clientX) / 2 - rect.left,
        (a.clientY + b.clientY) / 2 - rect.top,
      );
    } else {
      x -= (e.clientX - old.clientX) / scale;
      y -= (e.clientY - old.clientY) / scale;
      schedule();
    }
  };
  drawing.onpointerleave = () => (tip.hidden = true);
  drawing.onpointerup = (e) => {
    const name = pressed?.target.dataset.name;
    pointers.delete(e.pointerId);
    pressed = null;
    if (name && data[name]) {
      tip.hidden = true;
      selectEntity(name);
      // Opening the panel may reduce the available map width or height.
      const [a, b] = data[name].point;
      if (Math.abs(a - x) * scale > width / 2 - 20 || Math.abs(b - y) * scale > height / 2 - 20) {
        x = a;
        y = b;
        render();
      }
    }
  };
  drawing.onpointercancel = (e) => {
    pointers.delete(e.pointerId);
    pressed = null;
  };
  new ResizeObserver(schedule).observe(map);
  return {
    load,
    highlight,
    locate,
    world,
    color,
    onDate,
    reset: () => {
      manual = false;
    },
  };
})();
