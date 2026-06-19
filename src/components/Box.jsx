export function Box({ children }) {
  return (
    <div style={{
      margin: '1.5rem 0',
      padding: '1rem',
      background: '#2a2a2a',
      borderLeft: '4px solid #5cb3ff',
      borderRadius: '4px'
    }}>
      {children}
    </div>
  );
}
