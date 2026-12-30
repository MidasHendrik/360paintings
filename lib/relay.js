import { randomInt } from 'node:crypto';
// Passes messages between one screen (host) and the phones in its room. Rooms live in memory only; nothing is stored.
const rooms = new Map();
const L = 'BCDFGHJKLMNPRSTVWXZ';
const send = (ws, o) => { if (ws && ws.readyState === 1) ws.send(JSON.stringify(o)); };
const fresh = () => { for (;;) { let c = ''; for (let i = 0; i < 6; i++) c += L[randomInt(L.length)]; if (!rooms.has(c)) return c; } };
export function relay(wss) {
  wss.on('connection', ws => {
    let room = null, id = null, n = 0, t0 = Date.now(), tries = 0;
    ws.on('error', () => {});
    ws.on('message', raw => {
      if (Date.now() - t0 > 1000) { t0 = Date.now(); n = 0; }
      if (++n > 200 || raw.length > 16000) return ws.close(1008);
      let m; try { m = JSON.parse(raw); } catch { return; }
      if (!m || typeof m !== 'object') return;
      if (m.t === 'ping') return send(ws, { t: 'pong' });
      if (!room && m.t === 'host') {
        let c = typeof m.code === 'string' && /^[A-Z]{6}$/.test(m.code) ? m.code : null, old = c && rooms.get(c);
        const key = typeof m.key === 'string' && m.key.length > 15 ? m.key.slice(0, 64) : null;
        if (!key || rooms.size > 5000) return ws.close(1008);
        if (old && old.key !== key) { c = null; old = null; }
        c = c || fresh();
        room = old || { code: c, key, guests: new Map() }; clearTimeout(room.gone);
        if (room.host && room.host !== ws) room.host.close();
        room.host = ws; rooms.set(c, room); send(ws, { t: 'code', code: c });
        for (const g of room.guests.keys()) send(ws, { t: 'join', id: g });
        return;
      }
      if (!room && m.t === 'join') {
        const r = rooms.get(String(m.code || '').toUpperCase());
        if (!r || !r.host) { if (++tries > 40) ws.close(1008); return send(ws, { t: 'none' }); }
        if (typeof m.id !== 'string' || !/^\w{6,32}$/.test(m.id) || (r.guests.size > 7 && !r.guests.has(m.id))) return ws.close(1008);
        room = r; id = m.id; const o = r.guests.get(id); r.guests.set(id, ws); if (o && o !== ws) o.close();
        send(ws, { t: 'ok' }); return send(r.host, { t: 'join', id });
      }
      if (room && m.t === 'm') { if (id) send(room.host, { t: 'm', id, d: m.d }); else send(room.guests.get(m.id), { t: 'm', d: m.d }); }
    });
    ws.on('close', () => {
      if (!room) return;
      if (id) { if (room.guests.get(id) === ws) { room.guests.delete(id); send(room.host, { t: 'left', id }); } }
      else if (room.host === ws) { room.host = null; const r = room; r.gone = setTimeout(() => { if (!r.host && rooms.get(r.code) === r) { rooms.delete(r.code); for (const g of r.guests.values()) g.close(); } }, 20000); }
    });
  });
}
