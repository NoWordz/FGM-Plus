"""Publish stable FGM Plus Release assets with resumable CurseForge receipts."""
from dataclasses import dataclass
from hashlib import file_digest
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic, sleep
import tomllib
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from zipfile import ZipFile

AUTHOR_API = "https://minecraft.curseforge.com/api"
PUBLIC_SITE = "https://www.curseforge.com"
PUBLIC_API = f"{PUBLIC_SITE}/api/v1/mods"

TARGETS = Path(__file__).resolve().parents[1] / "versions" / "targets.json"

def store_changelog(body):
    # Supplemental releases repeat the bilingual layout under a new heading.
    sections = re.split(r"(?m)^##\s+", body.replace("\r\n", "\n"))
    english = []
    for section in sections:
        pair = re.split(r"(?m)^-{3,}[ \t]*$", section, maxsplit=1)
        if len(pair) == 2 and pair[1].strip():
            english.append(pair[1].strip())
    changelog = "\n\n".join(english)
    if not changelog:
        raise ValueError("GitHub Release has no English store changelog after the ---- separator")
    return changelog



PROJECTS = {"fgm-plus": ("NoWordz/FGM-Plus", 1733115)}
LOADERS = {"forge": "Forge", "fabric": "Fabric", "neoforge": "NeoForge"}


@dataclass
class Asset:
    name: str
    mod: str = "fgm-plus"


def targets():
    return {k: v for k, v in json.loads(TARGETS.read_text()).items()
            if isinstance(v, dict) and v.get("buildable")}


def supports(mc, constraint):
    def parts(value):
        return tuple(map(int, value.split(".")))
    bounds = re.fullmatch(r"(?:>=|\[)([0-9.]+)(?: <|,)([0-9.]+)\)?", constraint)
    if not bounds:
        raise ValueError(constraint)
    return parts(bounds[1]) <= parts(mc) < parts(bounds[2])


def metadata(path, spec, tag, notes):
    loader, mc = spec["loader"], spec["minecraft"]
    fabric = loader == "fabric"
    with ZipFile(path) as jar:
        if fabric:
            data = json.loads(jar.read("fabric.mod.json"))
            identity = data["id"], data["version"]
            deps = data["depends"]
            required = set(deps) - {"fabricloader", "java", "minecraft"}
            if "fabricloader" not in deps or not supports(mc, deps["minecraft"]):
                raise ValueError(path.name)
        else:
            descriptor = "neoforge.mods.toml" if loader == "neoforge" else "mods.toml"
            data = tomllib.loads(jar.read("META-INF/" + descriptor).decode())
            mod = data["mods"][0]
            version = mod["version"]
            if version == "${file.jarVersion}":
                manifest = jar.read("META-INF/MANIFEST.MF").decode()
                version = next(x.split(": ", 1)[1] for x in manifest.splitlines()
                               if x.startswith("Implementation-Version: "))
            identity = mod["modId"], version
            deps = {d["modId"]: d for d in data["dependencies"]["fgmplus"]
                    if d.get("mandatory") or d.get("type") == "required"}
            required = set(deps) - {loader, "minecraft"}
            if loader not in deps or not supports(mc, deps["minecraft"]["versionRange"]):
                raise ValueError(path.name)
    expected = {"female_gender_mod" if mc.startswith("26.") else "wildfire_gender"}
    if fabric:
        expected.add("fabric-api")
    if identity != ("fgmplus", tag[1:]) or required != expected:
        raise ValueError((path.name, identity, required))
    projects = ([("female-gender", 456319), ("fabric-api", 306612)] if fabric
                else [("female-gender-neoforge", 481655)])
    games = [mc] + (["26.1.1", "26.1.2"] if mc == "26.1" else [])
    return dict(displayName=LOADERS[loader] + "-" + tag, releaseType="release",
                gameVersionNames=games + [LOADERS[loader], "Client", "Server"],
                relations={"projects": [dict(slug=k, projectID=v, type="requiredDependency")
                                        for k, v in projects]},
                changelog=notes, changelogType="markdown")


def plans(tag, target, directory):
    if not re.fullmatch(r"v[0-9]+[.][0-9]+[.][0-9]+", tag):
        raise ValueError("Expected a stable vX.Y.Z tag")
    repo = PROJECTS["fgm-plus"][0]
    release = json.loads(subprocess.check_output(
        ["gh", "api", f"repos/{repo}/releases/tags/{tag}"]))
    if release["draft"] or release["prerelease"] or release["tag_name"] != tag:
        raise ValueError("Expected a published stable release")
    notes = store_changelog(release["body"])
    jars = {a["name"]: a["digest"] for a in release["assets"] if a["name"].endswith(".jar")}
    matrix = targets()
    expected = {f"fgmplus-{v['loader']}-{v['minecraft']}-{tag}.jar": k for k,v in matrix.items()}
    if not matrix or jars.keys() != expected.keys() or target not in ["all", *matrix]:
        raise ValueError((target, jars.keys(), expected.keys()))
    subprocess.run(["gh", "release", "download", tag, "-R", repo, "-p", "*.jar",
                    "-D", str(directory)], check=True)
    for name, key in expected.items():
        path = directory / name
        with path.open("rb") as stream:
            digest = file_digest(stream, "sha256").hexdigest()
        if jars[name] != "sha256:" + digest:
            raise ValueError(name)
        payload = metadata(path, matrix[key], tag, notes)
        if target in ("all", key):
            report(f"1733115 {name} {payload}")
            yield Asset(name), path, digest, payload


def version_ids(names, types, versions):
    categories = {item["id"]: item["slug"] for item in types}
    games, environment = names[:-3], names[-2:]
    game_types = ["minecraft-" + "-".join(mc.split(".")[:2]) for mc in games]
    slugs = [*game_types, "modloader", *("environment" for _ in environment)]
    ids = []
    for name, slug in zip(names, slugs, strict=True):
        matches = [item["id"] for item in versions
                   if item["name"] == name and categories.get(item["gameVersionTypeID"]) == slug]
        if len(matches) != 1:
            raise ValueError(f"CurseForge version category {slug!r} has no unique match for {name!r}")
        ids.append(matches[0])
    return ids


def fetch_json(url, token=None, *, user_agent="FGMPlus-CurseForge-Publisher/1.0"):
    request = Request(url, headers={"User-Agent": user_agent})
    if token:
        request.add_unredirected_header("X-Api-Token", token)
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def public_files(project):
    page = 0
    seen = 0
    while True:
        response = fetch_json(f"{PUBLIC_API}/{project}/files?pageIndex={page}&pageSize=50")
        records = response["data"]
        yield from records
        page += 1
        seen += len(records)
        if not records or seen >= response["pagination"]["totalCount"]:
            return


def check_public_file(project, path, digest, payload, record, *, check_bytes):
    if (record["fileName"] != path.name or record["displayName"] != payload["displayName"]
            or record["releaseType"] != 1
            or not set(payload["gameVersionNames"]).issubset(record["gameVersions"])):
        raise ValueError(f"CurseForge file {record['id']} has different metadata for {path.name}")
    relation_url = f"{PUBLIC_API}/{project}/files/{record['id']}/dependencies"
    relations = fetch_json(relation_url)["data"]
    required = {entry["id"] for entry in relations if entry["type"] == "RequiredDependency"}
    expected = {entry["projectID"] for entry in payload["relations"]["projects"]}
    if expected != required:
        raise ValueError(f"CurseForge file {record['id']} has different required dependencies for {path.name}")
    if check_bytes:
        url = f"{PUBLIC_API}/{project}/files/{record['id']}/download"
        with urlopen(url, timeout=60) as response:
            existing_digest = file_digest(response, "sha256").hexdigest()
        if digest != existing_digest:
            raise ValueError(f"CurseForge file {record['id']} has different bytes for {path.name}")


class UploadRejected(ValueError):
    """The server returned a client error before accepting the file."""


def upload(project, path, payload, token):
    # Keep the credential out of process arguments and restrict the POST to the author endpoint.
    curl_config = f"header = {json.dumps('X-Api-Token: ' + token)}\n"
    metadata_file = path.parent / "curseforge-metadata.json"
    metadata_file.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    result = subprocess.run([
        "curl", "--silent", "--show-error", "--max-time", "240",
        "--config", "-", "--write-out", "\n%{http_code}",
        "--form", f'metadata=<"{metadata_file}";type=application/json',
        "--form", f'file=@"{path}";type=application/java-archive',
        f"{AUTHOR_API}/projects/{project}/upload-file",
    ], input=curl_config, encoding="utf-8", capture_output=True, check=False)
    if result.returncode:
        raise ValueError(f"Upload result unknown for {path.name}. Check CurseForge before retrying (curl {result.returncode})")
    body, _, status = result.stdout.rpartition("\n")
    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        data = {}
    if status not in {"200", "201"} or not isinstance(data, dict) or not isinstance(data.get("id"), int):
        error = data.get("errorMessage", "") if isinstance(data, dict) else ""
        message = f"CurseForge upload failed for {path.name} (HTTP {status}) {error}"
        if status.isdigit() and 400 <= int(status) < 500:
            raise UploadRejected(message.replace(token, "[redacted]"))
        raise ValueError((message + ". Check the upload status before retrying.").replace(token, "[redacted]"))
    return data["id"]


def report(message):
    print(message, flush=True)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as output:
            print(message, file=output)


def file_link(asset, file_id):
    return f"[{asset.name}]({PUBLIC_SITE}/minecraft/mc-mods/{asset.mod}/files/{file_id})"


def save_receipt(receipt, submitted):
    if receipt:
        update = receipt.with_suffix(".tmp")
        update.write_text(json.dumps(submitted, indent=2) + "\n", encoding="utf-8")
        update.replace(receipt)


def publish(plans, token, wait_seconds, receipt, dry_run=False):
    submitted = json.loads(receipt.read_text(encoding="utf-8")) if receipt and receipt.exists() else {}
    save_receipt(receipt, submitted)
    types = fetch_json(f"{AUTHOR_API}/game/version-types", token)
    versions = fetch_json(f"{AUTHOR_API}/game/versions", token)
    files = {}
    for mod in dict.fromkeys(asset.mod for asset, *_ in plans):
        _, project = PROJECTS[mod]
        files[mod] = {item["fileName"]: item for item in public_files(project)}

    pending = []
    prepared = []
    for asset, path, digest, payload in plans:
        _, project = PROJECTS[asset.mod]
        ids = version_ids(payload["gameVersionNames"], types, versions)
        key = f"{project}/{path.name}"
        if record := files[asset.mod].get(path.name):
            check_public_file(project, path, digest, payload, record, check_bytes=True)
            report(f"- Already public: {file_link(asset, record['id'])}")
        elif previous := submitted.get(key):
            if previous["sha256"] != digest:
                raise ValueError(f"GitHub asset changed after CurseForge submission: {path.name}")
            if previous["id"] is None:
                raise ValueError(f"The previous upload outcome for {path.name} is unknown. "
                                 "Check the CurseForge dashboard before resubmitting.")
            pending.append((asset, path, digest, payload, project, previous["id"]))
            report(f"- Previously submitted: {file_link(asset, previous['id'])}")
        else:
            body = {**payload, "gameVersions": ids}
            del body["gameVersionNames"]
            if not body["relations"]["projects"]:
                del body["relations"]
            prepared.append((asset, path, digest, payload, project, body))

    if dry_run:
        report(f"Validated {len(plans)} targets. No files submitted.")
        return

    for asset, path, digest, payload, project, body in prepared:
        key = f"{project}/{path.name}"
        submitted[key] = {"id": None, "sha256": digest}
        save_receipt(receipt, submitted)
        try:
            file_id = upload(project, path, body, token)
        except UploadRejected:
            del submitted[key]
            save_receipt(receipt, submitted)
            raise
        submitted[key]["id"] = file_id
        save_receipt(receipt, submitted)
        report(f"- Submitted: {file_link(asset, file_id)}")
        pending.append((asset, path, digest, payload, project, file_id))

    deadline = monotonic() + wait_seconds
    while pending:
        remaining = []
        for asset, path, digest, payload, project, file_id in pending:
            try:
                record = fetch_json(f"{PUBLIC_API}/{project}/files/{file_id}")["data"]
            except HTTPError as error:
                if error.code != 404:
                    raise
                record = None
            if record is None:
                remaining.append((asset, path, digest, payload, project, file_id))
            else:
                check_public_file(project, path, digest, payload, record, check_bytes=True)
                report(f"- Public and metadata verified: {file_link(asset, file_id)}")
        pending = remaining
        delay = min(15, deadline - monotonic())
        if not pending or delay <= 0:
            break
        sleep(delay)
    for asset, _, _, _, _, file_id in pending:
        report(f"- Awaiting public visibility: {file_link(asset, file_id)}")
    if pending:
        print(f"::warning::{len(pending)} submissions awaiting approval, public verification pending")
        report("\nCheck the listed file IDs for approval. Re-run this same workflow run to recheck submissions.")


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        batch = list(plans(os.environ["TAG"], os.getenv("TARGET") or "all", Path(directory)))
        token = os.environ["CURSEFORGE_TOKEN"]
        if not token:
            raise ValueError("Missing CURSEFORGE_TOKEN")
        publish(batch, token, 45, Path(os.environ["RECEIPT"]), os.environ["DRY_RUN"] != "false")
