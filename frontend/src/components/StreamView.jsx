import { useEffect, useRef, useState } from 'react';

const WS_URL = 'ws://localhost:8765';

export default function StreamView({ onStatus }) {
  const imgRef = useRef();
  const audioCtx = useRef(null);
  const alarmTimer = useRef(null);
  const lastState = useRef('CLEAR');
  const [connected, setConnected] = useState(false);

  function beep(freq, dur) {
    try {
      if (!audioCtx.current) audioCtx.current = new (window.AudioContext || window.webkitAudioContext)();
      const ctx = audioCtx.current;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.frequency.value = freq;
      osc.type = 'square';
      gain.gain.value = 0.15;
      osc.connect(gain).connect(ctx.destination);
      osc.start();
      osc.stop(ctx.currentTime + dur);
    } catch (e) { /* audio needs one user click on the page first */ }
  }

  function setAlarm(state) {
    if (state === 'RED' && !alarmTimer.current) {
      beep(880, 0.25);
      alarmTimer.current = setInterval(() => beep(880, 0.25), 450);   // continuous alarm
    }
    if (state !== 'RED' && alarmTimer.current) {
      clearInterval(alarmTimer.current);
      alarmTimer.current = null;
    }
    if (state === 'YELLOW' && lastState.current === 'CLEAR') beep(520, 0.2); // single warning tone
    lastState.current = state;
  }

  useEffect(() => {
    let ws;
    let retry;
    function connect() {
      ws = new WebSocket(WS_URL);
      ws.onopen = () => setConnected(true);
      ws.onclose = () => { setConnected(false); retry = setTimeout(connect, 1500); };
      ws.onmessage = (ev) => {
        const msg = JSON.parse(ev.data);
        if (msg.type === 'frame') {
          if (imgRef.current) imgRef.current.src = 'data:image/jpeg;base64,' + msg.jpg;
          setAlarm(msg.state);
          onStatus({ state: msg.state, persons: msg.persons, ppe: msg.ppe, infer_ms: msg.infer_ms, fps: msg.fps, connected: true });
        }
      };
    }
    connect();
    return () => { clearTimeout(retry); if (ws) ws.close(); if (alarmTimer.current) clearInterval(alarmTimer.current); };
  }, []);

  return (
    <div style={{ flex: '1 1 640px', maxWidth: 960 }}>
      <img
        ref={imgRef}
        alt="SafeSight Edge camera stream"
        style={{ width: '100%', borderRadius: 12, background: '#000', minHeight: 360 }}
      />
      {!connected && (
        <div style={{ color: '#F59E0B', marginTop: 8, fontSize: 14 }}>
          Waiting for backend… run <code>python safesight_backend.py</code>
        </div>
      )}
      <div style={{ color: '#9AA7B3', fontSize: 12, marginTop: 6 }}>
        Click anywhere on the page once to enable alarm audio (browser autoplay policy).
      </div>
    </div>
  );
}
