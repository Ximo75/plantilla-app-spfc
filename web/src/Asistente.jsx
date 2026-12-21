import { useEffect, useRef, useState } from 'react'
import { trozosMarkdown } from './formato.js'

const Texto = ({ t }) => trozosMarkdown(t).map((p, i) =>
  p.tipo === 'b' ? <b key={i}>{p.texto}</b> : p.tipo === 'code' ? <code key={i}>{p.texto}</code> : <span key={i}>{p.texto}</span>)

// Botón redondo abajo a la derecha que abre el chat con el asistente de la aplicación.
export default function Asistente() {
  const [abierto, setAbierto] = useState(false)
  const [estado, setEstado] = useState(null)
  const [mensajes, setMensajes] = useState([])
  const [texto, setTexto] = useState('')
  const [pensando, setPensando] = useState(false)
  const fin = useRef(null)

  useEffect(() => {
    if (!abierto || estado) return
    fetch('/api/asistente/estado').then((r) => (r.ok ? r.json() : null)).then(setEstado).catch(() => setEstado(null))
  }, [abierto, estado])
  // Con llaves: un efecto no puede devolver nada (scrollIntoView devuelve una promesa en Chrome reciente).
  useEffect(() => { fin.current?.scrollIntoView({ behavior: 'smooth' }) }, [mensajes, pensando])

  async function enviar(ev) {
    ev.preventDefault()
    if (!texto.trim() || pensando) return
    const nuevos = [...mensajes, { role: 'user', content: texto.trim() }]
    setMensajes(nuevos); setTexto(''); setPensando(true)
    try {
      const r = await fetch('/api/asistente', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mensajes: nuevos.map(({ role, content }) => ({ role, content })) }),
      })
      const d = await r.json()
      if (!r.ok) throw new Error(d.detail || `Error ${r.status}`)
      setMensajes([...nuevos, { role: 'assistant', content: d.respuesta, herramientas: d.herramientas }])
    } catch (e) {
      setMensajes([...nuevos, { role: 'assistant', content: `No pude responder: ${e.message}`, error: true }])
    } finally { setPensando(false) }
  }

  return (
    <>
      <button className="asistente-boton" aria-label="Abrir el asistente" onClick={() => setAbierto(!abierto)}>
        {abierto ? '×' : 'IA'}
      </button>
      {abierto && (
        <aside className="asistente-panel">
          <header>
            <b>Asistente</b>
            <small>{estado ? (estado.configurado ? estado.modelo : 'sin configurar: falta la clave en .env') : '…'}</small>
          </header>
          <div className="asistente-mensajes">
            {mensajes.length === 0 && (
              <p className="pista">Pruebe: «¿Qué tablas tengo y cuántas filas?» o «Busca en PubMed artículos de vancomicina AUC».</p>
            )}
            {mensajes.map((m, i) => (
              <div key={i} className={`msg ${m.role} ${m.error ? 'error' : ''}`}>
                <Texto t={m.content} />
                {m.herramientas?.length > 0 && <small>Herramientas: {m.herramientas.join(', ')}</small>}
              </div>
            ))}
            {pensando && <div className="msg assistant">Pensando…</div>}
            <div ref={fin} />
          </div>
          <form onSubmit={enviar}>
            <input value={texto} onChange={(e) => setTexto(e.target.value)} placeholder="Escriba su pregunta" />
            <button type="submit" disabled={pensando}>Enviar</button>
          </form>
        </aside>
      )}
    </>
  )
}
