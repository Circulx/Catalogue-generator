/**
 * ProductForm.jsx
 * Dynamic form for adding/removing products with specs management.
 * Supports image URL input and key-value specification pairs.
 */
import { useState } from 'react'

const EMPTY_PRODUCT = () => ({
  id: crypto.randomUUID(),
  name: '',
  price: '',
  description: '',
  image_url: '',
  currency: 'USD',
  specifications: [],
})

const CURRENCIES = ['USD', 'EUR', 'GBP', 'INR', 'JPY']

function SpecRow({ spec, onChange, onRemove }) {
  return (
    <div className="flex gap-2 items-center fade-in">
      <input
        className="input text-sm"
        placeholder="e.g. Color"
        value={spec.key}
        onChange={e => onChange({ ...spec, key: e.target.value })}
      />
      <input
        className="input text-sm"
        placeholder="e.g. Midnight Black"
        value={spec.value}
        onChange={e => onChange({ ...spec, value: e.target.value })}
      />
      <button className="btn-danger shrink-0" onClick={onRemove} title="Remove spec">✕</button>
    </div>
  )
}

function ProductCard({ product, index, onChange, onRemove }) {
  const updateField = (field, val) => onChange({ ...product, [field]: val })

  const addSpec = () =>
    onChange({ ...product, specifications: [...product.specifications, { key: '', value: '' }] })

  const updateSpec = (i, updated) => {
    const specs = [...product.specifications]
    specs[i] = updated
    onChange({ ...product, specifications: specs })
  }

  const removeSpec = (i) =>
    onChange({ ...product, specifications: product.specifications.filter((_, idx) => idx !== i) })

  const generateImage = () => {
    const seed = Math.floor(Math.random() * 10000)
    // Simplify prompt to avoid Pollinations 500 errors
    const prompt = `Product photo of ${product.name || 'item'}, studio lighting, ecommerce style`
    const url = `https://image.pollinations.ai/prompt/${encodeURIComponent(prompt)}?width=800&height=800&nologo=true&seed=${seed}`
    updateField('image_url', url)
  }

  return (
    <div className="glass p-6 fade-in" style={{ borderLeft: '4px solid var(--accent)' }}>
      {/* Header */}
      <div className="flex justify-between items-center mb-5">
        <div className="flex items-center gap-3">
          <span className="chip chip-accent">#{index + 1}</span>
          <span className="font-semibold" style={{ color: '#fff', letterSpacing: '0.5px' }}>
            {product.name || 'Untitled Product'}
          </span>
        </div>
        <button className="btn-danger" onClick={onRemove}>✕ Remove</button>
      </div>

      {/* Row 1: Name + Price + Currency */}
      <div className="grid grid-cols-1 gap-3 mb-3" style={{ gridTemplateColumns: '2fr 1fr 100px' }}>
        <div>
          <label className="field-label">Product Name *</label>
          <input className="input" placeholder="e.g. Wireless Headphones" value={product.name}
            onChange={e => updateField('name', e.target.value)} />
        </div>
        <div>
          <label className="field-label">Price *</label>
          <input className="input" type="number" min="0" step="0.01" placeholder="99.99"
            value={product.price} onChange={e => updateField('price', e.target.value)} />
        </div>
        <div>
          <label className="field-label">Currency</label>
          <select className="input"
            value={product.currency}
            onChange={e => updateField('currency', e.target.value)}
            style={{ cursor: 'pointer' }}>
            {CURRENCIES.map(c => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>
      </div>

      {/* Row 2: Description */}
      <div className="mb-3">
        <label className="field-label">
          Description
          <span style={{ color: 'var(--accent)', marginLeft: 6, fontSize: '0.7rem', textTransform: 'none' }}>
            ✨ AI-generated if empty
          </span>
        </label>
        <textarea className="input" rows={2} placeholder="Leave empty for AI to generate..."
          value={product.description} onChange={e => updateField('description', e.target.value)}
          style={{ resize: 'vertical' }} />
      </div>

      {/* Row 3: Image URL */}
      <div className="mb-4">
        <div className="flex justify-between items-center mb-1">
          <label className="field-label" style={{ marginBottom: 0 }}>
            Image URL
            <span style={{ color: 'var(--accent)', marginLeft: 6, fontSize: '0.7rem', textTransform: 'none' }}>
              🎨 Use the magic wand to generate
            </span>
          </label>
          <button 
            className="btn-primary flex items-center justify-center" 
            style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem', gap: '6px', borderRadius: '8px' }}
            title="Generate AI Image"
            onClick={generateImage}
          >
            ✨ Generate with AI
          </button>
        </div>
        <input className="input" placeholder="https://... or click Generate ->"
          value={product.image_url} onChange={e => updateField('image_url', e.target.value)} />
      </div>

      {/* Specifications */}
      <div>
        <div className="flex justify-between items-center mb-2">
          <label className="field-label" style={{ marginBottom: 0 }}>Specifications</label>
          <button className="btn-secondary text-xs px-3 py-1" onClick={addSpec}>+ Add Spec</button>
        </div>
        {product.specifications.length === 0 && (
          <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>No specs added yet.</p>
        )}
        <div className="flex flex-col gap-2">
          {product.specifications.map((spec, i) => (
            <SpecRow key={i} spec={spec} onChange={(u) => updateSpec(i, u)} onRemove={() => removeSpec(i)} />
          ))}
        </div>
      </div>
    </div>
  )
}

export default function ProductForm({ products, onChange }) {
  const addProduct = () => onChange([...products, EMPTY_PRODUCT()])
  const removeProduct = (id) => onChange(products.filter(p => p.id !== id))
  const updateProduct = (id, updated) => onChange(products.map(p => p.id === id ? updated : p))

  return (
    <div className="flex flex-col gap-4">
      {products.map((p, i) => (
        <ProductCard
          key={p.id}
          product={p}
          index={i}
          onChange={(u) => updateProduct(p.id, u)}
          onRemove={() => removeProduct(p.id)}
        />
      ))}

      <button
        className="btn-secondary w-full py-4 text-center transition-all"
        onClick={addProduct}
        style={{ borderStyle: 'dashed', borderColor: 'var(--accent)', borderWidth: '2px', background: 'rgba(94, 84, 240, 0.05)' }}
        onMouseOver={e => e.currentTarget.style.background = 'rgba(94, 84, 240, 0.1)'}
        onMouseOut={e => e.currentTarget.style.background = 'rgba(94, 84, 240, 0.05)'}
      >
        <span style={{ fontSize: '1.4rem', marginRight: 8, verticalAlign: 'middle' }}>+</span>
        <span style={{ fontWeight: 600, letterSpacing: '0.5px' }}>Add New Product</span>
      </button>
    </div>
  )
}
