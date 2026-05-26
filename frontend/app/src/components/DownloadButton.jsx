/**
 * DownloadButton.jsx
 * Triggers a PDF download from the backend.
 * Falls back to HTML download if PDF generation fails.
 */
import { useState } from 'react'
import { generateCataloguePDF, downloadCatalogueHTML } from '../services/api'

export default function DownloadButton({ payload, disabled }) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [status, setStatus] = useState('')

  const triggerDownload = (blob, filename) => {
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = filename
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    URL.revokeObjectURL(url)
  }

  const handleDownload = async () => {
    setLoading(true)
    setError(null)
    setStatus('Generating PDF…')

    const baseFilename = payload.catalogue_title?.replace(/\s+/g, '_').toLowerCase() || 'catalogue'

    try {
      // Try PDF first
      const pdfBlob = await generateCataloguePDF(payload)
      triggerDownload(pdfBlob, `${baseFilename}.pdf`)
      setStatus('')
    } catch (pdfErr) {
      console.warn('PDF download failed, trying HTML fallback:', pdfErr)
      setStatus('PDF unavailable, downloading HTML…')

      try {
        const htmlBlob = await downloadCatalogueHTML(payload)
        triggerDownload(htmlBlob, `${baseFilename}.html`)
        setStatus('')
      } catch (htmlErr) {
        console.error('HTML download also failed:', htmlErr)
        const msg = htmlErr.response?.data?.detail || htmlErr.message || 'Download failed'
        setError(typeof msg === 'string' ? msg : JSON.stringify(msg))
        setStatus('')
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex flex-col gap-2">
      <button
        className="btn-primary w-full py-3 flex items-center justify-center gap-2"
        onClick={handleDownload}
        disabled={disabled || loading}
        style={{ fontSize: '1rem' }}
      >
        {loading ? (
          <>
            <div className="spinner" />
            {status || 'Generating…'}
          </>
        ) : (
          <>
            <span>⬇</span>
            Download Catalogue
          </>
        )}
      </button>

      {error && (
        <div
          style={{
            background: 'rgba(239,68,68,0.15)',
            border: '1px solid rgba(239,68,68,0.3)',
            borderRadius: 8,
            padding: '10px 14px',
            color: '#f87171',
            fontSize: '0.8rem',
          }}
        >
          ⚠ {error}
        </div>
      )}
    </div>
  )
}

