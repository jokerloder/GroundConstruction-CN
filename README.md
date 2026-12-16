# GroundConstruction-CN

> 对外名称：**Global Construction** 简体中文汉化
> 上游：`allista/GroundConstruction` **v2.7.1**（KSP 1.12.x）
> 上游许可：MIT
> 当前版本：**v2.7.1-cn.1**

---

## 这是什么

[Global Construction](https://github.com/allista/GroundConstruction) 的简体中文汉化。

这个模组让你用资源**就地建造飞行器**：先用 `SpecializedParts` 做出 DIY 套件，再用 `MaterialKits` 把套件变成完整飞船。既可以在星球表面造船，也可以在轨道上造船——省下从地面发射整艘飞船的 dv。

本仓库提供完整中文界面，覆盖部件名称与描述、右键菜单、车间窗口、提示消息。

---

## 快速开始

### 安装

把压缩包内的 `GameData/GroundConstruction/` 解压到游戏的 `GameData/` 下（覆盖原版）。

需要先安装依赖：

- `AT_Utils`（v1.10.1+）
- `CommunityResourcePack`
- `ModuleManager`

### 卸载 / 切回英文

- 切回英文：游戏设置里把语言改成 English，无需重装
- 完全卸载：删除 `GameData/GroundConstruction/` 整个目录

---

## 仓库结构

```
GroundConstruction-CN/
├── src/GC/             改造工作区
│   ├── *.cs            已改造的源码
│   ├── GCLoc.cs        本地化辅助类（新增）
│   └── GameData/       游戏资源（含 zh-cn.cfg）
└── docs/               项目文档
```

> 上游源码、官方发布包、编译产物不入库，见 `.gitignore`。

---

## 文档

| 文档 | 内容 |
|---|---|
| [`docs/项目说明.md`](docs/项目说明.md) | 项目目标、上游验证、键名规范 |
| [`docs/改动清单.md`](docs/改动清单.md) | 逐文件改动明细、词典分布、校验结果 |
| [`docs/发布说明-v2.7.1-cn.1.md`](docs/发布说明-v2.7.1-cn.1.md) | 首个版本发布说明 |

---

## 关键数据

| 项 | 数量 |
|---|---:|
| `#LOC` 键 | 265 |
| 改造 `.cs` 文件 | 23 |
| 改造部件 cfg | 12 |
| DLL 内中文 | **0** |
| 词典内中文条目 | 265 |

---

## 已知问题

### `gc_ui.bundle` 加载失败

日志里可能出现：

```
Failed to read data for the AssetBundle 'gc_ui.bundle'.
```

AssetBundle 由旧版 Unity 打包，KSP 1.12 无法读取。只影响 GC 自绘 UI 的贴图，不影响功能与汉化。**上游 v2.7.1 原版即如此**，非汉化引起。

### 与 MKS 的配合

装了 MKS / USI 系列后，上游自带补丁 `MKS_GC.cfg` 会让 5 个 MKS 部件同时成为 GC 车间：

| 部件 | 环境 | 效率 |
|---|---|---:|
| `Atlas_Factory_20m` | 地面 + 轨道 | 96 |
| `Atlas_Factory_10m` | 地面 + 轨道 | 12 |
| `Tundra_AssemblyPlant` | 地面 + 轨道 | 3 |
| `Tundra_Workshop250` | 地面 + 轨道 | 2 |
| `Ranger_Workshop` | 仅地面 | 1 |

但**套件容器仍然只能用 GC 自己的**（`DIYKit`、`OrbitalKitContainer2`）。

---

## 许可

- 汉化部分：跟随上游，MIT
- 上游源码：[allista/GroundConstruction](https://github.com/allista/GroundConstruction) v2.7.1，MIT

## 反馈

汉化问题请到 [Issues](https://github.com/jokerloder/GroundConstruction-CN/issues) 反馈，请附上 `KSP.log` 与截图。
