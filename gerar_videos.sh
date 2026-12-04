#!/usr/bin/env bash
# Gera todas as versões do vídeo Prodes Mata Atlântica 2025.
# Uso:  ./gerar_videos.sh                 (sem narração)
#       ./gerar_videos.sh narracao.mp3    (também monta as versões narradas)
set -euo pipefail
cd "$(dirname "$0")/video"
export SLOW=1.75                       # fator de lentidão (1.0 = 1min40s; 1.75 = 2min55s)
JOBS=${JOBS:-2}                        # cenas renderizadas em paralelo
SCENES="s1_abertura s2_cubo s3_pipeline s4_vetor s5_mapa s6_serie s7_estados s8_final"
mkdir -p out

render () {   # $1 = pasta de saída, demais variáveis via ambiente
  for s in $SCENES; do echo "$s"; done | xargs -P "$JOBS" -I{} sh -c "OUTDIR=$1 python3 {}.py"
}
echo ">> Renderizando cenas (pode levar vários minutos)"
render scenes_h_pt
VLANG=en render scenes_h_en
ORIENT=v render scenes_v_pt
ORIENT=v VLANG=en render scenes_v_en

echo ">> Música e legendas"
python3 music.py                       # gera music_raw.wav na duração certa (ajuste DUR em music.py se mudar SLOW)
ffmpeg -y -loglevel error -i music_raw.wav -af "loudnorm=I=-24:TP=-3:LRA=11" -ar 44100 -c:a aac -b:a 192k music.m4a
python3 subs_tec.py                    # gera out/Prodes_MA_2025_legendas_tecnicas_PT.srt e _EN.srt

concat () {   # $1 = pasta de cenas, $2 = arquivo final
  : > lista.txt
  for i in 1 2 3 4 5 6 7 8; do echo "file '$1/s${i}_txt.mp4'" >> lista.txt; done
  ffmpeg -y -loglevel error -f concat -safe 0 -i lista.txt -c copy video_sem_som.mp4
  ffmpeg -y -loglevel error -i video_sem_som.mp4 -i music.m4a -map 0:v -map 1:a -c copy -movflags +faststart "$2"
}
concat scenes_h_pt out/Prodes_MA_2025_PT.mp4
concat scenes_h_en out/Prodes_MA_2025_EN.mp4
concat scenes_v_pt out/Prodes_MA_2025_vertical_PT.mp4
concat scenes_v_en out/Prodes_MA_2025_vertical_EN.mp4

H_ST="FontName=Inter,FontSize=12,PrimaryColour=&H00F0F4F4,OutlineColour=&H30101A16,BorderStyle=3,Outline=6,Shadow=0,MarginV=14"
V_ST="FontName=Inter,FontSize=7,PrimaryColour=&H00F0F4F4,OutlineColour=&H30101A16,BorderStyle=3,Outline=3,Shadow=0,MarginV=28"
burn () {     # $1 vídeo, $2 legenda, $3 estilo, $4 saída
  ffmpeg -y -loglevel error -i "$1" -vf "subtitles=$2:force_style='$3'" -c:v libx264 -preset veryfast -crf 18 \
         -pix_fmt yuv420p -c:a copy -movflags +faststart "$4"
}
burn out/Prodes_MA_2025_PT.mp4 out/Prodes_MA_2025_legendas_tecnicas_PT.srt "$H_ST" out/Prodes_MA_2025_PT_legenda.mp4
burn out/Prodes_MA_2025_EN.mp4 out/Prodes_MA_2025_legendas_tecnicas_EN.srt "$H_ST" out/Prodes_MA_2025_EN_legenda.mp4
burn out/Prodes_MA_2025_vertical_PT.mp4 out/Prodes_MA_2025_legendas_tecnicas_PT.srt "$V_ST" out/Prodes_MA_2025_vertical_PT_legenda.mp4
burn out/Prodes_MA_2025_vertical_EN.mp4 out/Prodes_MA_2025_legendas_tecnicas_EN.srt "$V_ST" out/Prodes_MA_2025_vertical_EN_legenda.mp4

if [ "${1:-}" != "" ]; then
  echo ">> Narração"
  NARR="$(realpath "$1")"
  (cd ../narracao && python3 alinhar_narracao.py "$NARR" "$SLOW")
  ffmpeg -y -loglevel error -i ../narracao/narracao_alinhada.wav -i music.m4a -filter_complex \
    "[0:a]aresample=44100,highpass=f=60,loudnorm=I=-16:TP=-1.5:LRA=9,aformat=channel_layouts=stereo,asplit=2[v][sc];\
     [1:a]volume=1.5[m];[m][sc]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=700[md];\
     [md][v]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.9[out]" \
    -map "[out]" -c:a aac -b:a 192k mix_narracao.m4a
  for v in PT PT_legenda vertical_PT vertical_PT_legenda; do
    ffmpeg -y -loglevel error -i out/Prodes_MA_2025_$v.mp4 -i mix_narracao.m4a -map 0:v -map 1:a -c copy -shortest \
           -movflags +faststart out/Prodes_MA_2025_${v}_narrado.mp4
  done
fi
echo ">> Pronto! Vídeos em video/out/"
