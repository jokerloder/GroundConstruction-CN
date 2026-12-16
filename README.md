# GroundConstruction-CN

> 对外名称：**Global Construction** 简体中文汉化
> 上游：`allista/GroundConstruction` **v2.7.1**（KSP 1.12.3）
> 上游许可：MIT
> 状态：源码改造完成，待进游戏实测

---

## 这是什么

把 GroundConstruction 模组按 [`../汉化总结/KSP模组汉化规范.md`](../汉化总结/KSP模组汉化规范.md) 的标准做规范汉化。

**规范形态**：DLL 里只有 `#LOC` 键，中文全在独立词典，改游戏语言即可切回英文。

---

## 快速开始

### 安装

把 `release/GameData/GroundConstruction/` 整个复制到游戏的 `GameData/` 下（覆盖原版）。

需要先安装依赖：

- `AT_Utils`（v1.10.1）
- `CommunityResourcePack`
- `ModuleManager`

### 卸载 / 切回英文

- 切回英文：游戏设置里把语言改成 English，无需重装
- 完全卸载：删除 `GameData/GroundConstruction/` 整个目录

---

## 目录结构

```
GroundConstruction-CN/
├── upstream/           上游源码 v2.7.1（只读参考，不入库）
├── AT_Utils/           AT_Utils v1.10.1 源码（只读参考，不入库）
├── download/           SpaceDock 官方包（校验用，不入库）
├── src/GC/             改造工作区
│   ├── *.cs            已改造的源码
│   ├── GCLoc.cs        本地化辅助类（新增）
│   ├── out/            编译产物
│   └── GameData/       游戏资源（含 zh-cn.cfg）
├── build/              工具脚本
├── analysis/           摸底与翻译数据
├── docs/               项目文档
└── release/            发布包
```

---

## 文档

| 文档 | 内容 |
|---|---|
| [`docs/项目说明.md`](docs/项目说明.md) | 项目目标、上游验证、摸底结果、键名规范 |
| [`docs/改动清单.md`](docs/改动清单.md) | 逐文件改动明细、词典分布、校验结果 |

---

## 工具脚本

### 核心流程

| 脚本 | 用途 |
|---|---|
| `build/localize.py` | 扫描源码中的字符串字面量，按 UI/日志/待定分类 |
| `build/apply_loc*.py` | 分轮次把字面量替换为 `#LOC` 键（`apply_loc.py` ~ `apply_loc6.py`） |
| `build/localize_parts.py` | 把部件 cfg 的 title/description 改为 `#LOC` 键 |
| `build/gen_dict.py` | 从键表 + 译文生成 `zh-cn.cfg` |
| `build/verify.py` | **编译前必跑**：11 项校验 |
| `build/us_strings.py` | 精确解析 .NET `#US` 堆，检测 DLL 内中文 |

### 分析/部署

| 脚本 | 用途 |
|---|---|
| `build/scan_workshops.py` | 扫描全 GameData，列出所有挂了 GC 车间模块的部件 |
| `build/deploy_e.py` | 部署到测试环境（支持 `KSP_DIR` 环境变量） |
| `build/probe_api.py` | 探测 KSP/AT_Utils 程序集里的字符串与方法名 |
| `build/probe_localizer.py` | 解析 `Localizer` 类元数据 |
| `build/fix_cat_placeholders.py` | 诊断 `GCLoc.Cat` 路径的占位符问题 |
| `build/apply_cat_fix.py` | 执行前缀/后缀键拆分 |

### 校验

```bash
python build/verify.py
```

11 项检查：

1. 源码引用的键都有词典条目
2. 无死键
3. 占位符数量与原英文一致
4. 富文本标签成对
5. 部件字段全部本地化
6. DLL 内不含中文
7. 无 `<<N>>` 特殊占位符
8. `guiName` 不与动态值拼接（KSP 会整串当键）
9. `GCLoc.Cat` 的键值不含 `{N}`（Cat 只拼接不格式化）
10. `update_unfocusedRange` 参数未被本地化（是 `Events` 索引键）
11. `public const string` 未被本地化（编译期常量）

退出码：`0` 通过 / `1` 有问题。

> `KSP_DIR` 环境变量：分析/部署类脚本默认指向本机 KSP 安装目录，
> 换机器时设置 `KSP_DIR` 指向你的 KSP 安装路径即可（Windows 下用 `set KSP_DIR=...`）。

### 编译

```bash
cd src/GC
dotnet build GroundConstruction.build.csproj -c Release
```

产物：`src/GC/out/GroundConstruction.dll`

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

## 已知情况

### 游戏内当前是上次汉化版

`GameData/GroundConstruction/Plugins/GroundConstruction.dll` 当前是**上次硬编码汉化的产物**（154112 B，内含 164 条中文），不是官方原版。

- 官方原版可从 SpaceDock 重新下载（见 `download/`），或参考上次汉化备份（159232 B，与官方包哈希一致）
- 本次改造版：169984 B，DLL 内 0 条中文

测试本汉化前，建议先用官方原版还原，再覆盖本次产物，避免混淆。

### 上游构建缺陷

上游 `GroundConstruction.csproj` 引用了从未提交的 `CSharp.warnings.xml`，且 `ProjectReference` 依赖 `AT_Utils` 的 git 子模块（SSH URL，未拉取）。

本项目已绕过：

- 在 `CSharp.warnings.xml` 补空壳
- 把 `ProjectReference` 改为直接引用游戏内已安装的 `AT_Utils` DLL
- 改用 SDK 风格 `build/GroundConstruction.build.csproj`

---

## 约定

- 不修改游戏内文件，除非明确要求
- `upstream/`、`AT_Utils/` 保持只读，改动只在 `src/GC/`
- 文档用相对路径
- 不自动 commit / push
