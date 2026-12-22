# Projeto de pesquisa

Site estático (GitHub Pages) com o projeto de pesquisa para o mestrado em Artes Visuais (Poéticas Visuais), IA/Unicamp.

- `index.html` — projeto (versão web) + link para `docs/projeto-pesquisa.pdf`
- `desdobramentos.html` — desdobramentos recentes (vídeos e fotos)
- `assets/` — CSS, JS (lightbox), fontes (Fira Sans, self-hosted), imagens, `media/<tópico>/` (gerado)
- `content/desdobramentos.json` — tópicos da página de desdobramentos (texto, mídia destaque, galeria)
- `scripts/build.py` — processa as mídias (ffmpeg) e gera `desdobramentos.html`; ver `--help` no topo do arquivo
- `scripts/release.sh` — bump de versão SemVer + tag

## Versionamento

[SemVer](https://semver.org/lang/pt-BR/) para o conteúdo do site: `MAJOR` reestruturação, `MINOR` conteúdo/páginas novas, `PATCH` correções. Versão em `VERSION`, histórico em `CHANGELOG.md`, tags `vX.Y.Z`. Commits no padrão Conventional Commits.

## Publicar

Settings → Pages → Deploy from branch → `main` / root.

Limites: arquivo ≤ 100 MB; repositório idealmente < 1 GB.

## Atualizar desdobramentos

1. Edite `content/desdobramentos.json` (textos separados por linha em branco; `"alt"`/`"caption"` opcionais nas mídias).
2. `python3 scripts/build.py --source "/caminho/Obras"` (mídias já processadas são puladas) ou `--html-only`.
3. Não edite `desdobramentos.html` à mão: é gerado de `scripts/desdobramentos.template.html`.
