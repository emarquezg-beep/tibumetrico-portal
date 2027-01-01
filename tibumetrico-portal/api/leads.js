const DOWNLOAD_URL = '/downloads/blueprint-pipeline-python-duckdb.pdf'
const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/

export default async function handler(req, res) {
  if (req.method !== 'POST') {
    return res.status(405).json({ error: 'Método no permitido' })
  }

  let body = req.body
  if (typeof body === 'string') {
    try {
      body = JSON.parse(body)
    } catch {
      return res.status(400).json({ error: 'Cuerpo JSON inválido' })
    }
  }

  const rawEmail = String(body?.email || '').trim().toLowerCase()
  const source = String(body?.source || 'sistema').trim().toLowerCase().slice(0, 40) || 'sistema'

  if (!rawEmail || rawEmail.length > 254 || !EMAIL_REGEX.test(rawEmail)) {
    return res.status(400).json({ error: 'Ingresa un correo electrónico válido.' })
  }

  const supabaseUrl = (process.env.SUPABASE_URL || '').trim().replace(/\/+$/, '')
  const supabaseKey = (
    process.env.SUPABASE_SERVICE_ROLE_KEY ||
    process.env.SUPABASE_PUBLISHABLE_KEY ||
    process.env.SUPABASE_ANON_KEY ||
    ''
  ).trim()

  if (!supabaseUrl || !supabaseKey) {
    return res.status(500).json({
      error: 'Falta configurar SUPABASE_URL y SUPABASE_PUBLISHABLE_KEY (o SUPABASE_SERVICE_ROLE_KEY) en Vercel.',
    })
  }

  try {
    const resp = await fetch(`${supabaseUrl}/rest/v1/leads`, {
      method: 'POST',
      headers: {
        apikey: supabaseKey,
        Authorization: `Bearer ${supabaseKey}`,
        'Content-Type': 'application/json',
        Prefer: 'return=minimal',
      },
      body: JSON.stringify({
        email: rawEmail,
        source,
        created_at: new Date().toISOString(),
      }),
    })

    if (resp.ok) {
      return res.status(200).json({
        ok: true,
        duplicate: false,
        downloadUrl: DOWNLOAD_URL,
      })
    }

    const errText = await resp.text()
    const isDuplicate =
      resp.status === 409 ||
      errText.includes('23505') ||
      errText.toLowerCase().includes('duplicate key')

    if (isDuplicate) {
      return res.status(200).json({
        ok: true,
        duplicate: true,
        downloadUrl: DOWNLOAD_URL,
      })
    }

    return res.status(502).json({
      error: `No se pudo registrar el correo en Supabase (${resp.status}).`,
    })
  } catch (err) {
    return res.status(500).json({
      error: err?.message || 'Error interno al procesar la solicitud.',
    })
  }
}
