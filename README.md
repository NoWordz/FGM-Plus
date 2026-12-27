[简体中文](README.md) | [English](README_EN.md)

<p align="center">
  <img src="https://media.forgecdn.net/attachments/description/null/description_4e106d4d-9c97-43a8-961f-26a636569c86.jpg" alt="FGM Plus 横幅" />
</p>
<h1 align="center">FGM Plus</h1>
<p align="center"><em>为 Wildfire 的女性性别模组增加胸部模型缩放、独立造型和自定义受伤音效。</em></p>

<p align="center">
  <a href="https://github.com/NoWordz/FGM-Plus/releases/latest"><strong>下载</strong></a> ·
  <a href="CHANGELOG.md">更新日志</a>
</p>

## 这是什么

FGM Plus 是 Wildfire 的女性性别模组（FGM）的附属模组。它增加了胸部模型缩放、每位玩家独立的造型工作室和自定义受伤音效。[女性性别模组](https://modrinth.com/mod/female-gender)

## [v1.8.0](https://github.com/NoWordz/FGM-Plus/releases/tag/v1.8.0)

- 修复模型背面缺面和铁胸甲上沿露出皮肤的问题。自定义护甲材质的领口位置可能不同。
- 修复 Epic Fight 战斗模式下的造型显示。已在 Forge 1.20.1（Epic Fight 20.15.5）和 NeoForge 1.21.1（21.18.0）实测。
- 修复 NeoForge 1.21.1 独立服和 Fabric 26.1–26.2 的联机造型同步。联机时请将服务端和各客户端的 FGM Plus 一起更新到 v1.8.0。

## 主要功能

- **模型缩放**直接调整胸部模型大小，默认上限在 FGM 中显示为 500%。
- **造型工作室**可从 FGM 的衣橱打开。支持三轴缩放、上翘角度、位置和圆度调整，并能实时预览。
- **圆度**同时调整皮肤、外套、盔甲和附魔光效的胸部造型，保留 FGM 的物理效果。
- **中央衔接**可在支持的版本中减小高圆度时的中央缝隙，在造型工作室里可以开关。
- **防穿模**压平胸部模型后侧，减少穿出躯干背面的情况。
- **滑条范围和受伤音效**支持自定义滑条上下限，并从本地文件夹读取受伤音效。

## 兼容性

| Minecraft | 加载器 | 女性性别模组（必需） | Java |
| --- | --- | --- | --- |
| 26.3 | Fabric 0.19.5+ | 5.0.0+mc26.3-fabric | 25 |
| 26.2 | Fabric 0.19.5+ | 5.0.0+mc26.2-fabric | 25 |
| 26.1–26.1.2 | Fabric 0.19.5+ | 5.0.0+mc26.1-fabric | 25 |
| 1.21.11 | Fabric | 5.0.0-Beta.3+1.21.11 | 21 |
| 1.21.1 | Fabric | 3.2.1+1.21（Fabric） | 21 |
| 1.21.1 | NeoForge | 3.2.2（NeoForge） | 21 |
| 1.20.1 | Forge | 1.20.1-3.1（Forge） | 17 |

把匹配版本的 FGM Plus 和 FGM 放进客户端的 `mods/` 文件夹。使用 Fabric 时，还要安装对应游戏版本的 Fabric API。Minecraft 26.1 至 26.1.2 共用 FGM Plus 的 26.1 包。[下载 FGM Plus](https://github.com/NoWordz/FGM-Plus/releases/latest)

**NeoForge 1.21.1** 安装 `Female-Gender-Mod-neoforge-1.21-3.2.2.jar`。这个文件名虽然写的是 `1.21`，也适用于 1.21.1。[CurseForge](https://www.curseforge.com/minecraft/mc-mods/female-gender-neoforge/files/5579007) · [Modrinth](https://modrinth.com/mod/female-gender/version/3.2.2)

## 配置

- **Forge 1.20.1** 的滑条限制配置在 `config/fgmplus/fgmplus.toml`。
- **Fabric 和 NeoForge** 的滑条限制配置在 `config/fgmplus/fgmplus.json`。
- 玩家造型保存在 `config/fgmplus/shapes/`。

## 已知限制

- 在 Fabric 26.2 同时使用 Iris、Photon 和 3D Skin Layers 时，如果圆形模型出现黑块，请开启 3D Skin Layers 的 **Iris 兼容模式**。也可以在关闭游戏后，将 `config/skinlayers.json` 里的 `"irisCompatibilityMode"` 改为 `true`。
- NeoForge 1.21.1 的部分 Iris 和 Sodium 组合也有模型发黑的报告。

## 常见问题

**服务器也要装吗？** 只看自己的造型时，装在客户端就可以。需要联机同步时，在服务器和需要看到同步造型的客户端上都安装 FGM 和 FGM Plus。

**自定义受伤音效放在哪？** 把 `.ogg` 文件放进 `config/fgmplus/sounds/`。造型工作室里可以直接打开这个文件夹。

**为什么数值会超过 100%？** FGM Plus 拓宽了尺寸范围，沿用 FGM 的百分比显示。默认的 `bustSizeMax` 为 4.0，显示为 500%。

## 开发与构建

`versions/targets.json` 声明构建目标。在 `platforms/<mc>-<loader>/` 下使用 Gradle Wrapper 和表格指定的 Java 版本构建，JAR 输出到该平台的 `build/libs/`。

```bash
python tools/verify_targets.py
cd platforms/26.2-fabric
./gradlew build
```

Windows PowerShell 使用 `.\gradlew.bat build`。在仓库根目录的 Git Bash 中运行 `bash tools/build_all.sh` 可构建所有平台。运行 `bash tools/collect_jars.sh` 可将成品归集到 `dist/<version>/`。

## 第三方组件与致谢

- FGM Plus 派生自 Rinko1231 的 Female Plastic Surgery，采用 GPLv3。[原项目](https://github.com/Rinko1231/Female-Plastic-Surgery-for-WFG)
- 感谢 XyOfficial977 为 Fabric 26.2 和 26.3 移植作出的贡献。[26.2 移植 PR](https://github.com/NoWordz/FGM-Plus/pull/1) · [26.3 移植 PR](https://github.com/NoWordz/FGM-Plus/pull/2)

## 许可证

本项目以 GPLv3 发布。[许可证全文](LICENSE)
