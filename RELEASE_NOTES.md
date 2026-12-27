# Release Notes

## v1.8.0

**修复**

- 补齐平面和圆形模型、外层皮肤及护甲的背面，修复部分角度下模型缺面和铁胸甲上沿露出皮肤的问题。
- 修复 Forge 1.20.1 和 NeoForge 1.21.1 在 Epic Fight 战斗模式下的造型显示。
- 修复 NeoForge 1.21.1 独立服务器无法同步造型的问题。
- 修复 Fabric 26.1–26.1.2 和 26.2 在修改造型后其他玩家看不到变化的问题。

----

**Fixed**

- Closed gaps at the back of flat and rounded models, including outer skin and armor layers. Fixed skin showing through the top edge of iron chestplates.
- Fixed custom shapes in Epic Fight combat mode on Forge 1.20.1 and NeoForge 1.21.1.
- Restored shape synchronization on NeoForge 1.21.1 dedicated servers.
- Fixed an issue where other players could miss shape changes on Fabric 26.1–26.1.2 and 26.2.

## v1.7.0

**新增**

- 支持 Minecraft 26.1–26.1.2 和 26.2 的 Fabric，搭配 FGM 5.0.0。

**修复**

- 改进 Fabric 26.2 的圆形模型渲染、造型工作室入口、自定义受伤音效和旧配置迁移。

**说明**

- Fabric 26.2 同时使用 Iris、Photon 和 3D Skin Layers 时，若看到黑块，请开启 3D Skin Layers 的 Iris 兼容模式。
- 感谢 XyOfficial977 提交 Fabric 26.2 移植方案。[PR #1](https://github.com/NoWordz/FGM-Plus/pull/1)

**Fabric 26.3 补发**

- 支持 Minecraft 26.3 Fabric，搭配 FGM 5.0.0、Fabric API 和 Fabric Loader 0.19.5 或更新版本。
- 修正 Fabric 26.3 客户端发送自定义造型的时机。
- 感谢 XyOfficial977 提交 Fabric 26.3 适配方案。[PR #2](https://github.com/NoWordz/FGM-Plus/pull/2)

----


**Added**

- Added Fabric support for Minecraft 26.1–26.1.2 and 26.2 with FGM 5.0.0.

**Fixed**

- Improved rounded model rendering, the Shape Studio entry, custom hurt sounds and migration of legacy settings on Fabric 26.2.

**Notes**

- If you see black patches with Iris, Photon and 3D Skin Layers on Fabric 26.2, enable Iris Compatibility Mode in 3D Skin Layers.
- Thanks to XyOfficial977 for contributing the Fabric 26.2 port. [PR #1](https://github.com/NoWordz/FGM-Plus/pull/1)

**Fabric 26.3 addition**

- Added support for Minecraft 26.3 on Fabric with FGM 5.0.0, Fabric API and Fabric Loader 0.19.5 or later.
- Fixed the timing of custom shape synchronization on Fabric 26.3.
- Thanks to XyOfficial977 for contributing the Fabric 26.3 port. [PR #2](https://github.com/NoWordz/FGM-Plus/pull/2)
