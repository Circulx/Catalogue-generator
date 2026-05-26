/**
 * api.js — Axios service layer for the AI Catalogue Engine backend.
 * All API calls go through these functions for consistent error handling.
 */
import axios from 'axios'

const BASE_URL = import.meta.env.VITE_API_URL || '/api'

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 120_000, // PDF generation can take a while
})

/**
 * Preview the catalogue — returns { html, enriched_images }.
 * @param {Object} payload — { products, template, catalogue_title, accent_color }
 * @returns {{ html: string, enriched_images: Array<{name: string, image_url: string}> }}
 */
export async function previewCatalogue(payload) {
  const res = await api.post('/preview-catalogue', payload)
  return res.data  // { html, enriched_images }
}

/**
 * Generate and download the catalogue as a PDF blob.
 * @param {Object} payload — { products, template, catalogue_title, accent_color }
 * @returns {Blob} PDF blob
 */
export async function generateCataloguePDF(payload) {
  const res = await api.post('/generate-catalogue', payload, {
    responseType: 'blob',
  })
  return res.data
}

/**
 * Download the catalogue as an HTML file (fallback when PDF is unavailable).
 * @param {Object} payload
 * @returns {Blob} HTML blob
 */
export async function downloadCatalogueHTML(payload) {
  const res = await api.post('/download-catalogue-html', payload, {
    responseType: 'blob',
  })
  return res.data
}

/**
 * Health check
 */
export async function checkHealth() {
  const res = await api.get('/health')
  return res.data
}
