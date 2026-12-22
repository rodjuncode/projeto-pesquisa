#!/usr/bin/env bash
# Uso: scripts/release.sh X.Y.Z   (árvore limpa; CHANGELOG.md já com a seção [X.Y.Z])
set -euo pipefail
v="${1:?versão semver, ex.: 0.2.0}"
[[ "$v" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "versão inválida"; exit 1; }
cd "$(dirname "$0")/.."
[[ -z "$(git status --porcelain)" ]] || { echo "árvore suja"; exit 1; }
grep -q "^## \[$v\]" CHANGELOG.md || { echo "falta seção [$v] no CHANGELOG.md"; exit 1; }
echo "$v" > VERSION
git commit -am "chore(release): v$v"
git tag -a "v$v" -m "v$v"
echo "Pronto. Publique com: git push origin main --follow-tags"
