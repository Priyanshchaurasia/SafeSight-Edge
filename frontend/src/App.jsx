import { useState } from 'react';
import StreamView from './components/StreamView';
import StatusPanel from './components/StatusPanel';

export default function App() {
  const [status, setStatus] = useState({ state: 'CLEAR', persons: 0, ppe: 0, infer_ms: 0, fps: 0, connected: false });

  const banner = status.state === 'RED';

  return (
    <div style={{ minHeight: '100vh', background: '#1C2733', color: '#fff', fontFamily: 'Arial', padding: 24 }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 14, marginBottom: 16 }}>
        <div style={{ width: 40, height: 40, borderRadius: 20, background: '#F59E0B', color: '#1C2733', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 'bold', fontSize: 22 }}>S</div>
        <div>
          <div style={{ fontSize: 24, fontWeight: 'bold' }}>SafeSight Edge</div>
          <div style={{ fontSize: 13, color: '#9AA7B3' }}>Operator View • Demo unit (laptop standing in for edge module)</div>
        </div>
        <div style={{ marginLeft: 'auto', display: 'flex', gap: 10 }}>
          <Chip text={status.connected ? 'EDGE: RUNNING' : 'EDGE: CONNECTING…'} color={status.connected ? '#6EE7B7' : '#F59E0B'} />
          <Chip text="NETWORK: OFFLINE MODE" color="#F59E0B" />
          <Chip text={`${status.fps} FPS`} color="#fff" />
          <Chip text={`INFERENCE ${status.infer_ms} ms`} color="#fff" />
        </div>
      </div>

      {banner && (
        <div style={{ background: '#C8281E', borderRadius: 10, padding: '14px 20px', fontSize: 20, fontWeight: 'bold', marginBottom: 14 }}>
          ⚠ RED ZONE INTRUSION — ALARM ACTIVE • MACHINE STOP SIGNAL ISSUED
        </div>
      )}

      <div style={{ display: 'flex', gap: 20, alignItems: 'flex-start', flexWrap: 'wrap' }}>
        <StreamView onStatus={setStatus} />
        <StatusPanel {...status} />
      </div>
    </div>
  );
}

function Chip({ text, color }) {
  return (
    <span style={{ background: '#263341', color, borderRadius: 16, padding: '7px 14px', fontSize: 13, fontWeight: 'bold' }}>
      {text}
    </span>
  );
}
