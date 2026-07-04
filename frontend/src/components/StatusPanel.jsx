export default function StatusPanel({ state, persons, ppe, infer_ms, fps, connected }) {
  const zoneColor = state === 'RED' ? '#E25C46' : state === 'YELLOW' ? '#F5B01E' : '#6EE7B7';
  return (
    <div style={{ flex: '0 0 280px', background: '#263341', borderRadius: 12, padding: 20 }}>
      <div style={{ fontSize: 17, fontWeight: 'bold', marginBottom: 14 }}>System status</div>
      <Row label="Zone status">
        <span style={{ background: zoneColor, color: '#1C2733', fontWeight: 'bold', borderRadius: 12, padding: '4px 12px' }}>
          {state}
        </span>
      </Row>
      <Row label="Persons detected">{persons}</Row>
      <Row label="PPE violations">
        <span style={{ color: ppe > 0 ? '#FF8C00' : '#6EE7B7', fontWeight: 'bold' }}>{ppe}</span>
      </Row>
      <Row label="Inference">{infer_ms} ms / frame</Row>
      <Row label="Pipeline">{fps} FPS</Row>
      <Row label="Edge backend">{connected ? 'Running (local)' : 'Disconnected'}</Row>
      <Row label="Cloud dependency">None — offline mode</Row>
      <div style={{ marginTop: 16, fontSize: 12, color: '#9AA7B3', lineHeight: 1.5 }}>
        Model: YOLOv8n fine-tuned on 10 construction-safety classes (Person, PPE, machinery) • Events + snapshots logged locally to events.csv
      </div>
    </div>
  );
}

function Row({ label, children }) {
  return (
    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '8px 0', borderBottom: '1px solid #31404F', fontSize: 14 }}>
      <span style={{ color: '#9AA7B3' }}>{label}</span>
      <span style={{ fontWeight: 'bold' }}>{children}</span>
    </div>
  );
}
