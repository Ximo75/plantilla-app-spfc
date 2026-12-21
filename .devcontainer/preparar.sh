#!/usr/bin/env bash
# Se ejecuta una vez al crear el codespace: instala las IA de terminal y el navegador para la IA.
set -e
cp -n .env.example .env || true
# OpenCode (gratis con sus modelos Zen) — https://opencode.ai
curl -fsSL https://opencode.ai/install | bash || echo "AVISO: no se pudo instalar OpenCode"
# Claude Code (necesita plan de pago de Claude) — https://claude.com/claude-code
npm install -g @anthropic-ai/claude-code || echo "AVISO: no se pudo instalar Claude Code"
# Navegador sin pantalla para que la IA compruebe la aplicación (Playwright)
npx -y -p @playwright/mcp@0.0.88 playwright install --with-deps chromium || echo "AVISO: no se pudo instalar Chromium: la IA no podrá mirar la pantalla"
echo "Listo. Escriba: opencode   (o claude, si tiene plan de pago)"
