// Direct, encrypted connections (WebRTC) between everyone in the meeting.
// Each connection has four fixed places: 0 voice, 1 camera, 2 shared screen, 3 sound of the shared screen.
const KINDS = ['audio', 'video', 'video', 'audio'];
export class Peers {
  constructor({ ice, send, onmedia, onstate, plan }) { Object.assign(this, { ice, send, onmedia, onstate, plan }); this.map = new Map(); this.mine = [null, null, null, null]; this.t = setInterval(() => this.watch(), 2500); }
  add(id, first) {
    if (this.map.has(id)) return this.map.get(id); const pc = new RTCPeerConnection({ iceServers: this.ice, bundlePolicy: 'max-bundle' }), p = { id, pc, first, wait: [], state: 'new', tries: 0, streams: [], q: 3, chain: Promise.resolve() }; this.map.set(id, p);
    pc.onicecandidate = (e) => e.candidate && this.send(id, { c: e.candidate.toJSON() });
    pc.onconnectionstatechange = () => { if (this.map.get(id) !== p) return; p.state = pc.connectionState; if (p.state === 'connected') { p.tries = 0; this.tune(); } if (p.state === 'failed') this.again(p); this.onstate(id, p); };
    pc.ontrack = (e) => { const k = pc.getTransceivers().indexOf(e.transceiver); if (k < 0) return; p.streams[k] = new MediaStream([e.track]); this.onmedia(id, k, p.streams[k]); };
    if (first) { KINDS.forEach((kind, k) => pc.addTransceiver(this.mine[k] || kind, { direction: 'sendrecv' })); this.offer(p); } return p;
  }
  async offer(p, restart) { try { await p.pc.setLocalDescription(await p.pc.createOffer({ iceRestart: !!restart })); this.send(p.id, { s: p.pc.localDescription }); } catch (e) { console.warn('offer', e); } }
  again(p) { if (p.tries++ > 5) return; setTimeout(() => { if (this.map.get(p.id) !== p || p.pc.connectionState === 'connected') return; if (p.first) this.offer(p, true); else this.send(p.id, { r: 1 }); }, 400 * p.tries); }
  signal(id, d) { const p = this.map.get(id) || (d.s?.type === 'offer' ? this.add(id, false) : null); if (!p) return; p.chain = p.chain.then(() => this.take(p, d)).catch((e) => console.warn('signal', e)); }
  async take(p, d) {
    const { pc } = p; if (d.r) return p.first && this.offer(p, true); if (d.c) { if (!pc.remoteDescription) return void p.wait.push(d.c); return pc.addIceCandidate(d.c).catch(() => {}); } if (!d.s) return;
    await pc.setRemoteDescription(d.s); for (const c of p.wait.splice(0)) await pc.addIceCandidate(c).catch(() => {});
    if (d.s.type === 'offer') { const T = pc.getTransceivers(); for (let k = 0; k < 4 && T[k]; k++) { T[k].direction = 'sendrecv'; if (T[k].sender.track !== this.mine[k]) await T[k].sender.replaceTrack(this.mine[k]); } await pc.setLocalDescription(await pc.createAnswer()); this.send(p.id, { s: pc.localDescription }); }
    this.tune();
  }
  /** Puts a new track, or nothing, in one of the four places for everyone. */
  put(k, track) { this.mine[k] = track || null; for (const p of this.map.values()) p.pc.getTransceivers()[k]?.sender.replaceTrack(track || null).catch((e) => console.warn('track', e)); this.tune(); }
  /** Shares the connection fairly: the more people, the less each picture may use. */
  tune() {
    const n = this.map.size, w = this.plan(n); for (const p of this.map.values()) p.pc.getTransceivers().forEach((t, k) => { const s = t.sender; if (!s.track) return; const q = s.getParameters(); if (!q.encodings?.length) return; const e = q.encodings[0], v = [w.audio, w.cam, w.screen, 128000][k]; e.maxBitrate = v; if (k === 1) { const h = s.track.getSettings().height || 720; e.scaleResolutionDownBy = Math.max(1, h / w.height); e.maxFramerate = w.fps; } if (k === 2) e.maxFramerate = 15; if (k === 0) e.networkPriority = e.priority = 'high'; s.setParameters(q).catch(() => {}); });
  }
  /** Who is speaking: loudness of each voice. */
  voices() { const o = {}; for (const p of this.map.values()) { const s = p.pc.getTransceivers()[0]?.receiver.getSynchronizationSources?.()[0]; o[p.id] = s && Math.min(Math.abs(performance.now() - s.timestamp), Math.abs(performance.timeOrigin + performance.now() - s.timestamp)) < 900 ? s.audioLevel ?? 0 : 0; } return o; }
  async watch() { for (const p of this.map.values()) { if (p.state !== 'connected') continue; try { let lost = 0, got = 0, rtt = 0; (await p.pc.getStats()).forEach((r) => { if (r.type === 'inbound-rtp') { lost += r.packetsLost || 0; got += r.packetsReceived || 0; } if (r.type === 'candidate-pair' && r.nominated) rtt = r.currentRoundTripTime || rtt; }); const dl = lost - (p.lost || 0), dg = got - (p.got || 0); p.lost = lost; p.got = got; const loss = dg + dl > 20 ? dl / (dg + dl) : 0, q = loss > 0.08 || rtt > 0.6 ? 1 : loss > 0.03 || rtt > 0.3 ? 2 : 3; if (q !== p.q) { p.q = q; this.onstate(p.id, p); } } catch {} } }
  remove(id) { const p = this.map.get(id); if (!p) return; this.map.delete(id); p.pc.onconnectionstatechange = null; p.pc.close(); this.tune(); }
  close() { clearInterval(this.t); for (const id of [...this.map.keys()]) this.remove(id); }
}
