# Projeto de pesquisa

Site estático (GitHub Pages) com o projeto de pesquisa para o mestrado em Artes Visuais (Poéticas Visuais), IA/Unicamp.

- `index.html` — projeto (versão web) + link para `docs/projeto-pesquisa.pdf`
- `desdobramentos.html` — desdobramentos recentes (vídeos e fotos)
- `assets/` — CSS, fontes (Fira Sans, self-hosted), vídeos, imagens
- `scripts/encode-video.sh` — gera MP4 (H.264/AAC) + WebM + poster com ffmpeg
- `scripts/release.sh` — bump de versão SemVer + tag

## Versionamento

[SemVer](https://semver.org/lang/pt-BR/) para o conteúdo do site: `MAJOR` reestruturação, `MINOR` conteúdo/páginas novas, `PATCH` correções. Versão em `VERSION`, histórico em `CHANGELOG.md`, tags `vX.Y.Z`. Commits no padrão Conventional Commits.

## Publicar

Settings → Pages → Deploy from branch → `main` / root.

Limites: arquivo ≤ 100 MB; repositório idealmente < 1 GB.
