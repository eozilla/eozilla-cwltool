import tomllib
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlretrieve

PROJECT_DIR = Path(__file__).resolve().parents[2]
CONFIG_FILE = PROJECT_DIR / "zensical.toml"

ROBOTO_BASE_URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/roboto"

DOWNLOADS = (
    {
        "name": "Roboto.ttf",
        "url": f"{ROBOTO_BASE_URL}/Roboto%5Bwdth,wght%5D.ttf",
    },
    {
        "name": "Roboto-Italic.ttf",
        "url": f"{ROBOTO_BASE_URL}/Roboto-Italic%5Bwdth,wght%5D.ttf",
    },
    {
        "name": "OFL.txt",
        "url": f"{ROBOTO_BASE_URL}/OFL.txt",
    },
)


def get_docs_dir(config_file: Path) -> Path:
    """Resolve the documentation directory from the Zensical configuration."""
    config_file = config_file.resolve()

    with config_file.open("rb") as fp:
        config = tomllib.load(fp)

    docs_dir = config["project"].get("docs_dir", "docs")

    return (config_file.parent / docs_dir).resolve()


def download_fonts(docs_dir: Path) -> None:
    """Download self-hosted Roboto assets unless already available."""
    font_dir = docs_dir / "assets" / "downloaded" / "fonts"
    font_dir.mkdir(parents=True, exist_ok=True)

    for item in DOWNLOADS:
        target = font_dir / item["name"]

        if target.exists():
            continue

        temporary_target = target.with_suffix(target.suffix + ".part")

        try:
            print(f"Downloading Roboto asset: {item['name']}")
            urlretrieve(item["url"], temporary_target)
            temporary_target.replace(target)
        except URLError as exc:
            raise RuntimeError(
                f"Could not download {item['name']} from {item['url']}. "
                "Check your network connection or place the file manually in "
                f"{font_dir}."
            ) from exc
        finally:
            temporary_target.unlink(missing_ok=True)


def main() -> None:
    """Prepare self-hosted font assets for the documentation build."""
    docs_dir = get_docs_dir(CONFIG_FILE)
    download_fonts(docs_dir)


if __name__ == "__main__":
    main()