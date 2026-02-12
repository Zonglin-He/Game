const fs = require('fs');
const path = require('path');
const zlib = require('zlib');

function clamp(v, min, max) { return Math.max(min, Math.min(max, v)); }

function makeCanvas(w, h) {
  return {
    w, h,
    data: new Uint8Array(w * h * 4),
  };
}

function blendPixel(cv, x, y, r, g, b, a = 255) {
  if (x < 0 || y < 0 || x >= cv.w || y >= cv.h) return;
  const i = (y * cv.w + x) * 4;
  const sa = a / 255;
  const da = cv.data[i + 3] / 255;
  const oa = sa + da * (1 - sa);
  if (oa <= 0) return;
  cv.data[i] = Math.round((r * sa + cv.data[i] * da * (1 - sa)) / oa);
  cv.data[i + 1] = Math.round((g * sa + cv.data[i + 1] * da * (1 - sa)) / oa);
  cv.data[i + 2] = Math.round((b * sa + cv.data[i + 2] * da * (1 - sa)) / oa);
  cv.data[i + 3] = Math.round(oa * 255);
}

function fill(cv, r, g, b, a = 255) {
  for (let y = 0; y < cv.h; y++) {
    for (let x = 0; x < cv.w; x++) {
      const i = (y * cv.w + x) * 4;
      cv.data[i] = r;
      cv.data[i + 1] = g;
      cv.data[i + 2] = b;
      cv.data[i + 3] = a;
    }
  }
}

function gradientVertical(cv, top, bottom) {
  for (let y = 0; y < cv.h; y++) {
    const t = y / (cv.h - 1);
    const r = Math.round(top[0] * (1 - t) + bottom[0] * t);
    const g = Math.round(top[1] * (1 - t) + bottom[1] * t);
    const b = Math.round(top[2] * (1 - t) + bottom[2] * t);
    for (let x = 0; x < cv.w; x++) {
      const i = (y * cv.w + x) * 4;
      cv.data[i] = r;
      cv.data[i + 1] = g;
      cv.data[i + 2] = b;
      cv.data[i + 3] = 255;
    }
  }
}

function drawCircle(cv, cx, cy, rad, color, alpha = 255) {
  const [r, g, b] = color;
  const minX = Math.floor(cx - rad), maxX = Math.ceil(cx + rad);
  const minY = Math.floor(cy - rad), maxY = Math.ceil(cy + rad);
  const rr = rad * rad;
  for (let y = minY; y <= maxY; y++) {
    for (let x = minX; x <= maxX; x++) {
      const dx = x - cx, dy = y - cy;
      if (dx * dx + dy * dy <= rr) blendPixel(cv, x, y, r, g, b, alpha);
    }
  }
}

function drawEllipse(cv, cx, cy, rx, ry, color, alpha = 255) {
  const [r, g, b] = color;
  const minX = Math.floor(cx - rx), maxX = Math.ceil(cx + rx);
  const minY = Math.floor(cy - ry), maxY = Math.ceil(cy + ry);
  for (let y = minY; y <= maxY; y++) {
    for (let x = minX; x <= maxX; x++) {
      const dx = (x - cx) / rx;
      const dy = (y - cy) / ry;
      if (dx * dx + dy * dy <= 1) blendPixel(cv, x, y, r, g, b, alpha);
    }
  }
}

function drawRect(cv, x, y, w, h, color, alpha = 255) {
  const [r, g, b] = color;
  const x0 = clamp(Math.floor(x), 0, cv.w - 1);
  const y0 = clamp(Math.floor(y), 0, cv.h - 1);
  const x1 = clamp(Math.floor(x + w), 0, cv.w);
  const y1 = clamp(Math.floor(y + h), 0, cv.h);
  for (let yy = y0; yy < y1; yy++) {
    for (let xx = x0; xx < x1; xx++) {
      blendPixel(cv, xx, yy, r, g, b, alpha);
    }
  }
}

function drawLine(cv, x0, y0, x1, y1, color, width = 1, alpha = 255) {
  const dx = x1 - x0, dy = y1 - y0;
  const steps = Math.max(Math.abs(dx), Math.abs(dy));
  if (steps === 0) return;
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const x = Math.round(x0 + dx * t);
    const y = Math.round(y0 + dy * t);
    drawCircle(cv, x, y, width / 2, color, alpha);
  }
}

function softNoise(cv, amount = 10, seed = 1) {
  let s = seed >>> 0;
  function rand() {
    s ^= s << 13; s ^= s >>> 17; s ^= s << 5;
    return ((s >>> 0) % 100000) / 100000;
  }
  for (let y = 0; y < cv.h; y++) {
    for (let x = 0; x < cv.w; x++) {
      const i = (y * cv.w + x) * 4;
      const n = (rand() - 0.5) * amount;
      cv.data[i] = clamp(cv.data[i] + n, 0, 255);
      cv.data[i + 1] = clamp(cv.data[i + 1] + n, 0, 255);
      cv.data[i + 2] = clamp(cv.data[i + 2] + n, 0, 255);
    }
  }
}

function drawAnimeFaceBase(cv, cfg) {
  const cx = cv.w * 0.5;
  const cy = cv.h * 0.48;

  drawEllipse(cv, cx, cy - 120, 230, 290, cfg.skin, 255);

  drawEllipse(cv, cx - 95, cy - 170, 40, 26, [255, 255, 255], 255);
  drawEllipse(cv, cx + 95, cy - 170, 40, 26, [255, 255, 255], 255);
  drawCircle(cv, cx - 95, cy - 170, 14, cfg.eye, 255);
  drawCircle(cv, cx + 95, cy - 170, 14, cfg.eye, 255);
  drawCircle(cv, cx - 90, cy - 176, 4, [255, 255, 255], 220);
  drawCircle(cv, cx + 100, cy - 176, 4, [255, 255, 255], 220);

  drawLine(cv, cx - 60, cy - 228, cx - 130, cy - 210, cfg.hairDeep, 10, 210);
  drawLine(cv, cx + 60, cy - 228, cx + 130, cy - 210, cfg.hairDeep, 10, 210);

  drawEllipse(cv, cx, cy - 130, 22, 15, cfg.skinDeep, 120);
  drawLine(cv, cx - 40, cy - 75, cx + 40, cy - 75, cfg.lip, 5, 200);

  drawEllipse(cv, cx - 150, cy - 85, 28, 16, cfg.blush, 90);
  drawEllipse(cv, cx + 150, cy - 85, 28, 16, cfg.blush, 90);

  drawRect(cv, cx - 230, cy + 110, 460, 350, cfg.uniform, 255);
  drawRect(cv, cx - 230, cy + 110, 460, 70, cfg.uniformLight, 220);
  drawRect(cv, cx - 20, cy + 110, 40, 220, [242, 242, 242], 230);
}

function drawHairMa(cv, predator = false) {
  const cx = cv.w * 0.5;
  const cy = cv.h * 0.48;
  const base = predator ? [86, 30, 42] : [137, 74, 90];
  const deep = predator ? [58, 18, 28] : [92, 45, 61];
  drawEllipse(cv, cx, cy - 280, 290, 230, base, 255);
  drawEllipse(cv, cx - 210, cy - 120, 115, 230, base, 255);
  drawEllipse(cv, cx + 210, cy - 120, 115, 230, base, 255);
  drawEllipse(cv, cx, cy - 300, 120, 70, [255, 186, 199], 180);

  for (let i = -5; i <= 5; i++) {
    drawLine(cv, cx + i * 35, cy - 350, cx + i * 25, cy - 40, deep, 14, 220);
  }

  drawCircle(cv, cx - 250, cy - 290, 35, [255, 210, 170], 235);
  drawCircle(cv, cx + 250, cy - 290, 35, [255, 210, 170], 235);
}

function drawHairAri(cv, observer = false) {
  const cx = cv.w * 0.5;
  const cy = cv.h * 0.48;
  const base = observer ? [80, 104, 168] : [94, 122, 190];
  const deep = observer ? [51, 68, 123] : [66, 86, 148];

  drawEllipse(cv, cx, cy - 270, 300, 240, base, 255);
  drawRect(cv, cx - 300, cy - 270, 600, 500, base, 255);
  drawEllipse(cv, cx - 280, cy + 240, 140, 220, deep, 255);
  drawEllipse(cv, cx + 280, cy + 240, 140, 220, deep, 255);

  for (let i = -6; i <= 6; i++) {
    drawLine(cv, cx + i * 34, cy - 365, cx + i * 30, cy + 300, deep, 12, 220);
  }
}

function drawGlasses(cv) {
  const cx = cv.w * 0.5;
  const cy = cv.h * 0.48;
  drawEllipse(cv, cx - 95, cy - 170, 56, 36, [30, 36, 52], 80);
  drawEllipse(cv, cx + 95, cy - 170, 56, 36, [30, 36, 52], 80);
  drawLine(cv, cx - 38, cy - 170, cx + 38, cy - 170, [30, 36, 52], 6, 200);
  drawLine(cv, cx - 152, cy - 170, cx - 180, cy - 160, [30, 36, 52], 4, 180);
  drawLine(cv, cx + 152, cy - 170, cx + 180, cy - 160, [30, 36, 52], 4, 180);
}

function drawMeatMotif(cv) {
  for (let i = 0; i < 18; i++) {
    const x = 80 + i * 70;
    drawEllipse(cv, x, 120 + (i % 3) * 35, 24, 16, [156, 42, 58], 90);
    drawEllipse(cv, x + 6, 116 + (i % 3) * 35, 10, 6, [230, 185, 193], 110);
  }
}

function drawCodeRain(cv) {
  for (let x = 40; x < cv.w; x += 64) {
    for (let y = 40; y < cv.h; y += 72) {
      const c = (x + y) % 2 === 0 ? '0' : '1';
      // simple block glyph
      if (c === '1') drawRect(cv, x, y, 10, 26, [195, 220, 255], 70);
      else {
        drawRect(cv, x, y, 10, 3, [195, 220, 255], 65);
        drawRect(cv, x, y + 23, 10, 3, [195, 220, 255], 65);
        drawRect(cv, x, y, 3, 26, [195, 220, 255], 65);
        drawRect(cv, x + 7, y, 3, 26, [195, 220, 255], 65);
      }
    }
  }
}

function drawMa(predator = false) {
  const cv = makeCanvas(1024, 1536);
  gradientVertical(cv, predator ? [30, 4, 10] : [252, 218, 227], predator ? [70, 10, 22] : [250, 238, 244]);
  drawMeatMotif(cv);

  drawHairMa(cv, predator);
  drawAnimeFaceBase(cv, {
    skin: predator ? [255, 222, 210] : [255, 230, 219],
    skinDeep: [224, 162, 150],
    eye: predator ? [161, 24, 40] : [221, 62, 94],
    hairDeep: predator ? [45, 12, 22] : [74, 31, 46],
    lip: predator ? [156, 32, 50] : [200, 74, 98],
    blush: [255, 132, 156],
    uniform: predator ? [62, 20, 26] : [255, 98, 132],
    uniformLight: predator ? [88, 34, 42] : [255, 154, 178],
  });

  if (predator) {
    drawLine(cv, 300, 980, 750, 620, [200, 200, 205], 18, 210);
    drawLine(cv, 730, 640, 790, 560, [255, 228, 228], 10, 220);
  }

  softNoise(cv, predator ? 16 : 8, predator ? 55 : 33);
  return cv;
}

function drawAri(observer = false) {
  const cv = makeCanvas(1024, 1536);
  gradientVertical(cv, observer ? [10, 16, 38] : [215, 229, 255], observer ? [20, 29, 62] : [236, 243, 255]);
  drawCodeRain(cv);

  drawHairAri(cv, observer);
  drawAnimeFaceBase(cv, {
    skin: [246, 235, 229],
    skinDeep: [206, 175, 166],
    eye: observer ? [84, 122, 235] : [70, 110, 228],
    hairDeep: observer ? [36, 50, 100] : [47, 63, 120],
    lip: [154, 84, 126],
    blush: [178, 140, 186],
    uniform: observer ? [29, 42, 86] : [43, 58, 110],
    uniformLight: observer ? [46, 62, 124] : [60, 78, 146],
  });

  drawGlasses(cv);
  if (observer) {
    drawRect(cv, 675, 690, 240, 360, [30, 36, 62], 220);
    drawRect(cv, 690, 706, 210, 330, [86, 126, 255], 95);
    drawRect(cv, 708, 738, 174, 22, [210, 230, 255], 130);
    drawRect(cv, 708, 776, 150, 22, [210, 230, 255], 130);
    drawRect(cv, 708, 814, 168, 22, [210, 230, 255], 130);
  }

  softNoise(cv, observer ? 12 : 6, observer ? 99 : 77);
  return cv;
}

function crc32(buf) {
  let c = 0xffffffff;
  for (let i = 0; i < buf.length; i++) {
    c ^= buf[i];
    for (let k = 0; k < 8; k++) {
      c = (c >>> 1) ^ (0xedb88320 & -(c & 1));
    }
  }
  return (c ^ 0xffffffff) >>> 0;
}

function chunk(type, data) {
  const typeBuf = Buffer.from(type, 'ascii');
  const len = Buffer.alloc(4);
  len.writeUInt32BE(data.length, 0);
  const crcInput = Buffer.concat([typeBuf, data]);
  const crc = Buffer.alloc(4);
  crc.writeUInt32BE(crc32(crcInput), 0);
  return Buffer.concat([len, typeBuf, data, crc]);
}

function encodePNG(cv) {
  const header = Buffer.from([137,80,78,71,13,10,26,10]);
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(cv.w, 0);
  ihdr.writeUInt32BE(cv.h, 4);
  ihdr[8] = 8; // bit depth
  ihdr[9] = 6; // rgba
  ihdr[10] = 0;
  ihdr[11] = 0;
  ihdr[12] = 0;

  const stride = cv.w * 4;
  const raw = Buffer.alloc((stride + 1) * cv.h);
  for (let y = 0; y < cv.h; y++) {
    raw[y * (stride + 1)] = 0;
    const srcStart = y * stride;
    const dstStart = y * (stride + 1) + 1;
    Buffer.from(cv.data.buffer, cv.data.byteOffset + srcStart, stride).copy(raw, dstStart);
  }

  const idatData = zlib.deflateSync(raw, { level: 9 });

  return Buffer.concat([
    header,
    chunk('IHDR', ihdr),
    chunk('IDAT', idatData),
    chunk('IEND', Buffer.alloc(0)),
  ]);
}

function save(cv, outPath) {
  const png = encodePNG(cv);
  fs.writeFileSync(outPath, png);
  console.log('wrote', outPath);
}

const outDir = path.resolve(process.cwd(), 'picture');
if (!fs.existsSync(outDir)) fs.mkdirSync(outDir, { recursive: true });

save(drawMa(false), path.join(outDir, 'ma_chicken.png'));
save(drawMa(true), path.join(outDir, 'ma_chicken_predator.png'));
save(drawAri(false), path.join(outDir, 'arimura_chicken.png'));
save(drawAri(true), path.join(outDir, 'arimura_observer.png'));
