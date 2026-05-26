/**
 * CataloguePreview.jsx
 * Shows a live HTML preview using an iframe.
 * Auto-resizes via postMessage from injected script inside the iframe.
 */
import { useEffect, useRef, useState } from 'react'

// Script injected into the iframe to report content height
const HEIGHT_REPORTER_SCRIPT = `
<script>
(function() {
  function reportHeight() {
    var h = document.documentElement.scrollHeight || document.body.scrollHeight;
    window.parent.postMessage({ type: 'catalogue-height', height: h }, '*');
  }
  // Report after all images load
  window.addEventListener('load', function() {
    setTimeout(reportHeight, 200);
    setTimeout(reportHeight, 1000);
    setTimeout(reportHeight, 3000);
  });
  // Also report on DOMContentLoaded
  if (document.readyState === 'complete' || document.readyState === 'interactive') {
    setTimeout(reportHeight, 100);
  }
})();
</script>
`

export default function CataloguePreview({ html, isLoading }) {
  const iframeRef = useRef(null)
  const [iframeHeight, setIframeHeight] = useState(600)

  // Listen for height reports from the iframe
  useEffect(() => {
    const handler = (e) => {
      if (e.data && e.data.type === 'catalogue-height' && typeof e.data.height === 'number') {
        setIframeHeight(Math.max(600, e.data.height + 20))
      }
    }
    window.addEventListener('message', handler)
    return () => window.removeEventListener('message', handler)
  }, [])

  // Write HTML + reporter script into iframe
  useEffect(() => {
    const frame = iframeRef.current
    if (!frame || !html) return

    // Inject the height reporter script before </body>
    const enrichedHtml = html.replace('</body>', HEIGHT_REPORTER_SCRIPT + '</body>')

    const doc = frame.contentDocument || frame.contentWindow?.document
    if (doc) {
      doc.open()
      doc.write(enrichedHtml)
      doc.close()
    }
  }, [html])

  return (
    <div
      className="glass"
      style={{
        position: 'relative',
        minHeight: 480,
        overflow: 'hidden',
        borderRadius: 'var(--radius)',
      }}
    >
      {/* Loading overlay */}
      {isLoading && (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background: 'rgba(7,7,11,0.9)',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            gap: 12,
            zIndex: 10,
            borderRadius: 'var(--radius)',
          }}
        >
          <div className="spinner" style={{ width: 32, height: 32, borderWidth: 3 }} />
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
            Generating preview with AI…
          </p>
        </div>
      )}

      {/* Empty state */}
      {!html && !isLoading && (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            gap: 12,
            color: 'var(--text-muted)',
          }}
        >
          <span style={{ fontSize: '3rem' }}>📄</span>
          <p style={{ fontSize: '0.9rem' }}>Your catalogue preview will appear here</p>
        </div>
      )}

      {/* Iframe preview — auto height via postMessage */}
      <iframe
        ref={iframeRef}
        title="Catalogue Preview"
        style={{
          width: '100%',
          height: iframeHeight,
          border: 'none',
          borderRadius: 'var(--radius)',
          display: html ? 'block' : 'none',
          background: '#fff',
        }}
        sandbox="allow-same-origin allow-scripts"
      />
    </div>
  )
}


