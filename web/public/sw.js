// Service worker mínimo: permite instalar la app en el móvil y abre la última pantalla sin conexión.
// Los datos (/api) siempre se piden a la red: nunca se guardan datos clínicos en el teléfono.
const CACHE = 'mi-app-spfc-v1'
self.addEventListener('install', (e) => { self.skipWaiting() })
self.addEventListener('activate', (e) => { e.waitUntil(self.clients.claim()) })
self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url)
  if (e.request.method !== 'GET' || url.pathname.startsWith('/api')) return
  e.respondWith(
    fetch(e.request)
      .then((r) => { const copia = r.clone(); caches.open(CACHE).then((c) => c.put(e.request, copia)); return r })
      .catch(() => caches.match(e.request))
  )
})
