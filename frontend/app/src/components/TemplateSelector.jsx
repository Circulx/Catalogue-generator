/**
 * TemplateSelector.jsx
 * Visual template picker with preview thumbnails.
 */

const TEMPLATES = [
  {
    id: 'modern',
    name: 'Modern Grid',
    description: 'Card-based layout with vibrant accents',
    icon: '⚡',
    colors: ['#6c63ff', '#8b83ff', '#f0f2f5'],
  },
  {
    id: 'minimal',
    name: 'Minimal List',
    description: 'Clean, text-focused editorial style',
    icon: '📋',
    colors: ['#2c2c2c', '#555', '#fff'],
  },
  {
    id: 'premium',
    name: 'Premium Luxury',
    description: 'Dark gold-accented luxury aesthetic',
    icon: '👑',
    colors: ['#0a0a1a', '#16213e', '#c9a84c'],
  },
  {
    id: 'geometric',
    name: 'Geometric Brochure',
    description: 'Block-colored layout perfect for design & interior',
    icon: '📐',
    colors: ['#fff', '#f0f0f0', '#FFC107'],
  },
]

function MiniSwatch({ colors }) {
  return (
    <div className="flex gap-1 mt-2">
      {colors.map((c, i) => (
        <div
          key={i}
          style={{
            width: 20,
            height: 20,
            borderRadius: 4,
            background: c,
            border: '1px solid rgba(255,255,255,0.1)',
          }}
        />
      ))}
    </div>
  )
}

export default function TemplateSelector({ selected, onChange }) {
  return (
    <div className="flex flex-col gap-3">
      {TEMPLATES.map(t => {
        const isActive = selected === t.id
        return (
          <button
            key={t.id}
            onClick={() => onChange(t.id)}
            style={{
              background: isActive
                ? 'rgba(108,99,255,0.18)'
                : 'rgba(255,255,255,0.03)',
              border: `1px solid ${isActive ? 'var(--accent)' : 'var(--border)'}`,
              borderRadius: 12,
              padding: '14px 16px',
              cursor: 'pointer',
              textAlign: 'left',
              transition: 'all 0.2s ease',
              color: 'var(--text)',
              transform: isActive ? 'scale(1.01)' : 'scale(1)',
            }}
          >
            <div className="flex items-center gap-3">
              <span style={{ fontSize: '1.5rem' }}>{t.icon}</span>
              <div className="flex-1">
                <div className="font-semibold text-sm">{t.name}</div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: 2 }}>
                  {t.description}
                </div>
                <MiniSwatch colors={t.colors} />
              </div>
              {isActive && (
                <div
                  style={{
                    width: 20,
                    height: 20,
                    borderRadius: '50%',
                    background: 'var(--accent)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontSize: '0.7rem',
                    color: '#fff',
                    fontWeight: 700,
                    flexShrink: 0,
                  }}
                >
                  ✓
                </div>
              )}
            </div>
          </button>
        )
      })}
    </div>
  )
}
