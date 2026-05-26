/**
 * Home.jsx — Main application page.
 * Holds all global state and wires together all components.
 * Layout: Left panel (form + controls) | Right panel (live preview)
 */
import { useState, useCallback, useRef } from 'react'
import ProductForm from '../components/ProductForm'
import TemplateSelector from '../components/TemplateSelector'
import CataloguePreview from '../components/CataloguePreview'
import DownloadButton from '../components/DownloadButton'
import { previewCatalogue } from '../services/api'

const SAMPLE_PRODUCTS = [
  {
    id: crypto.randomUUID(),
    name: 'ProSound X1 Headphones',
    price: 249.99,
    description: '',
    image_url: '',
    currency: 'USD',
    specifications: [
      { key: 'Driver Size', value: '40mm' },
      { key: 'Frequency', value: '20Hz - 20kHz' },
      { key: 'Battery', value: '30 hours' },
      { key: 'Connectivity', value: 'Bluetooth 5.2' },
    ],
  },
  {
    id: crypto.randomUUID(),
    name: 'Luna Smart Watch',
    price: 399.00,
    description: '',
    image_url: '',
    currency: 'USD',
    specifications: [
      { key: 'Display', value: '1.4" AMOLED' },
      { key: 'Battery', value: '7 days' },
      { key: 'Water Resistance', value: 'IP68' },
      { key: 'GPS', value: 'Built-in' },
    ],
  },
]

function Section({ title, children, icon }) {
  return (
    <section style={{ marginBottom: 28 }}>
      <h2 style={{
        fontSize: '0.8rem',
        fontWeight: 700,
        textTransform: 'uppercase',
        letterSpacing: '1.2px',
        color: 'var(--text-muted)',
        marginBottom: 12,
        display: 'flex',
        alignItems: 'center',
        gap: 6,
      }}>
        <span>{icon}</span> {title}
      </h2>
      {children}
    </section>
  )
}

export default function Home() {
  const [products, setProducts] = useState(SAMPLE_PRODUCTS)
  const [template, setTemplate] = useState('modern')
  const [catalogueTitle, setCatalogueTitle] = useState('My Product Catalogue')
  const [accentColor, setAccentColor] = useState('#6c63ff')
  const [previewHtml, setPreviewHtml] = useState('')
  const [isPreviewing, setIsPreviewing] = useState(false)
  const [previewError, setPreviewError] = useState(null)

  // Debounce timer ref
  const debounceRef = useRef(null)

  const triggerPreview = useCallback(async (prods, tmpl, title, accent) => {
    // Validate — need at least one product with a name and price
    const valid = prods.filter(p => p.name && p.price)
    if (valid.length === 0) return

    setIsPreviewing(true)
    setPreviewError(null)

    try {
      const payload = buildPayload(valid, tmpl, title, accent)
      const result = await previewCatalogue(payload)
      setPreviewHtml(result.html)

      // Cache enriched image URLs back into products so they persist across template switches
      if (result.enriched_images && result.enriched_images.length > 0) {
        setProducts(prev => {
          const updated = [...prev]
          for (const enriched of result.enriched_images) {
            const idx = updated.findIndex(p => p.name === enriched.name)
            if (idx !== -1 && !updated[idx].image_url && enriched.image_url) {
              updated[idx] = { ...updated[idx], image_url: enriched.image_url }
            }
          }
          return updated
        })
      }
    } catch (err) {
      console.error('Preview error:', err)
      setPreviewError(err.response?.data?.detail || err.message)
    } finally {
      setIsPreviewing(false)
    }
  }, [])

  const schedulePreview = useCallback((prods, tmpl, title, accent) => {
    if (debounceRef.current) clearTimeout(debounceRef.current)
    debounceRef.current = setTimeout(() => {
      triggerPreview(prods, tmpl, title, accent)
    }, 800)
  }, [triggerPreview])

  const handleProductsChange = (updated) => {
    setProducts(updated)
    schedulePreview(updated, template, catalogueTitle, accentColor)
  }

  const handleTemplateChange = (t) => {
    setTemplate(t)
    schedulePreview(products, t, catalogueTitle, accentColor)
  }

  const handleTitleChange = (e) => {
    setCatalogueTitle(e.target.value)
    schedulePreview(products, template, e.target.value, accentColor)
  }

  const handleAccentChange = (e) => {
    setAccentColor(e.target.value)
    schedulePreview(products, template, catalogueTitle, e.target.value)
  }

  const validProducts = products.filter(p => p.name && p.price)

  const downloadPayload = buildPayload(validProducts, template, catalogueTitle, accentColor)

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      {/* ── Top bar ──────────────────────────────────────────────────── */}
      <header style={{
        background: 'rgba(11, 11, 17, 0.85)',
        borderBottom: '1px solid var(--border)',
        padding: '16px 32px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        position: 'sticky', top: 0, zIndex: 100,
        backdropFilter: 'blur(20px)',
        WebkitBackdropFilter: 'blur(20px)',
      }}>
        <div className="flex items-center gap-4">
          <div style={{
            width: 40, height: 40, borderRadius: 12,
            background: 'linear-gradient(135deg, var(--accent), var(--accent-light))',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontSize: '1.2rem',
            boxShadow: 'var(--shadow-glow)'
          }}>📚</div>
          <div>
            <div style={{ fontWeight: 800, fontSize: '1.1rem', letterSpacing: '-0.3px' }}>
              Catalogue Engine
            </div>
            <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: 1 }}>
              AI-Powered Product Catalogues
            </div>
          </div>
        </div>
        <div className="flex items-center gap-3">
          <span className="chip chip-accent">✨ AI Descriptions</span>
          <span className="chip">Pollinations Images</span>
          <span className="chip">PDF Export</span>
        </div>
      </header>

      {/* ── Main layout ──────────────────────────────────────────────── */}
      <main style={{ flex: 1, display: 'grid', gridTemplateColumns: '420px 1fr', gap: 0 }}>
        {/* ─ Left panel: Controls ─────────────────────────────────── */}
        <aside style={{
          background: 'rgba(16, 16, 24, 0.3)',
          borderRight: '1px solid var(--border)',
          padding: '32px 28px',
          overflowY: 'auto',
          height: 'calc(100vh - 73px)',
          position: 'sticky',
          top: 73,
        }}>
          {/* Catalogue Settings */}
          <Section title="Catalogue Settings" icon="⚙️">
            <div className="flex flex-col gap-3">
              <div>
                <label className="field-label">Catalogue Title</label>
                <input className="input" value={catalogueTitle} onChange={handleTitleChange}
                  placeholder="My Product Catalogue" />
              </div>
              <div>
                <label className="field-label">Accent Color</label>
                <div className="flex gap-2 items-center">
                  <input type="color" value={accentColor} onChange={handleAccentChange}
                    style={{ width: 42, height: 36, borderRadius: 8, border: '1px solid var(--border)',
                             background: 'none', cursor: 'pointer', padding: 2 }} />
                  <input className="input" value={accentColor} onChange={handleAccentChange}
                    style={{ flex: 1 }} placeholder="#6c63ff" />
                </div>
              </div>
            </div>
          </Section>

          {/* Template */}
          <Section title="Template" icon="🎨">
            <TemplateSelector selected={template} onChange={handleTemplateChange} />
          </Section>

          {/* Products */}
          <Section title={`Products (${validProducts.length} valid)`} icon="📦">
            <ProductForm products={products} onChange={handleProductsChange} />
          </Section>

          {/* Download */}
          <Section title="Export" icon="📥">
            <DownloadButton
              payload={downloadPayload}
              disabled={validProducts.length === 0}
            />
            {previewError && (
              <div style={{
                marginTop: 8,
                background: 'rgba(239,68,68,0.1)',
                border: '1px solid rgba(239,68,68,0.25)',
                borderRadius: 8,
                padding: '8px 12px',
                color: '#f87171',
                fontSize: '0.78rem',
              }}>
                Preview error: {previewError}
              </div>
            )}
          </Section>
        </aside>

        {/* ─ Right panel: Preview ──────────────────────────────────── */}
        <div style={{ padding: 28, overflowY: 'auto', background: 'var(--bg)' }}>
          <div className="flex justify-between items-center mb-4">
            <h2 style={{ fontSize: '1rem', fontWeight: 700 }}>Live Preview</h2>
            <button
              className="btn-secondary text-sm"
              onClick={() => triggerPreview(validProducts, template, catalogueTitle, accentColor)}
              disabled={validProducts.length === 0 || isPreviewing}
            >
              {isPreviewing ? <><span className="spinner" style={{ width: 13, height: 13 }} /> Updating</> : '↻ Refresh'}
            </button>
          </div>
          <CataloguePreview html={previewHtml} isLoading={isPreviewing} />
        </div>
      </main>
    </div>
  )
}

/* ─── Helper ───────────────────────────────────────────────────────────── */
function buildPayload(products, template, catalogueTitle, accentColor) {
  return {
    catalogue_title: catalogueTitle,
    template,
    accent_color: accentColor,
    products: products.map(p => ({
      name: p.name,
      price: parseFloat(p.price),
      description: p.description || undefined,
      image_url: p.image_url || undefined,
      currency: p.currency,
      specifications: p.specifications.filter(s => s.key && s.value),
    })),
  }
}
