import React from 'react'
import { createRoot } from 'react-dom/client'
import App from './App.jsx'
import './estilos.css'

createRoot(document.getElementById('root')).render(<App />)

// Versión móvil: la app se puede instalar en el teléfono (PWA). Sólo funciona en https o en localhost.
if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => navigator.serviceWorker.register('/sw.js').catch(() => {}))
}
