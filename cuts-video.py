import subprocess
import sys
from pathlib import Path
import shutil

# Configurações
SEGMENT_SECONDS = 59
# Extensões de vídeo comuns; ajuste se precisar
VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".mkv", ".avi", ".webm"}

def has_ffmpeg():
    return shutil.which("ffmpeg") is not None

def split_video(input_path: Path, out_root: Path, segment_seconds: int = SEGMENT_SECONDS):
    stem = input_path.stem
    ext = input_path.suffix  # preserva a extensão
    out_dir = out_root / stem
    out_dir.mkdir(parents=True, exist_ok=True)

    # Padrão de saída: NOME_(001).ext
    # Usamos o muxer "segment" com stream copy para não perder qualidade.
    # Observação: Com -c copy os cortes alinham em keyframes (pode variar levemente da duração alvo).
    output_pattern = str(out_dir / f"{stem}_(%03d){ext}")

    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel", "warning",
        "-i", str(input_path),
        "-map", "0",              # copia todas as trilhas
        "-c", "copy",             # stream copy (sem re-encode => mesma qualidade)
        "-f", "segment",
        "-segment_time", str(segment_seconds),
        "-reset_timestamps", "1",
        # Para MP4, ajuda no playback imediato (opcional, ignorado por outros contêineres):
        "-movflags", "+faststart",
        output_pattern
    ]

    print(f"➤ Cortando: {input_path.name}")
    subprocess.run(cmd, check=True)
    print(f"  ✓ Saída: {out_dir}")

def main():
    if len(sys.argv) < 2:
        print("Uso: python split_videos.py <diretorio_de_videos> [diretorio_de_saida]")
        sys.exit(1)

    in_dir = Path(sys.argv[1]).expanduser().resolve()
    out_root = Path(sys.argv[2]).expanduser().resolve() if len(sys.argv) >= 3 else in_dir

    if not in_dir.exists() or not in_dir.is_dir():
        print(f"Erro: diretório inválido: {in_dir}")
        sys.exit(1)

    if not has_ffmpeg():
        print("Erro: ffmpeg não encontrado no PATH. Instale e tente novamente.")
        print("macOS (Homebrew): brew install ffmpeg")
        sys.exit(1)

    videos = sorted([p for p in in_dir.iterdir() if p.is_file() and p.suffix.lower() in VIDEO_EXTS])
    if not videos:
        print("Nenhum arquivo de vídeo encontrado nesse diretório.")
        sys.exit(0)

    out_root.mkdir(parents=True, exist_ok=True)
    for vid in videos:
        try:
            split_video(vid, out_root, SEGMENT_SECONDS)
        except subprocess.CalledProcessError as e:
            print(f"Falha ao processar {vid.name}: {e}")

if __name__ == "__main__":
    main()
