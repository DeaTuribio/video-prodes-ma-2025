# Vídeo Prodes Mata Atlântica 2025: código-fonte

Código que gera as animações do vídeo sobre o artigo *Séries temporais e inteligência artificial na semiautomatização do Prodes Mata Atlântica 2025*: versões horizontal (1920×1080) e vertical (1080×1920), em português e inglês, com ou sem legenda e narração.

Todas as cenas são desenhadas por código (Python + Cairo), quadro a quadro, e codificadas com o FFmpeg. Nenhuma imagem é gerada por IA.

## Estrutura

```
video/          cenas e montagem
  common.py       base: tamanho do quadro, cores, fontes, easing, textos, renderização
  i18n.py         tradução PT → EN de todos os textos da tela
  geodata.py      limite do bioma e projeção do mapa
  synth.py        imagens Sentinel-2 sintéticas (ilustrativas) do cubo
  s1_abertura.py  título, grade de tiles e 18 modelos regionais
  s2_cubo.py      cubo de dados e assinatura temporal (NDVI)
  s3_pipeline.py  as 7 etapas da pré-classificação
  s4_vetor.py     raster → polígono e revisão dos analistas
  s5_mapa.py      mapa com os polígonos reais do Prodes 2025 e contador de 402,37 km²
  s6_serie.py     série histórica 2001–2025
  s7_estados.py   variação por estado 2024 → 2025
  s8_final.py     remanescente, conclusão, créditos e logos
  music.py        trilha ambiente original, sintetizada do zero
  subs_tec.py     legendas técnicas PT e EN (.srt)
narracao/
  alinhar_narracao.py   sincroniza uma narração gravada (ex.: ElevenLabs) com as cenas
  narr.py, mix.py       narração com voz sintética local (Kokoro), opcional
preparacao/     scripts usados uma vez para preparar os dados (já processados em dados/)
dados/          limite do bioma (IBGE 2019), Prodes 2025 (GeoPackage) e logos
gerar_videos.sh roda tudo e gera os vídeos finais
```

## Como rodar

1. Instale **Python 3.10+**, **FFmpeg** e a biblioteca **Cairo**. No Windows, o mais simples é usar o WSL (Ubuntu): `sudo apt install ffmpeg libcairo2-dev fonts-inter`.
2. Instale os pacotes: `pip install -r requirements.txt`.
3. Instale a fonte **Inter** (usada em todos os textos).
4. Gere os vídeos:
   ```bash
   ./gerar_videos.sh                  # sem narração
   ./gerar_videos.sh narracao.mp3     # também monta as versões narradas
   ```
   Os vídeos ficam em `video/out/`. A renderização completa (4 versões) leva cerca de 15 a 30 minutos, dependendo do computador.

### Testar uma cena isolada

Dentro de `video/`:
```bash
python3 s5_mapa.py still                       # salva quadros de teste em stills/
ORIENT=v VLANG=en python3 s5_mapa.py still     # mesmo quadro, vertical e em inglês
SLOW=1.75 OUTDIR=cenas python3 s5_mapa.py      # renderiza só essa cena em vídeo
```

### Variáveis de ambiente

| Variável | Valores | Efeito |
|---|---|---|
| `SLOW` | `1.0`, `1.4`, `1.75`… | velocidade do vídeo (1.0 = 1min40s, 1.75 = 2min55s) |
| `ORIENT` | `v` | formato vertical 1080×1920 |
| `VLANG` | `en` | textos da tela em inglês |
| `OUTDIR` | pasta | onde salvar as cenas renderizadas |

Ao mudar `SLOW`, ajuste também `DUR` em `music.py` (100 × SLOW segundos).

## Narração

- **Roteiro:** os textos e tempos estão em `CUES` (`subs_tec.py`) e em `CUES` (`narracao/alinhar_narracao.py`).
- **Narração gravada (ElevenLabs ou voz humana):** `alinhar_narracao.py` corta o áudio nas pausas, transcreve cada trecho com Whisper (sherpa-onnx), junta os trechos nas 24 frases (lista `GROUPS`) e posiciona cada frase no tempo da sua cena. Se gravar uma narração nova, confira a transcrição que ele imprime e ajuste `GROUPS`. O modelo Whisper está no link indicado no topo do arquivo.

## Sobre os dados

- **Limite do bioma:** IBGE (2019), via pacote geobr.
- **Polígonos:** Prodes Mata Atlântica 2025 (INPE), arquivo `dados/Prodes2025.gpkg`.
- **Números dos gráficos:** valores do artigo (Tabelas 1 e 2, Figuras 4 e 5).
- **Imagens do cubo e da revisão** (`synth.py`) e **grade de tiles da abertura:** ilustrativas, não são cenas nem grade reais.
- **Música:** original, sintetizada por `music.py`, sem samples nem direitos de terceiros.

## Observação

A figura 3 do artigo (`dados/figura3_artigo.png`), usada só pelos scripts de `preparacao/`, não está no repositório porque o artigo ainda não foi apresentado. O resultado desses scripts já está em `dados/defor_pts.npy`, então os vídeos podem ser gerados sem ela.

Vídeo publicado em https://deaturibio.github.io/#videos
