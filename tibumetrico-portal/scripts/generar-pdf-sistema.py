# -*- coding: utf-8 -*-
"""
generar-pdf-sistema.py
Genera el PDF tecnico de 5 paginas (estilo oscuro Tibumetrico) para el lead magnet SISTEMA:
  public/downloads/blueprint-pipeline-python-duckdb.pdf

Usa Playwright Chromium (HTML/CSS -> PDF) para tipografia nitida, bloques de codigo
monoespaciados y diagrama SVG de las 4 etapas.
"""

from __future__ import annotations

import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

PORTAL_DIR = Path(__file__).resolve().parent.parent
OUT_PDF = PORTAL_DIR / "public" / "downloads" / "blueprint-pipeline-python-duckdb.pdf"
OUT_HTML = PORTAL_DIR / "scripts" / "_blueprint_sistema.html"
PREVIEW_DIR = PORTAL_DIR / "scripts" / "_preview_pdf"

HTML_CONTENT = r'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<title>Blueprint técnico: Pipeline de béisbol con Python y DuckDB en 1 día</title>
<style>
  @page {
    size: A4;
    margin: 0;
  }
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }
  html, body {
    background: #0B0F14;
    color: #F4F7FA;
    font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, 'Inter', Arial, sans-serif;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  .page {
    position: relative;
    width: 210mm;
    height: 297mm;
    padding: 18mm 18mm 16mm 18mm;
    background:
      linear-gradient(160deg, #0B0F14 0%, #0E1621 55%, #101A24 100%);
    overflow: hidden;
    page-break-after: always;
    break-after: page;
    display: flex;
    flex-direction: column;
  }
  .page:last-child {
    page-break-after: auto;
    break-after: auto;
  }
  .grid-overlay {
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(to right, rgba(0, 229, 255, 0.06) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(0, 229, 255, 0.06) 1px, transparent 1px);
    background-size: 14mm 14mm;
    pointer-events: none;
  }
  .glow-top {
    position: absolute;
    top: -40mm;
    right: -30mm;
    width: 120mm;
    height: 120mm;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(0, 229, 255, 0.14) 0%, rgba(0, 229, 255, 0) 70%);
    pointer-events: none;
  }
  .glow-bottom {
    position: absolute;
    bottom: -45mm;
    left: -30mm;
    width: 120mm;
    height: 120mm;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(44, 229, 155, 0.10) 0%, rgba(44, 229, 155, 0) 70%);
    pointer-events: none;
  }
  .content {
    position: relative;
    z-index: 2;
    flex: 1;
    display: flex;
    flex-direction: column;
  }
  .eyebrow {
    font-family: 'Cascadia Code', 'Consolas', 'Courier New', monospace;
    font-size: 9pt;
    font-weight: 700;
    letter-spacing: 2.2px;
    text-transform: uppercase;
    color: #00E5FF;
    display: inline-flex;
    align-items: center;
    gap: 8px;
  }
  .eyebrow-dot {
    width: 7px;
    height: 7px;
    background: #2CE59B;
    border-radius: 50%;
    display: inline-block;
  }
  .header-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 10px;
    border-bottom: 1px solid rgba(0, 229, 255, 0.22);
    margin-bottom: 18px;
  }
  .page-tag {
    font-family: 'Cascadia Code', 'Consolas', monospace;
    font-size: 8.5pt;
    color: #94A3B8;
    letter-spacing: 1px;
  }
  h2.section-title {
    font-size: 23pt;
    font-weight: 800;
    letter-spacing: -0.5px;
    line-height: 1.15;
    color: #F4F7FA;
    margin-bottom: 6px;
  }
  .section-lead {
    font-size: 10.5pt;
    color: #94A3B8;
    line-height: 1.45;
    margin-bottom: 18px;
  }
  .footer {
    position: relative;
    z-index: 2;
    margin-top: auto;
    padding-top: 10px;
    border-top: 1px solid rgba(148, 163, 184, 0.20);
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-family: 'Cascadia Code', 'Consolas', monospace;
    font-size: 8pt;
    color: #64748B;
    letter-spacing: 0.8px;
  }
  .footer strong {
    color: #00E5FF;
    font-weight: 700;
  }
  .card {
    background: rgba(16, 26, 36, 0.86);
    border: 1px solid rgba(0, 229, 255, 0.22);
    border-radius: 10px;
    padding: 13px 15px;
  }
  .card-green {
    border-color: rgba(44, 229, 155, 0.35);
    background: rgba(12, 28, 26, 0.65);
  }
  .code-box {
    background: #070A0E;
    border: 1px solid rgba(0, 229, 255, 0.25);
    border-radius: 10px;
    overflow: hidden;
  }
  .code-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 7px 12px;
    background: rgba(0, 229, 255, 0.08);
    border-bottom: 1px solid rgba(0, 229, 255, 0.16);
    font-family: 'Cascadia Code', 'Consolas', monospace;
    font-size: 8pt;
    color: #94A3B8;
  }
  .code-bar .dots {
    display: inline-flex;
    gap: 5px;
    align-items: center;
  }
  .code-bar .dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    display: inline-block;
  }
  pre.code {
    font-family: 'Cascadia Code', 'Consolas', 'Courier New', monospace;
    font-size: 7.9pt;
    line-height: 1.48;
    color: #E2E8F0;
    padding: 12px 14px;
    white-space: pre;
    overflow: hidden;
  }
  .kw { color: #00E5FF; font-weight: 700; }
  .fn { color: #2CE59B; font-weight: 700; }
  .st { color: #FCD34D; }
  .cm { color: #64748B; font-style: italic; }
  .nu { color: #FB923C; }
  .ty { color: #93C5FD; }

  /* Cover */
  .cover-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    border: 1px solid rgba(0, 229, 255, 0.45);
    background: rgba(0, 229, 255, 0.08);
    color: #00E5FF;
    padding: 7px 14px;
    border-radius: 999px;
    font-family: 'Cascadia Code', 'Consolas', monospace;
    font-size: 8.5pt;
    font-weight: 700;
    letter-spacing: 1.8px;
    text-transform: uppercase;
    margin-bottom: 24px;
    width: fit-content;
  }
  .cover-title {
    font-size: 33pt;
    font-weight: 900;
    line-height: 1.09;
    letter-spacing: -1px;
    color: #F4F7FA;
    margin-bottom: 18px;
  }
  .cover-title .accent {
    color: #00E5FF;
  }
  .cover-sub {
    font-size: 13pt;
    line-height: 1.5;
    color: #CBD5E1;
    max-width: 158mm;
    margin-bottom: 26px;
  }
  .cover-metrics {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin: 22px 0;
  }
  .metric-box {
    background: rgba(16, 26, 36, 0.9);
    border: 1px solid rgba(0, 229, 255, 0.28);
    border-top: 3px solid #00E5FF;
    border-radius: 8px;
    padding: 14px 14px;
  }
  .metric-box.green {
    border-top-color: #2CE59B;
    border-color: rgba(44, 229, 155, 0.28);
  }
  .metric-val {
    font-family: 'Cascadia Code', 'Consolas', monospace;
    font-size: 18pt;
    font-weight: 800;
    color: #F4F7FA;
    margin-bottom: 3px;
  }
  .metric-lbl {
    font-size: 8.5pt;
    color: #94A3B8;
    line-height: 1.3;
  }
  .cover-toc {
    background: rgba(7, 10, 14, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 10px;
    padding: 16px 18px;
    margin-top: 8px;
  }
  .cover-toc-title {
    font-family: 'Cascadia Code', 'Consolas', monospace;
    font-size: 8.5pt;
    color: #2CE59B;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin-bottom: 10px;
  }
  .toc-row {
    display: flex;
    justify-content: space-between;
    padding: 5.5px 0;
    border-bottom: 1px dashed rgba(148, 163, 184, 0.18);
    font-size: 9.8pt;
    color: #E2E8F0;
  }
  .toc-row:last-child { border-bottom: none; }
  .toc-num {
    font-family: 'Cascadia Code', 'Consolas', monospace;
    color: #00E5FF;
    font-weight: 700;
    margin-right: 10px;
  }
  .toc-pg {
    font-family: 'Cascadia Code', 'Consolas', monospace;
    color: #64748B;
    font-size: 9pt;
  }

  /* Page 2 stages */
  .stage-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin-top: 14px;
  }
  .stage-card {
    background: rgba(16, 26, 36, 0.88);
    border: 1px solid rgba(0, 229, 255, 0.24);
    border-left: 4px solid #00E5FF;
    border-radius: 8px;
    padding: 13px 14px;
  }
  .stage-card.green { border-left-color: #2CE59B; }
  .stage-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 6px;
  }
  .stage-num {
    font-family: 'Cascadia Code', 'Consolas', monospace;
    font-size: 8.5pt;
    font-weight: 700;
    color: #00E5FF;
    letter-spacing: 1px;
  }
  .stage-card.green .stage-num { color: #2CE59B; }
  .stage-pill {
    font-family: 'Cascadia Code', 'Consolas', monospace;
    font-size: 7.5pt;
    padding: 2px 7px;
    border-radius: 999px;
    background: rgba(0, 229, 255, 0.12);
    color: #00E5FF;
  }
  .stage-card.green .stage-pill {
    background: rgba(44, 229, 155, 0.12);
    color: #2CE59B;
  }
  .stage-title {
    font-size: 11.5pt;
    font-weight: 700;
    color: #F4F7FA;
    margin-bottom: 5px;
  }
  .stage-desc {
    font-size: 9.1pt;
    line-height: 1.45;
    color: #CBD5E1;
  }

  /* Page 5 checklist */
  .check-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
    margin-top: 6px;
  }
  .check-item {
    display: flex;
    gap: 12px;
    align-items: flex-start;
    background: rgba(16, 26, 36, 0.88);
    border: 1px solid rgba(44, 229, 155, 0.28);
    border-radius: 9px;
    padding: 12px 14px;
  }
  .check-box {
    flex-shrink: 0;
    width: 24px;
    height: 24px;
    border-radius: 6px;
    background: rgba(44, 229, 155, 0.14);
    border: 1.5px solid #2CE59B;
    color: #2CE59B;
    font-family: 'Cascadia Code', monospace;
    font-size: 12pt;
    font-weight: 800;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-top: 1px;
  }
  .check-title {
    font-size: 10.6pt;
    font-weight: 700;
    color: #F4F7FA;
    margin-bottom: 2px;
  }
  .check-desc {
    font-size: 9pt;
    color: #94A3B8;
    line-height: 1.42;
  }
  .cta-panel {
    margin-top: 18px;
    padding: 18px 20px;
    border-radius: 12px;
    border: 1px solid rgba(0, 229, 255, 0.45);
    background: linear-gradient(135deg, rgba(0, 229, 255, 0.10) 0%, rgba(44, 229, 155, 0.08) 100%);
    text-align: center;
  }
  .cta-title {
    font-size: 14pt;
    font-weight: 800;
    color: #F4F7FA;
    margin-bottom: 5px;
  }
  .cta-sub {
    font-size: 9.5pt;
    color: #CBD5E1;
    margin-bottom: 10px;
  }
  .cta-url {
    display: inline-block;
    font-family: 'Cascadia Code', 'Consolas', monospace;
    font-size: 11.5pt;
    font-weight: 700;
    color: #0B0F14;
    background: #00E5FF;
    padding: 7px 18px;
    border-radius: 6px;
    letter-spacing: 0.4px;
  }
  .pill-row {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-top: 10px;
  }
  .tech-pill {
    font-family: 'Cascadia Code', 'Consolas', monospace;
    font-size: 8pt;
    color: #CBD5E1;
    background: rgba(15, 23, 42, 0.9);
    border: 1px solid rgba(148, 163, 184, 0.28);
    padding: 4px 10px;
    border-radius: 5px;
  }
</style>
</head>
<body>

<!-- ==================== PÁGINA 1: PORTADA ==================== -->
<section class="page">
  <div class="grid-overlay"></div>
  <div class="glow-top"></div>
  <div class="glow-bottom"></div>
  <div class="content">
    <div class="header-bar">
      <div class="eyebrow"><span class="eyebrow-dot"></span>TIBUMÉTRICO · SISTEMA</div>
      <div class="page-tag">GUÍA TÉCNICA · V1.0</div>
    </div>

    <div style="margin-top: 16mm;">
      <div class="cover-badge">BLUEPRINT · ARQUITECTURA DE DATOS</div>
      <h1 class="cover-title">
        Blueprint técnico:<br/>
        Pipeline de béisbol con<br/>
        <span class="accent">Python y DuckDB</span><br/>
        en 1 día
      </h1>
      <p class="cover-sub">
        La arquitectura que usamos en <strong style="color:#F4F7FA;">Tibumétrico</strong> para ingerir, validar y entregar reportes sin depender de Excel.
      </p>

      <div class="code-box" style="margin: 14px 0 18px 0;">
        <div class="code-bar">
          <span class="dots">
            <span class="dot" style="background:#FF5F56"></span>
            <span class="dot" style="background:#FFBD2E"></span>
            <span class="dot" style="background:#27C93F"></span>
            <span style="margin-left:8px;">terminal · tibumetrico</span>
          </span>
          <span style="color:#2CE59B;">● READY</span>
        </div>
        <pre class="code"><span class="cm"># Flujo diario automatizado (idempotente por fecha)</span>
$ python src/pipeline.py --fecha 2026-12-27
<span class="fn">[1/4]</span> Ingesta con caché local ........ <span class="kw">OK</span> (cache/2026-12-27.json)
<span class="fn">[2/4]</span> Validación de esquema .......... <span class="kw">OK</span> (0 nulos críticos)
<span class="fn">[3/4]</span> Persistencia DuckDB ............ <span class="kw">OK</span> (0 duplicados)
<span class="fn">[4/4]</span> Métricas + despacho Telegram ... <span class="kw">OK</span> (SLA: <span class="nu">11.4s</span> &lt; 20s)</pre>
      </div>

      <div class="cover-metrics">
        <div class="metric-box">
          <div class="metric-val">4 etapas</div>
          <div class="metric-lbl">Ingesta → Validación → DuckDB → Despacho</div>
        </div>
        <div class="metric-box green">
          <div class="metric-val">&lt; 20s</div>
          <div class="metric-lbl">SLA objetivo en cálculo y entrega automática</div>
        </div>
        <div class="metric-box">
          <div class="metric-val">0 dup.</div>
          <div class="metric-lbl">Persistencia idempotente con llaves compuestas</div>
        </div>
      </div>

      <div class="cover-toc">
        <div class="cover-toc-title">Contenido del Blueprint</div>
        <div class="toc-row"><span><span class="toc-num">02</span>Diagrama de arquitectura: las 4 etapas</span><span class="toc-pg">pág. 2</span></div>
        <div class="toc-row"><span><span class="toc-num">03</span>Estructura de proyecto y snippet base <code style="color:#2CE59B;">pipeline.py</code></span><span class="toc-pg">pág. 3</span></div>
        <div class="toc-row"><span><span class="toc-num">04</span>Esquema conceptual en DuckDB (DDL + idempotencia)</span><span class="toc-pg">pág. 4</span></div>
        <div class="toc-row"><span><span class="toc-num">05</span>Checklist de producción, respaldo y cierre</span><span class="toc-pg">pág. 5</span></div>
      </div>
    </div>

    <div style="margin-top: auto; padding-bottom: 10px;">
      <div style="font-family:'Cascadia Code', monospace; font-size:10.5pt; font-weight:700; color:#F4F7FA;">
        Tibumétrico · <span style="color:#00E5FF;">X: @tibumetricoIA</span> · <span style="color:#2CE59B;">IG: @tibumetrico</span>
      </div>
      <div style="font-size:8.8pt; color:#64748B; margin-top:3px;">
        Analítica sabermétrica reproducible · Python · DuckDB · Telegram · tibumetrico.com
      </div>
    </div>
  </div>
  <div class="footer">
    <span><strong>TIBUMÉTRICO</strong> · BLUEPRINT SISTEMA</span>
    <span>PÁGINA 1 DE 5</span>
  </div>
</section>

<!-- ==================== PÁGINA 2: DIAGRAMA 4 ETAPAS ==================== -->
<section class="page">
  <div class="grid-overlay"></div>
  <div class="glow-top"></div>
  <div class="content">
    <div class="header-bar">
      <div class="eyebrow"><span class="eyebrow-dot"></span>ARQUITECTURA GENERAL</div>
      <div class="page-tag">SECCIÓN 01 · FLUJO</div>
    </div>

    <h2 class="section-title">Las 4 etapas del pipeline</h2>
    <p class="section-lead">
      Cada etapa tiene una sola responsabilidad y un contrato claro. Si una falla, se detiene sin corromper la base ni enviar reportes rotos.
    </p>

    <!-- Diagrama SVG -->
    <div class="card" style="padding: 14px 10px; background: rgba(7, 10, 14, 0.85);">
      <svg viewBox="0 0 760 220" width="100%" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <marker id="arrC" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 0 L 10 5 L 0 10 z" fill="#00E5FF"/>
          </marker>
          <marker id="arrG" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 0 L 10 5 L 0 10 z" fill="#2CE59B"/>
          </marker>
        </defs>

        <!-- Box 1 -->
        <rect x="14" y="42" width="158" height="106" rx="10" fill="#101A24" stroke="#00E5FF" stroke-width="2"/>
        <text x="28" y="66" font-family="monospace" font-size="11" font-weight="700" fill="#00E5FF">ETAPA 01</text>
        <text x="28" y="90" font-family="sans-serif" font-size="14" font-weight="800" fill="#F4F7FA">Ingesta + Caché</text>
        <text x="28" y="110" font-family="sans-serif" font-size="10.5" fill="#94A3B8">API externa → JSON</text>
        <text x="28" y="126" font-family="monospace" font-size="9.5" fill="#2CE59B">cache/YYYY-MM-DD.json</text>

        <!-- Arrow 1 -> 2 -->
        <line x1="172" y1="95" x2="202" y2="95" stroke="#00E5FF" stroke-width="2.2" marker-end="url(#arrC)"/>

        <!-- Box 2 -->
        <rect x="206" y="42" width="158" height="106" rx="10" fill="#101A24" stroke="#2CE59B" stroke-width="2"/>
        <text x="220" y="66" font-family="monospace" font-size="11" font-weight="700" fill="#2CE59B">ETAPA 02</text>
        <text x="220" y="90" font-family="sans-serif" font-size="14" font-weight="800" fill="#F4F7FA">Validación</text>
        <text x="220" y="110" font-family="sans-serif" font-size="10.5" fill="#94A3B8">Tipos, nulos y claves</text>
        <text x="220" y="126" font-family="monospace" font-size="9.5" fill="#2CE59B">fail-fast si falta dato</text>

        <!-- Arrow 2 -> 3 -->
        <line x1="364" y1="95" x2="394" y2="95" stroke="#2CE59B" stroke-width="2.2" marker-end="url(#arrG)"/>

        <!-- Box 3 -->
        <rect x="398" y="42" width="158" height="106" rx="10" fill="#101A24" stroke="#00E5FF" stroke-width="2"/>
        <text x="412" y="66" font-family="monospace" font-size="11" font-weight="700" fill="#00E5FF">ETAPA 03</text>
        <text x="412" y="90" font-family="sans-serif" font-size="14" font-weight="800" fill="#F4F7FA">DuckDB</text>
        <text x="412" y="110" font-family="sans-serif" font-size="10.5" fill="#94A3B8">Carga idempotente</text>
        <text x="412" y="126" font-family="monospace" font-size="9.5" fill="#2CE59B">INSERT OR REPLACE</text>

        <!-- Arrow 3 -> 4 -->
        <line x1="556" y1="95" x2="586" y2="95" stroke="#00E5FF" stroke-width="2.2" marker-end="url(#arrC)"/>

        <!-- Box 4 -->
        <rect x="590" y="42" width="156" height="106" rx="10" fill="#0C1C1A" stroke="#2CE59B" stroke-width="2"/>
        <text x="604" y="66" font-family="monospace" font-size="11" font-weight="700" fill="#2CE59B">ETAPA 04</text>
        <text x="604" y="90" font-family="sans-serif" font-size="14" font-weight="800" fill="#F4F7FA">Despacho</text>
        <text x="604" y="110" font-family="sans-serif" font-size="10.5" fill="#94A3B8">Métricas + Telegram</text>
        <text x="604" y="126" font-family="monospace" font-size="9.5" fill="#00E5FF">SLA objetivo &lt; 20s</text>

        <!-- Bottom feedback bar -->
        <path d="M 668 150 L 668 186 L 93 186 L 93 152" fill="none" stroke="rgba(148,163,184,0.45)" stroke-width="1.5" stroke-dasharray="5,5" marker-end="url(#arrC)"/>
        <rect x="250" y="173" width="260" height="24" rx="12" fill="#0B0F14" stroke="rgba(0,229,255,0.35)" stroke-width="1"/>
        <text x="380" y="189" text-anchor="middle" font-family="monospace" font-size="9.5" fill="#CBD5E1">state/last_run.json · re-ejecución segura</text>

        <!-- Top SLA label -->
        <rect x="275" y="10" width="210" height="20" rx="4" fill="rgba(0,229,255,0.10)"/>
        <text x="380" y="24" text-anchor="middle" font-family="monospace" font-size="9" font-weight="700" fill="#00E5FF">PIPELINE DESACOPLADO · CERO EXCEL</text>
      </svg>
    </div>

    <!-- 4 cards detail -->
    <div class="stage-grid">
      <div class="stage-card">
        <div class="stage-head">
          <span class="stage-num">01 · INGESTA</span>
          <span class="stage-pill">DESACOPLADA</span>
        </div>
        <div class="stage-title">Ingesta desacoplada + caché local</div>
        <div class="stage-desc">
          Descarga el feed crudo una sola vez por fecha y lo guarda en disco (<code style="color:#00E5FF;">cache/</code>). Evita saturar APIs, previene bloqueos por rate-limit y permite recalcular métricas en milisegundos sin volver a pegar a la red.
        </div>
      </div>

      <div class="stage-card green">
        <div class="stage-head">
          <span class="stage-num">02 · VALIDACIÓN</span>
          <span class="stage-pill">FAIL-FAST</span>
        </div>
        <div class="stage-title">Validación de esquema</div>
        <div class="stage-desc">
          Filtra nulos en llaves primarias, tipos rotos (ej. scores como texto) o registros incompletos antes de tocar la base. Si un juego viene corrupto, se rechaza y se registra en el log sin contaminar tablas analíticas.
        </div>
      </div>

      <div class="stage-card">
        <div class="stage-head">
          <span class="stage-num">03 · PERSISTENCIA</span>
          <span class="stage-pill">IDEMPOTENTE</span>
        </div>
        <div class="stage-title">Persistencia idempotente en DuckDB</div>
        <div class="stage-desc">
          Usa llaves compuestas y <code style="color:#00E5FF;">INSERT OR REPLACE</code> / <code style="color:#00E5FF;">MERGE</code> para que correr la misma fecha 1 o 10 veces deje exactamente las mismas filas. Cero duplicados en métricas acumuladas.
        </div>
      </div>

      <div class="stage-card green">
        <div class="stage-head">
          <span class="stage-num">04 · ENTREGA</span>
          <span class="stage-pill">SLA &lt; 20s</span>
        </div>
        <div class="stage-title">Cálculo de métricas y despacho</div>
        <div class="stage-desc">
          Lee DuckDB en modo <code style="color:#2CE59B;">read_only=True</code>, calcula splits/indicadores y despacha resúmenes automáticos a Telegram (texto, tabla o tarjeta gráfica) en menos de 20 segundos por ejecución incremental.
        </div>
      </div>
    </div>

    <!-- Why not Excel -->
    <div class="card card-green" style="margin-top: 16px;">
      <div style="font-family:'Cascadia Code', monospace; font-size:8.5pt; color:#2CE59B; font-weight:700; letter-spacing:1.2px; margin-bottom:6px;">
        ¿POR QUÉ DUCKDB EN LUGAR DE EXCEL?
      </div>
      <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px; font-size:8.8pt; color:#CBD5E1; line-height:1.4;">
        <div><strong style="color:#F4F7FA;">SQL columnar real:</strong><br/>Consultas sobre cientos de miles de turnos en milisegundos.</div>
        <div><strong style="color:#F4F7FA;">Un solo archivo:</strong><br/>Sin servidores, sin Docker ni costos de infraestructura para empezar.</div>
        <div><strong style="color:#F4F7FA;">Auditabilidad total:</strong><br/>Cada cifra sale de un query reproducible, nunca de un copy-paste manual.</div>
      </div>
    </div>
  </div>
  <div class="footer">
    <span><strong>TIBUMÉTRICO</strong> · BLUEPRINT SISTEMA</span>
    <span>PÁGINA 2 DE 5</span>
  </div>
</section>

<!-- ==================== PÁGINA 3: ESTRUCTURA + PIPELINE.PY ==================== -->
<section class="page">
  <div class="grid-overlay"></div>
  <div class="glow-bottom"></div>
  <div class="content">
    <div class="header-bar">
      <div class="eyebrow"><span class="eyebrow-dot"></span>IMPLEMENTACIÓN BASE</div>
      <div class="page-tag">SECCIÓN 02 · CÓDIGO</div>
    </div>

    <h2 class="section-title">Estructura de proyecto y <code style="color:#00E5FF; font-size:20pt;">pipeline.py</code></h2>
    <p class="section-lead">
      Una separación mínima de 5 carpetas evita mezclar datos crudos, estado de ejecución y reportes finales.
    </p>

    <div class="code-box" style="margin-bottom: 10px;">
      <div class="code-bar">
        <span>árbol de carpetas recomendado</span>
        <span style="color:#00E5FF;">clean layout</span>
      </div>
      <pre class="code" style="font-size: 7.2pt; line-height: 1.32; padding: 8px 12px;"><span class="kw">proyecto_beisbol/</span>
├── <span class="fn">src/</span>
│   ├── pipeline.py          <span class="cm"># Orquestador de las 4 etapas</span>
│   └── notify_telegram.py   <span class="cm"># Despacho de resumen y alertas de error</span>
├── <span class="fn">cache/</span>                   <span class="cm"># JSON crudos por fecha (evita re-pegar a la API)</span>
├── <span class="fn">state/</span>                   <span class="cm"># Checkpoint de última corrida exitosa (last_run.json)</span>
├── <span class="fn">db/</span>                      <span class="cm"># Archivo .duckdb analítico + respaldos diarios</span>
└── <span class="fn">output/</span>                  <span class="cm"># CSV/JSON/PNG generados para web o redes</span></pre>
    </div>

    <div class="code-box">
      <div class="code-bar">
        <span>src/pipeline.py</span>
        <span style="color:#2CE59B;">Python 3.11+ · DuckDB</span>
      </div>
      <pre class="code" style="font-size: 6.2pt; line-height: 1.27; padding: 9px 12px;"><span class="kw">from</span> pathlib <span class="kw">import</span> Path
<span class="kw">import</span> json, time, duckdb, requests

DB_PATH = Path(<span class="st">"db/beisbol.duckdb"</span>)
CACHE_DIR = Path(<span class="st">"cache"</span>)

<span class="kw">def</span> <span class="fn">extraer_api_con_cache</span>(fecha: <span class="ty">str</span>, url: <span class="ty">str</span>) -> <span class="ty">dict</span>:
    <span class="st">"""Etapa 1: descarga solo si no existe caché local para esa fecha."""</span>
    CACHE_DIR.mkdir(parents=<span class="kw">True</span>, exist_ok=<span class="kw">True</span>)
    archivo = CACHE_DIR / <span class="st">f"{fecha}.json"</span>
    <span class="kw">if</span> archivo.exists():
        <span class="kw">return</span> json.loads(archivo.read_text(encoding=<span class="st">"utf-8"</span>))
    resp = requests.get(url, timeout=<span class="nu">20</span>)
    resp.raise_for_status()
    data = resp.json()
    tmp = archivo.with_suffix(<span class="st">".tmp"</span>)
    tmp.write_text(json.dumps(data, ensure_ascii=<span class="kw">False</span>), encoding=<span class="st">"utf-8"</span>)
    tmp.replace(archivo)  <span class="cm"># escritura atómica</span>
    <span class="kw">return</span> data

<span class="kw">def</span> <span class="fn">validar_esquema</span>(registros: <span class="ty">list</span>[<span class="ty">dict</span>]) -> <span class="ty">list</span>[<span class="ty">dict</span>]:
    <span class="st">"""Etapa 2: filtra registros incompletos (alineado con NOT NULL de pág. 4)."""</span>
    requeridos = (<span class="st">"game_pk"</span>, <span class="st">"season"</span>, <span class="st">"game_date"</span>, <span class="st">"game_type"</span>, <span class="st">"home_id"</span>, <span class="st">"away_id"</span>)
    <span class="kw">return</span> [r <span class="kw">for</span> r <span class="kw">in</span> registros <span class="kw">if</span> all(r.get(k) <span class="kw">is not None</span> <span class="kw">for</span> k <span class="kw">in</span> requeridos)]

<span class="kw">def</span> <span class="fn">persistir_duckdb_idempotente</span>(juegos: <span class="ty">list</span>[<span class="ty">dict</span>]) -> <span class="ty">int</span>:
    <span class="st">"""Etapa 3: re-ejecutar una fecha no genera filas duplicadas."""</span>
    <span class="kw">if not</span> juegos:
        <span class="kw">return</span> <span class="nu">0</span>
    <span class="kw">with</span> duckdb.connect(str(DB_PATH)) <span class="kw">as</span> con:
        filas = [(int(g[<span class="st">"game_pk"</span>]), int(g[<span class="st">"season"</span>]), g[<span class="st">"game_date"</span>],
                  g[<span class="st">"game_type"</span>], int(g[<span class="st">"home_id"</span>]), int(g[<span class="st">"away_id"</span>]),
                  int(g.get(<span class="st">"home_runs"</span>) <span class="kw">or</span> <span class="nu">0</span>), int(g.get(<span class="st">"away_runs"</span>) <span class="kw">or</span> <span class="nu">0</span>),
                  g.get(<span class="st">"status_code"</span>, <span class="st">""</span>)) <span class="kw">for</span> g <span class="kw">in</span> juegos]
        con.executemany(
            <span class="st">"""INSERT OR REPLACE INTO games
               (game_pk, season, game_date, game_type, home_id, away_id,
                home_runs, away_runs, status_code)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"""</span>, filas)
    <span class="kw">return</span> len(filas)

<span class="kw">def</span> <span class="fn">calcular_metricas</span>(fecha: <span class="ty">str</span>) -> <span class="ty">dict</span>:
    <span class="st">"""Etapa 4: lectura aislada (read_only=True) para reportes y alertas."""</span>
    <span class="kw">with</span> duckdb.connect(str(DB_PATH), read_only=<span class="kw">True</span>) <span class="kw">as</span> con:
        n_juegos, carreras = con.execute(
            <span class="st">"""SELECT COUNT(*), COALESCE(SUM(home_runs + away_runs), 0)
               FROM games WHERE game_date = ?"""</span>, [fecha]).fetchone()
    <span class="kw">return</span> {<span class="st">"fecha"</span>: fecha, <span class="st">"juegos"</span>: n_juegos, <span class="st">"carreras"</span>: carreras}

<span class="kw">if</span> __name__ == <span class="st">"__main__"</span>:
    <span class="cm"># Fecha fija como ejemplo simplificado (en producción puedes pasar --fecha con argparse)</span>
    t0 = time.perf_counter()
    raw = <span class="fn">extraer_api_con_cache</span>(<span class="st">"2026-12-27"</span>, <span class="st">"https://api.ejemplo/games"</span>)
    limpios = <span class="fn">validar_esquema</span>(raw.get(<span class="st">"games"</span>, []))
    <span class="fn">persistir_duckdb_idempotente</span>(limpios)
    res = <span class="fn">calcular_metricas</span>(<span class="st">"2026-12-27"</span>)
    print(<span class="st">f"[OK] {res} | SLA={time.perf_counter() - t0:.2f}s"</span>)</pre>
    </div>

    <div class="pill-row">
      <span class="tech-pill">Escritura atómica (.tmp → replace)</span>
      <span class="tech-pill">read_only=True en consultas</span>
      <span class="tech-pill">Cero credenciales hardcodeadas</span>
    </div>
  </div>
  <div class="footer">
    <span><strong>TIBUMÉTRICO</strong> · BLUEPRINT SISTEMA</span>
    <span>PÁGINA 3 DE 5</span>
  </div>
</section>

<!-- ==================== PÁGINA 4: ESQUEMA CONCEPTUAL DUCKDB ==================== -->
<section class="page">
  <div class="grid-overlay"></div>
  <div class="glow-top"></div>
  <div class="content">
    <div class="header-bar">
      <div class="eyebrow"><span class="eyebrow-dot"></span>MODELADO DE DATOS</div>
      <div class="page-tag">SECCIÓN 03 · DUCKDB DDL</div>
    </div>

    <h2 class="section-title">Esquema conceptual en DuckDB</h2>
    <p class="section-lead">
      Dos tablas bastan para construir el 80% de la analítica de béisbol: partidos (<code style="color:#00E5FF;">games</code>) y apariciones al plato (<code style="color:#00E5FF;">plate_appearances</code>) con llaves primarias compuestas.
    </p>

    <div class="code-box" style="margin-bottom: 10px;">
      <div class="code-bar">
        <span>sql/schema.sql</span>
        <span style="color:#00E5FF;">DDL idempotente</span>
      </div>
      <pre class="code" style="font-size: 7.0pt; line-height: 1.32; padding: 9px 12px;"><span class="cm">-- Tabla 1: nivel partido (una fila por juego oficial)</span>
<span class="kw">CREATE TABLE IF NOT EXISTS</span> <span class="fn">games</span> (
    game_pk      <span class="ty">BIGINT</span> <span class="kw">PRIMARY KEY</span>,
    season       <span class="ty">INTEGER</span> <span class="kw">NOT NULL</span>,
    game_date    <span class="ty">DATE</span>    <span class="kw">NOT NULL</span>,
    game_type    <span class="ty">VARCHAR</span> <span class="kw">NOT NULL</span>,   <span class="cm">-- 'R' regular, 'L' round robin, 'W' final</span>
    home_id      <span class="ty">INTEGER</span> <span class="kw">NOT NULL</span>,
    away_id      <span class="ty">INTEGER</span> <span class="kw">NOT NULL</span>,
    home_runs    <span class="ty">INTEGER</span> <span class="kw">DEFAULT</span> <span class="nu">0</span>,
    away_runs    <span class="ty">INTEGER</span> <span class="kw">DEFAULT</span> <span class="nu">0</span>,
    status_code  <span class="ty">VARCHAR</span>             <span class="cm">-- 'F', 'FR', 'FO', 'O'</span>
);

<span class="cm">-- Tabla 2: nivel turno (llave compuesta evita duplicar un turno al re-cargar)</span>
<span class="kw">CREATE TABLE IF NOT EXISTS</span> <span class="fn">plate_appearances</span> (
    game_pk          <span class="ty">BIGINT</span>  <span class="kw">NOT NULL</span>,
    ab_index         <span class="ty">INTEGER</span> <span class="kw">NOT NULL</span>,
    inning           <span class="ty">INTEGER</span> <span class="kw">NOT NULL</span>,
    is_top           <span class="ty">BOOLEAN</span> <span class="kw">NOT NULL</span>,
    batter_id        <span class="ty">INTEGER</span> <span class="kw">NOT NULL</span>,
    pitcher_id       <span class="ty">INTEGER</span> <span class="kw">NOT NULL</span>,
    batting_team_id  <span class="ty">INTEGER</span> <span class="kw">NOT NULL</span>,
    event_type       <span class="ty">VARCHAR</span>,
    outs_before      <span class="ty">INTEGER</span>,
    outs_after       <span class="ty">INTEGER</span>,
    rbi              <span class="ty">INTEGER</span> <span class="kw">DEFAULT</span> <span class="nu">0</span>,
    <span class="kw">PRIMARY KEY</span> (game_pk, ab_index)
);</pre>
    </div>

    <div class="code-box" style="margin-bottom: 10px;">
      <div class="code-bar">
        <span>sql/upsert_pattern.sql</span>
        <span style="color:#2CE59B;">INSERT OR REPLACE vs MERGE</span>
      </div>
      <pre class="code" style="font-size: 7.0pt; line-height: 1.32; padding: 9px 12px;"><span class="cm">-- Opción A: reemplazo directo ideal para cargas diarias completas</span>
<span class="kw">INSERT OR REPLACE INTO</span> <span class="fn">plate_appearances</span>
<span class="kw">SELECT</span> game_pk, ab_index, inning, is_top, batter_id, pitcher_id,
       batting_team_id, event_type, outs_before, outs_after, rbi
<span class="kw">FROM</span> staging_pa;

<span class="cm">-- Opción B: MERGE cuando necesitas controlar actualización selectiva</span>
<span class="kw">MERGE INTO</span> <span class="fn">games</span> <span class="kw">AS</span> target
<span class="kw">USING</span> staging_games <span class="kw">AS</span> src
<span class="kw">ON</span> target.game_pk = src.game_pk
<span class="kw">WHEN MATCHED THEN UPDATE SET</span>
    home_runs   = src.home_runs,
    away_runs   = src.away_runs,
    status_code = src.status_code
<span class="kw">WHEN NOT MATCHED THEN INSERT VALUES</span> (
    src.game_pk, src.season, src.game_date, src.game_type,
    src.home_id, src.away_id, src.home_runs, src.away_runs, src.status_code
);</pre>
    </div>

    <div class="card">
      <div style="font-family:'Cascadia Code', monospace; font-size:8.5pt; color:#00E5FF; font-weight:700; letter-spacing:1.2px; margin-bottom:8px;">
        BUENA PRÁCTICA DE INTEGRIDAD
      </div>
      <div style="font-size:9.3pt; color:#CBD5E1; line-height:1.5;">
        Antes de publicar cualquier número, valida la idempotencia con una prueba de dos pasadas:<br/>
        <code style="display:inline-block; margin-top:6px; padding:6px 10px; background:#070A0E; border:1px solid rgba(44,229,155,0.3); border-radius:6px; color:#2CE59B; font-size:8.2pt;">
          COUNT(*) antes de re-correr == COUNT(*) después de re-correr
        </code>
      </div>
    </div>
  </div>
  <div class="footer">
    <span><strong>TIBUMÉTRICO</strong> · BLUEPRINT SISTEMA</span>
    <span>PÁGINA 4 DE 5</span>
  </div>
</section>

<!-- ==================== PÁGINA 5: CHECKLIST + CIERRE ==================== -->
<section class="page">
  <div class="grid-overlay"></div>
  <div class="glow-top"></div>
  <div class="glow-bottom"></div>
  <div class="content">
    <div class="header-bar">
      <div class="eyebrow"><span class="eyebrow-dot"></span>PUESTA EN PRODUCCIÓN</div>
      <div class="page-tag">SECCIÓN 04 · CHECKLIST</div>
    </div>

    <h2 class="section-title">Checklist de producción e idempotencia</h2>
    <p class="section-lead">
      Antes de programar tu pipeline en cron o en el Programador de tareas de Windows, verifica estos 6 puntos.
    </p>

    <div class="check-list">
      <div class="check-item">
        <div class="check-box">✓</div>
        <div>
          <div class="check-title">1. Caché local por fecha</div>
          <div class="check-desc">Guarda cada respuesta de la API en <code style="color:#00E5FF;">cache/YYYY-MM-DD.json</code> con escritura atómica (archivo <code style="color:#94A3B8;">.tmp</code> → rename) para nunca dejar JSON truncados.</div>
        </div>
      </div>

      <div class="check-item">
        <div class="check-box">✓</div>
        <div>
          <div class="check-title">2. Validación antes de escribir</div>
          <div class="check-desc">Comprueba llaves no nulas, tipos numéricos y rangos básicos antes de abrir conexión de escritura en DuckDB.</div>
        </div>
      </div>

      <div class="check-item">
        <div class="check-box">✓</div>
        <div>
          <div class="check-title">3. Idempotencia verificada</div>
          <div class="check-desc">Ejecuta dos veces seguidas la misma fecha y confirma que el conteo de filas y los totales agregados no cambian.</div>
        </div>
      </div>

      <div class="check-item">
        <div class="check-box">✓</div>
        <div>
          <div class="check-title">4. Logs claros y codificación UTF-8</div>
          <div class="check-desc">Registra timestamp, etapa, filas procesadas y tiempo total. Fuerza UTF-8 en stdout/stderr si corres en Windows para evitar errores <code style="color:#94A3B8;">cp1252</code>.</div>
        </div>
      </div>

      <div class="check-item">
        <div class="check-box">✓</div>
        <div>
          <div class="check-title">5. Alertas de error en Telegram</div>
          <div class="check-desc">Envía notificación inmediata con el traceback resumido si una etapa falla, para enterarte antes de que salga el reporte público.</div>
        </div>
      </div>

      <div class="check-item">
        <div class="check-box">✓</div>
        <div>
          <div class="check-title">6. Respaldo automático de <code style="color:#2CE59B;">archivo.duckdb</code></div>
          <div class="check-desc">Copia <code style="color:#00E5FF;">archivo.duckdb</code> fuera de la carpeta de trabajo antes de migraciones o cambios de esquema. Nunca lo subas a Git.</div>
        </div>
      </div>
    </div>

    <div class="cta-panel">
      <div style="font-family:'Cascadia Code', monospace; font-size:8pt; color:#2CE59B; letter-spacing:2px; text-transform:uppercase; margin-bottom:6px;">
        SIGUIENTE PASO
      </div>
      <div class="cta-title">Explora los rankings y reportes en vivo</div>
      <div class="cta-sub">
        Este Blueprint resume el núcleo técnico que impulsa las tablas, expedientes y alertas diarias de Tibumétrico.
      </div>
      <div class="cta-url">tibumetrico.com</div>
      <div style="font-family:'Cascadia Code', monospace; font-size:8.5pt; color:#94A3B8; margin-top:10px;">
        X: <strong style="color:#00E5FF;">@tibumetricoIA</strong> · Instagram: <strong style="color:#2CE59B;">@tibumetrico</strong>
      </div>
    </div>
  </div>
  <div class="footer">
    <span><strong>TIBUMÉTRICO</strong> · BLUEPRINT SISTEMA</span>
    <span>PÁGINA 5 DE 5</span>
  </div>
</section>

</body>
</html>
'''


def main() -> None:
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(HTML_CONTENT, encoding="utf-8")

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 794, "height": 1123})
        page.goto(OUT_HTML.as_uri(), wait_until="networkidle")
        page.pdf(
            path=str(OUT_PDF),
            format="A4",
            print_background=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            prefer_css_page_size=True,
        )
        # Renderizar capturas de verificacion visual de las 5 paginas
        sections = page.locator("section.page")
        count = sections.count()
        for i in range(count):
            sections.nth(i).screenshot(path=str(PREVIEW_DIR / f"page_{i+1}.png"))
        browser.close()

    size_kb = OUT_PDF.stat().st_size / 1024.0
    print(f"[OK] PDF generado: {OUT_PDF} ({size_kb:.1f} KB, {count} secciones renderizadas)")


if __name__ == "__main__":
    main()
