[简体中文](README.md) | [English](README_EN.md)

<p align="center">
  <img src="https://media.forgecdn.net/attachments/description/null/description_4e106d4d-9c97-43a8-961f-26a636569c86.jpg" alt="FGM Plus banner" />
</p>
<h1 align="center">FGM Plus</h1>
<p align="center"><em>Real bust scaling, per-player shaping and custom hurt sounds for Wildfire's Female Gender Mod.</em></p>

<p align="center">
  <a href="https://github.com/NoWordz/FGM-Plus/releases/latest"><strong>Download</strong></a> ·
  <a href="CHANGELOG.md">Changelog</a>
</p>

## What it is

FGM Plus adds adjustable bust geometry, a per-player Shape Studio and custom hurt sounds to Wildfire's Female Gender Mod (FGM). [Female Gender Mod](https://modrinth.com/mod/female-gender)

## [v1.8.0](https://github.com/NoWordz/FGM-Plus/releases/tag/v1.8.0)

- Fixed missing back faces and skin showing above iron chestplates. Custom armor textures may use a different neckline.
- Fixed custom shapes in Epic Fight combat mode. Tested on Forge 1.20.1 with Epic Fight 20.15.5 and NeoForge 1.21.1 with 21.18.0.
- Restored shape sync on NeoForge 1.21.1 dedicated servers and Fabric 26.1 through 26.2. For multiplayer, update FGM Plus to v1.8.0 on the server and all participating clients.

## Features

- **Real bust scaling** changes the model's geometry up to a 500% readout by default.
- **Shape Studio** opens from FGM's wardrobe. Adjust three-axis scale, perkiness, position and roundness with a live preview.
- **Roundness** reshapes the bust across skin, jacket, armor and glint while retaining FGM's physics.
- **Cleavage bridge** reduces the center gap at high roundness on supported builds. Toggle it in Shape Studio.
- **Anti-clipping** flattens the back of the bust to reduce clipping through the torso.
- **Wider sliders and custom hurt sounds** let you set your own range limits and play sounds from a local folder.

## Compatibility

| Minecraft | Loader | Female Gender Mod (required) | Java |
| --- | --- | --- | --- |
| 26.3 | Fabric 0.19.5+ | 5.0.0+mc26.3-fabric | 25 |
| 26.2 | Fabric 0.19.5+ | 5.0.0+mc26.2-fabric | 25 |
| 26.1–26.1.2 | Fabric 0.19.5+ | 5.0.0+mc26.1-fabric | 25 |
| 1.21.11 | Fabric | 5.0.0-Beta.3+1.21.11 | 21 |
| 1.21.1 | Fabric | 3.2.1+1.21 (Fabric) | 21 |
| 1.21.1 | NeoForge | 3.2.2 (NeoForge) | 21 |
| 1.20.1 | Forge | 1.20.1-3.1 (Forge) | 17 |

Install the matching FGM Plus and FGM JARs in your client's `mods/` folder. On Fabric, also install Fabric API for your Minecraft version. Use the same FGM Plus 26.1 JAR on Minecraft 26.1 through 26.1.2. [FGM Plus downloads](https://github.com/NoWordz/FGM-Plus/releases/latest)

**For NeoForge 1.21.1**, use `Female-Gender-Mod-neoforge-1.21-3.2.2.jar`. The `1.21` in the filename also covers 1.21.1. [CurseForge](https://www.curseforge.com/minecraft/mc-mods/female-gender-neoforge/files/5579007) · [Modrinth](https://modrinth.com/mod/female-gender/version/3.2.2)

## Configuration

- **Forge 1.20.1** stores slider limits in `config/fgmplus/fgmplus.toml`.
- **Fabric and NeoForge** store slider limits in `config/fgmplus/fgmplus.json`.
- Player shapes are stored in `config/fgmplus/shapes/`.

## Known limitations

- On Fabric 26.2, if rounded models show black patches with Iris, Photon and 3D Skin Layers, enable **Iris Compatibility Mode** in 3D Skin Layers. You can also set `"irisCompatibilityMode": true` in `config/skinlayers.json` while the game is closed.
- Black shading has also been reported with some Iris and Sodium setups on NeoForge 1.21.1.

## FAQ

**Do I need it on the server?** A client installation is enough to see your own shape. For multiplayer shape sync, install both FGM and FGM Plus on the server and on each client that should see synced shapes.

**Where do hurt sounds go?** Put `.ogg` files in `config/fgmplus/sounds/`. You can open the folder from Shape Studio.

**Why does the slider go past 100%?** FGM Plus widens the size range and keeps FGM's percentage scale. The default `bustSizeMax` of 4.0 displays as 500%.

## Building from source

`versions/targets.json` declares the target matrix. Build the Gradle project in `platforms/<mc>-<loader>/` with its wrapper and the Java version in the table. The JAR goes to `build/libs/` inside that project.

```bash
python tools/verify_targets.py
cd platforms/26.2-fabric
./gradlew build
```

On Windows PowerShell, use `.\gradlew.bat build`. Run `bash tools/build_all.sh` from the repository root in Git Bash to build the full matrix. Run `bash tools/collect_jars.sh` to collect the JARs in `dist/<version>/`.

## Credits

- FGM Plus is a fork of Female Plastic Surgery by Rinko1231 (GPLv3). [Original project](https://github.com/Rinko1231/Female-Plastic-Surgery-for-WFG)
- Thanks to XyOfficial977 for contributing to the Fabric 26.2 and 26.3 ports. [26.2 port PR](https://github.com/NoWordz/FGM-Plus/pull/1) · [26.3 port PR](https://github.com/NoWordz/FGM-Plus/pull/2)

## License

Released under GPLv3. [License text](LICENSE)
