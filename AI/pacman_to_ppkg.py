import hashlib
import io
import json
import os
import tarfile
import zipfile

try:
    import zstandard as zstd
except ImportError:
    zstd = None


def open_pacman_tar(pkg_path: str) -> tarfile.TarFile:
    """Ouvre un paquet Pacman (.pkg.tar.zst, .xz, .gz ou .tar)."""
    if pkg_path.endswith(".zst"):
        if zstd is None:
            raise RuntimeError("Installe le module 'zstandard' : pip install zstandard")
        with open(pkg_path, "rb") as f:
            dctx = zstd.ZstdDecompressor()
            decompressed = dctx.stream_reader(f).read()
        return tarfile.open(fileobj=io.BytesIO(decompressed), mode="r:")
    return tarfile.open(pkg_path, mode="r:*")


def parse_pkginfo(content: str) -> dict:
    """Parse le contenu du fichier .PKGINFO d'Arch Linux."""
    info = {}
    licenses = []
    for line in content.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = [part.strip() for part in line.split("=", 1)]
        if key == "license":
            licenses.append(val)
        else:
            info[key] = val

    info["licenses"] = ", ".join(licenses) if licenses else "Unknown"
    return info


def compute_sha256(file_path: str) -> str:
    """Calcule le hash SHA-256 d'un fichier."""
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def convert_pacman_to_ppkg(
    pacman_pkg_path: str,
    output_dir: str = "./dist",
    repo_json_path: str = "./repo.json",
    base_download_url: str = "https://example.com",
    install_path: str = "/",
    custom_commands: list = None,
):
    os.makedirs(output_dir, exist_ok=True)
    custom_commands = custom_commands or []

    with open_pacman_tar(pacman_pkg_path) as tar:
        # 1. Lire .PKGINFO
        try:
            pkginfo_member = tar.getmember(".PKGINFO")
        except KeyError:
            raise ValueError("Ce fichier ne contient pas de .PKGINFO (paquet Arch invalide).")

        pkginfo_raw = tar.extractfile(pkginfo_member).read().decode("utf-8", errors="replace")
        meta = parse_pkginfo(pkginfo_raw)

        name = meta.get("pkgname", "unknown-pkg")
        version = meta.get("pkgver", "1.0.0")
        zip_name = f"{name}-{version}.zip"
        zip_path = os.path.join(output_dir, zip_name)

        # 2. Créer le .zip sans les fichiers internes de Pacman
        pacman_internal_files = {".PKGINFO", ".BUILDINFO", ".MTREE", ".INSTALL"}

        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for member in tar.getmembers():
                clean_name = member.name.lstrip("./")
                if not clean_name or clean_name in pacman_internal_files:
                    continue

                if member.isfile():
                    file_bytes = tar.extractfile(member).read()
                    # Conserve les permissions exécutables Unix dans le ZIP
                    zinfo = zipfile.ZipInfo(clean_name)
                    zinfo.create_system = 3  # Unix
                    zinfo.external_attr = (member.mode & 0xFFFF) << 16
                    zf.writestr(zinfo, file_bytes)

    # 3. Calculer le SHA-256 du .zip généré
    sha256_hash = compute_sha256(zip_path)

    # 4. Construire l'entrée JSON au format PPKG
    ppkg_entry = {
        "name": name,
        "version": version,
        "description": meta.get("pkgdesc", ""),
        "author": meta.get("packager", "Arch Linux"),
        "download_url": f"{base_download_url.rstrip('/')}/{zip_name}",
        "license": meta.get("licenses", "Unknown"),
        "sha256": sha256_hash,
        "path": install_path,
        "custom_commands": custom_commands,
    }

    # 5. Ajouter ou mettre à jour dans repo.json
    repo_data = []
    if os.path.exists(repo_json_path):
        with open(repo_json_path, "r", encoding="utf-8") as f:
            try:
                repo_data = json.load(f)
            except json.JSONDecodeError:
                repo_data = []

    # Remplace l'entrée si le paquet existe déjà, sinon l'ajoute
    repo_data = [p for p in repo_data if p.get("name") != name]
    repo_data.append(ppkg_entry)

    with open(repo_json_path, "w", encoding="utf-8") as f:
        json.dump(repo_data, f, indent=4, ensure_ascii=False)

    print(f"Paquet converti : {zip_path}")
    print(f"SHA256          : {sha256_hash}")
    print(f"JSON mis à jour : {repo_json_path}")


if __name__ == "__main__":
    # Exemple d'utilisation
    convert_pacman_to_ppkg(
        pacman_pkg_path="htop-3.3.0-2-x86_64.pkg.tar.zst",
        output_dir="./out_ppkg",
        repo_json_path="./repo.json",
        base_download_url="https://mon-repo.fr",
        install_path="/",
    )
