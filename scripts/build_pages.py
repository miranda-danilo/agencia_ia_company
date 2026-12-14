from pathlib import Path
import shutil


ROOT = Path(__file__).resolve().parents[1]
PUBLIC_FILES = (
    "_headers",
    "_redirects",
    "android-chrome-192x192.png",
    "android-chrome-512x512.png",
    "apple-touch-icon.png",
    "favicon.ico",
    "favicon-16x16.png",
    "favicon-32x32.png",
    "index.html",
    "politica-de-cookies.html",
    "politica-de-privacidad.html",
    "robots.txt",
    "sitemap.xml",
    "site.webmanifest",
    "terminos-y-condiciones.html",
)


def build_pages(output_dir: Path) -> None:
    output_dir = Path(output_dir)
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True)

    for filename in PUBLIC_FILES:
        shutil.copy2(ROOT / filename, output_dir / filename)
    shutil.copytree(ROOT / "assets", output_dir / "assets")


if __name__ == "__main__":
    build_pages(ROOT / "dist")
