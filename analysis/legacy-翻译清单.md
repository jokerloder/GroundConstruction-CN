# GroundConstruction 汉化字符串清单

- 原始字面量：430 条
- UI（玩家可见，必译）：146 条
- 其他（多为消息/混合，需判断）：140 条
- 内部日志（玩家不可见，可选）：6 条
- 标识符/键名（禁止翻译）：138 条


## 一、玩家可见 UI 文本（必译）


### GCEditorGUI.cs

| 行 | 原文 |
|---|---|
| 150 | `Assembly requirements` |
| 155 | `Construction requirements` |
| 160 | `Attach nodes for docked construction` |
| 161 | `Highight all nodes` |

### GroundConstructionScenario.cs

| 行 | 原文 |
|---|---|
| 199 | `Show workshops on ` |
| 218 | `◉` |
| 218 | `This is the active vessel` |
| 221 | `◉` |
| 221 | `Switch to this workshop` |
| 231 | `No Operational Workshops` |
| 243 | `Close` |

### OneTimeResourceConverter.cs

| 行 | 原文 |
|---|---|
| 104 | `WARNING: Unable to switch the SwitchableTank in the '{0}' to the new resource.` |
| 107 | `ERROR: Unable to switch the SwitchableTank in the '{0}' back to its original resource.` |
| 114 | `Old GC Resources` |
| 131 | `Convert` |
| 153 | `Close` |

### Containers\AssemblySpace.cs

| 行 | 原文 |
|---|---|
| 138 | `In progress...` |
| 143 | `The kit is not yet assembled` |
| 148 | `Kit construction is already started` |
| 153 | `Need to close assembly space first` |
| 170 | `In progress...` |
| 175 | `Need to close assembly space first` |
| 189 | `Container is too big for this assembly space` |
| 198 | `Not enough energy to make the container` |
| 206 | `Not enough {0} to make the container` |
| 215 | `Not enough {0} to make the container` |
| 274 | `Nothing to launch: container is empty.` |
| 279 | `Cannot launch from a packed construction kit.` |
| 284 | `Construction is not complete yet.` |
| 289 | `Something went wrong. Not all parts were properly constructed.` |
| 315 | `Something went wrong. Constructed ship cannot be launched.` |

### Containers\DeployableKitContainer.cs

| 行 | 原文 |
|---|---|
| 31 | `Kit` |
| 42 | `Kit Mass` |
| 48 | `Kit Cost` |
| 54 | `Work required` |
| 60 | `Resources required` |
| 189 | `The kit is not assembled yet` |
| 193 | `Rename Kit` |
| 209 | `Show Required Resources` |
| 228 | `Select Vessel` |
| 237 | `Select Subassembly` |
| 246 | `Select Part` |
| 295 | `This kit cannot be constructed inside this container` |
| 318 | `Rotate launch direction` |
| 371 | `Cannot deploy: nothing is stored inside the container.` |
| 376 | `Cannot deploy a packed construction kit.` |
| 460 | `Deploy` |
| 481 | `Launch` |
| 501 | `Nothing to launch: container is empty.` |
| 506 | `Cannot launch from a packed construction kit.` |
| 511 | `Construction is not complete yet.` |
| 516 | `Something went wrong. Not all parts were properly constructed.` |
| 554 | `Something went wrong. Constructed ship cannot be launched.` |
| 604 | `Launch orientation:` |

### Containers\DeployableKitContainerConstrains.cs

| 行 | 原文 |
|---|---|
| 17 | `Constrain:` |
| 30 | `Bulkhead:` |
| 37 | `Length:` |
| 44 | `Width:` |
| 51 | `Height:` |

### Containers\DeployableModel.cs

| 行 | 原文 |
|---|---|
| 55 | `Deployment` |
| 358 | `Show Deployment Hint` |

### Containers\DockedKitContainer.cs

| 行 | 原文 |
|---|---|
| 26 | `Kit Dockable` |
| 33 | `Wield Docking Port` |
| 154 | `Dock via ` |
| 157 | `Launch after construction` |
| 186 | `Cannot deploy the kit while the vessel is rotating.` |
| 298 | `After construction:` |
| 325 | `Dock via: {construct_docking_node}` |
| 340 | `Dock via:` |
| 362 | `After construction` |
| 580 | `Cannot attach the construction to {0}` |

### Containers\ModuleConstructionKit.cs

| 行 | 原文 |
|---|---|
| 74 | `Cannot deploy construction kit unless landed.` |
| 79 | `Cannot deploy construction kit while moving.` |
| 84 | `Cannot deploy construction kit while rotating.` |
| 104 | `{0} Kit: no ground contact!` |
| 106 | `{0} Kit is moving...` |
| 109 | `{0} {1:F1}s` |
| 138 | `{0} is deployed and fixed to the ground.` |
| 149 | `Cannot launch constructed ship unless landed.` |
| 154 | `Cannot launch constructed ship while mooving.` |
| 159 | `Cannot launch constructed ship while rotating.` |

### DIYKits\VesselKit.cs

| 行 | 原文 |
|---|---|
| 360 | `{0} has no DeployableKitContainer-dervied MODULE` |
| 462 | `u` |

### WorkshopModel\AssemblyWorkshop.cs

| 行 | 原文 |
|---|---|
| 78 | `Selected assembly space is occupied` |
| 82 | `Selected assembly space is too small` |
| 84 | `Selected container is not suitable for construction of this kit` |
| 96 | `No suitable assembly space was found.` |
| 221 | `Available DIY kits:` |
| 230 | `<b>X</b>` |
| 230 | `Discard this kit` |
| 234 | `Add` |
| 234 | `Add this kit to construction queue` |
| 256 | `Built DIY kits:` |
| 264 | `Finalize` |
| 264 | `Finalize assembly and seal the container` |
| 281 | `Available assembly spaces:` |
| 287 | `<b>{0}</b>` |
| 304 | `Create Empty Container` |
| 323 | `In-place Construction` |
| 327 | `Occupied` |
| 342 | `Add Vessel` |
| 346 | `Add Subassembly` |
| 350 | `Add Part` |

### WorkshopModel\ConstructionWorkshop.cs

| 行 | 原文 |
|---|---|
| 406 | `Available DIY kits:` |
| 476 | `Built DIY kits:` |
| 487 | `Resources` |
| 492 | `Crew` |
| 492 | `Select crew for the assembled vessel` |
| 496 | `Launch` |
| 496 | `Launch assembled vessel` |
| 515 | `Recycler` |

### WorkshopModel\ProtoGroundWorkshop.cs

| 行 | 原文 |
|---|---|
| 96 | `Engineers at '{0}' should have assembled the '{1}' by now.` |

### WorkshopModel\ProtoWorkshop.cs

| 行 | 原文 |
|---|---|
| 99 | `Engineers at '{0}' should have completed the work on the '{1}' by now.` |

### WorkshopModel\VesselKitWorkshop.cs

| 行 | 原文 |
|---|---|
| 31 | `Not enough {0}. The work on {1} was put on hold.` |
| 44 | `Not enough energy. The work on {0} was put on hold.` |
| 220 | `<b>Kit:</b>` |
| 227 | `<b>Part:</b>` |
| 278 | `Stop` |
| 288 | `Stop` |
| 307 | `Additional resources required for <b>{0}</b>` |
| 326 | `Construction options for <b>{selected_task.Name}</b>` |
| 338 | `Close` |

### WorkshopModel\WorkshopBase.cs

| 行 | 原文 |
|---|---|
| 135 | `No workers in the workshop.` |
| 142 | `{0}: {1}` |
| 199 | `Workshop Window` |
| 542 | `Construction Queue` |
| 551 | `^` |
| 551 | `Move up` |
| 555 | `X` |
| 555 | `Remove from Queue` |

### WorkshopModel\WorkshopManager.cs

| 行 | 原文 |
|---|---|
| 250 | `Go to Tracking Station to do this.` |
| 273 | `Press to focus on Map` |
| 291 | `⇶` |
| 291 | `Workshop is idle` |
| 295 | `⇶` |
| 295 | `Construct this Kit using all workshops` |

### Workshops\GroundAssemblyWorkshop.cs

| 行 | 原文 |
|---|---|
| 64 | `Engineers cannot work while the workshop is moving.` |
| 76 | `{0} is too far away.` |
| 78 | `Switching to the next kit in line.` |
| 89 | `Efficiency due to distance: {0:P1}` |

### Workshops\GroundWorkshop.cs

| 行 | 原文 |
|---|---|
| 20 | `Workshop Efficiency` |
| 115 | `Engineers cannot work while the workshop is moving.` |
| 127 | `{0} is too far away.` |
| 129 | `Switching to the next kit in line.` |
| 142 | `{0} is too far away. Needs to be closer that {1}m` |
| 164 | `Efficiency (due to distance): {0:P1}` |

## 二、其他字符串（需判断）


### GCAppToolbar.cs

| 行 | 原文 |
|---|---|
| 27 | `Global Construction` |

### GCEditorGUI.cs

| 行 | 原文 |
|---|---|
| 36 | `Global Construction Info` |

### GCFilterManager.cs

| 行 | 原文 |
|---|---|
| 17 | `Global Construction` |

### GroundConstructionScenario.cs

| 行 | 原文 |
|---|---|
| 234 | `Show Deploy Hints` |
| 236 | `Draw visual cues to help position a DIY Kit` |
| 238 | `Auto Save` |
| 240 | `Save the game before deploying containers and spawning new vessels` |

### OneTimeResourceConverter.cs

| 行 | 原文 |
|---|---|
| 138 | `This will convert '{0}' resource into '{1}' by mass in every part that contains it.\n` |
| 139 | `<color=red><b>This cannot be undone!</b></color>\n` |
| 140 | `It is best that you <b>save the game</b> before doing this.\n` |
| 141 | `Are you sure you wish to continue?` |
| 167 | `Convert old GC resources in nearby vessels` |

### Containers\AssemblySpace.cs

| 行 | 原文 |
|---|---|
| 19 | `Assembly Space` |
| 135 | `Spawning kit: {}\nReqs: {}` |
| 312 | `This usually means that some parts are missing ` |
| 313 | `or some modules failed to initialize.` |

### Containers\DeployableKitContainer.cs

| 行 | 原文 |
|---|---|
| 45 | `0.0 t` |
| 51 | `0.0 F` |
| 57 | `0.0 SKH` |
| 63 | `0.0 u` |
| 220 | ` requires` |
| 446 | `Container: ` |
| 551 | `This usually means that some parts are missing ` |
| 552 | `or some modules failed to initialize.` |
| 576 | `<b><color=#FFD100><size=30>Launching. Please, wait...</size></color></b>` |

### Containers\DeployableKitContainerConstrains.cs

| 行 | 原文 |
|---|---|
| 13 | `Wid - Hgt` |
| 14 | `Wid - Len` |
| 15 | `Hgt - Len` |

### Containers\DeployableModel.cs

| 行 | 原文 |
|---|---|
| 31 | `local {}, vessel {}` |
| 105 | `Updating attach node: {}, attached {}: {}` |
| 118 | `Updating other node {}, delta {}` |
| 130 | `Updating docked part: scale {}, anchor {}, new local {}, dpos {}` |
| 275 | `Local Scenery` |
| 317 | `MeshMetric: no such MeshFilter: {MetricMesh.GetID()}` |
| 514 | `Deployment cannot be undone.\nAre you sure?` |
| 525 | ` <b>will intersect other parts of the vessel</b>` |
| 526 | ` if deployed.\nYou may proceed with the deployment if you are sure the constructed vessel ` |
| 527 | `will not collide with anything when launched.\n` |
| 528 | `Start the deployment?` |

### Containers\DockedKitContainer.cs

| 行 | 原文 |
|---|---|
| 55 | `Searching for CWS and AWS in {next_part.GetID()}` |
| 67 | `Found so far: CWS: {connected_construction_ws.GetID()}, AWS: {connected_assembly_ws.GetID()}` |
| 137 | `ERROR: unable to find construction AttachNode with id: {}` |
| 195 | `Deployment cannot be undone.` |
| 200 | `You have chosen to <b>{Colors.Warning.Tag(` |
| 200 | `)}</b> after construction.` |
| 203 | `You have chosen to <b>{Colors.Warning.Tag(` |
| 203 | `)}</b> after construction.` |
| 204 | `You cannot change it after deployment.` |
| 206 | `Are you sure?` |
| 283 | `Launch the vessel.` |
| 286 | `Dock the constructed vessel to the main vessel after launch.` |
| 289 | `Wield the construct with the construction docking port (if any).` |
| 467 | `No suitable attachment node found in \"{0}\" to dock it to the {1}` |
| 478 | `No suitable attachment node found in \"{0}\" to dock it to the {1}` |
| 488 | `Docking {} to {}` |
| 546 | `Docked {} to {}, new vessel {}` |

### Containers\ModuleConstructionKit.cs

| 行 | 原文 |
|---|---|
| 126 | `Deploing {kit.Name} Kit in` |
| 134 | `Fixing {kit.Name} Kit in` |

### DIYKits\DIYKit.cs

| 行 | 原文 |
|---|---|
| 72 | `Requirements: work {work}, energy {energy}, amount {resource_amount}, mass {resource_mass}, resource {resource}` |
| 155 | ` Assembly:` |
| 155 | ` Construction:` |
| 156 | ` <b>{0:P1}</b>` |
| 166 | `Needs: <color=brown><b>{Utils.formatBigValue((float)remainder.resource_amount, ` |
| 168 | ` EC` |

### DIYKits\VesselKit.cs

| 行 | 原文 |
|---|---|
| 117 | `{p.Title()} {p.craftID:X} ({n.id})` |
| 174 | `Final Assembly` |
| 374 | `DIY Kit: ` |

### Properties\AssemblyInfo-OTRC.cs

| 行 | 原文 |
|---|---|
| 14 | `Helper plugin for the GroundConstruction` |
| 18 | `Allis Tauri` |

### Properties\AssemblyInfo.cs

| 行 | 原文 |
|---|---|
| 16 | `Plugin for the Kerbal Space Program` |
| 20 | `Allis Tauri` |
| 50 | `https://raw.githubusercontent.com/allista/GroundConstruction/master/GameData/GroundConstruction/GroundConstruction.version` |
| 51 | `https://spacedock.info/mod/1123/Ground%20Construction` |
| 52 | `https://github.com/allista/GroundConstruction/blob/master/ChangeLog.md` |

### UI\RecyclerWindow.cs

| 行 | 原文 |
|---|---|
| 168 | `{req.resource.name}: {FormatUtils.formatBigValue((float)req.resource_amount, ` |
| 186 | `Requires: {Utils.formatBigValue((float)ec, ` |

### WorkshopModel\AssemblyWorkshop.cs

| 行 | 原文 |
|---|---|
| 44 | `[WARNING] no such part: {}` |
| 288 | `Press to select to assign assembly task to this space. ` |
| 289 | `Press again to deselect.` |
| 305 | `Create a new empty container of the selected type` |
| 324 | `It is possible to construct this kit directly in the assembly space` |
| 328 | `The assembly space is occupied by a kit being assembled ` |
| 329 | `or just by something located inside.` |
| 338 | `Select container type to use` |
| 343 | `Add a vessel from VAB/SPH to construction queue` |
| 347 | `Add a subassembly to construction queue` |
| 351 | `Add a single part to construction queue` |

### WorkshopModel\ConstructionWorkshop.cs

| 行 | 原文 |
|---|---|
| 32 | `res: target_kit: complete {}, check {}` |
| 68 | `crew: target_kit: complete {}, check {}` |
| 113 | `Transfer resources to {target_kit.Kit.Name}` |
| 260 | `Skipped '{p.partInfo.title}' because the crew was inside` |
| 383 | `No space left for '{req.resource.def.name}'.` |
| 420 | `Add this kit to construction queue` |
| 431 | `Deploy this kit and fix it to the ground` |
| 455 | `Add this kit to construction queue` |
| 488 | `Transfer resources between the workshop and the assembled vessel` |

### WorkshopModel\ProtoGroundWorkshop.cs

| 行 | 原文 |
|---|---|
| 103 | `Time left: ` |
| 107 | `Warp to the end of construction.` |
| 114 | `\nPress to open Construction Window` |
| 120 | `: Idle` |
| 129 | `: ` |
| 134 | `: Complete` |
| 152 | `\"{}:{}\" assembled \"{}\".` |
| 154 | `\"{}:{}\" is building \"{}\". {}` |
| 155 | `\"{}:{}\" is idle.` |

### WorkshopModel\ProtoWorkshop.cs

| 行 | 原文 |
|---|---|
| 105 | `Time left: {Utils.formatTimeDelta(EndUT - now)}` |
| 109 | `Warp to the end of the work.` |
| 116 | `\nPress to open Workshop Window` |
| 122 | `: Idle` |
| 131 | `{TaskName}: {ETA}` |
| 136 | `: Complete` |

### WorkshopModel\VesselKitWorkshop.cs

| 行 | 原文 |
|---|---|
| 75 | `do_some_work can do work: {work}/{available_work}, eta {CurrentTask.Kit.CurrentTaskETA}` |
| 167 | `Time left: {Utils.formatTimeDelta(ETA)}` |
| 203 | `<color=silver>Workforce:</color> <b>{workforce:F1}</b>/{max_workforce:F1} SK` |
| 243 | `<b>Working on</b>` |
| 265 | `Pause Construction` |
| 266 | `Start Construction` |
| 268 | `Start, Pause or Resume construction` |
| 279 | `Stop construction and move the kit back to the Queue` |
| 289 | `Stop construction and move the kit back to the Queue` |

### WorkshopModel\WorkshopBase.cs

| 行 | 原文 |
|---|---|
| 57 | `Workforce: {workforce:F1}/{max_workforce:F1} SK` |
| 73 | `The workshop can only operate when the vessel is landed` |
| 78 | `The workshop can only operate when the vessel is in orbit` |
| 461 | `FixedUpdate dT {deltaTime}` |
| 462 | `FixedUpdate CurrentTask 0: {CurrentTask}, check {check_task(CurrentTask)}` |
| 466 | `FixedUpdate CurrentTask 0: {CurrentTask}, check {check_task(CurrentTask)}` |
| 467 | `FixedUpdate available work: {available_work}` |
| 470 | `available work left: {}` |
| 485 | `Get Crew` |
| 486 | `Try to transfer required crew TO this workshop from other <i>non-workshop</i> parts of the vessel.` |
| 489 | `Dismiss Crew` |
| 490 | `Try to transfer all crew FROM this workshop to other <i>non-workshop</i> parts of the vessel.` |

### WorkshopModel\WorkshopManager.cs

| 行 | 原文 |
|---|---|
| 96 | `update_and_checkin.ProtoWorkshops: {}` |
| 185 | `Checked In:  {}:{}` |
| 193 | `Checked Out: {}:{}` |
| 311 | `{}, VesselID={}, DisplayID={}, IsActive={}, CB={}, Empty={}, IsLanded={}` |

### Workshops\GroundWorkshop.cs

| 行 | 原文 |
|---|---|
| 35 | `Efficiency: {Efficiency:P}\n` |
| 35 | `Max Workforce: {max_workforce:F1} SK` |
| 156 | `<color=silver>Efficiency:</color> <b>{0:P1}</b> ` |
| 157 | `<color=silver>Workforce:</color> <b>{1:F1}</b>/{2:F1} SK` |

## 三、内部日志（可选）


### Containers\AssemblySpace.cs

| 行 | 原文 |
|---|---|
| 311 | `Unable to load ShipConstruct {}. ` |

### Containers\DeployableKitContainer.cs

| 行 | 原文 |
|---|---|
| 550 | `Unable to load ShipConstruct {}. ` |

### DIYKits\DIYKit.cs

| 行 | 原文 |
|---|---|
| 109 | `frac {} +delta {}, dM {}` |

### WorkModel\CompositeJob.cs

| 行 | 原文 |
|---|---|
| 99 | `Doing {} work on {}` |
| 103 | `Completed {}` |
| 109 | `Skipping {}` |

## 四、标识符/键名（禁止翻译）


### GCAppToolbar.cs

| 行 | 原文 |
|---|---|
| 16 | `GroundConstruction/Icons/toolbar-icon` |
| 17 | `GroundConstruction/Icons/applauncher-icon` |

### GCFilterManager.cs

| 行 | 原文 |
|---|---|
| 18 | `GroundConstruction/Icons` |
| 19 | `GC-category` |

### Globals.cs

| 行 | 原文 |
|---|---|
| 15 | `GroundConstruction/gc_ui.bundle` |
| 18 | `SpecializedParts` |
| 19 | `MaterialKits` |
| 21 | `GC_KEEP_RESOURCES` |
| 22 | `GC_ASSEMBLE_RESOURCES` |
| 23 | `GC_CONSTRUCT_RESOURCES` |
| 26 | `GC_IGNORE_MODULES` |

### GroundConstructionScenario.cs

| 行 | 原文 |
|---|---|
| 250 | `GroundConstructionScenario` |
| 263 | `Workshops` |

### Containers\AssemblySpace.cs

| 行 | 原文 |
|---|---|
| 23 | `DIYKit` |
| 162 | `-before_spawn` |
| 220 | `-before_spawn_empty` |
| 304 | `-before_launch` |

### Containers\DeployableKitContainer.cs

| 行 | 原文 |
|---|---|
| 32 | `None` |
| 82 | `None` |
| 116 | `KitHullMesh` |
| 140 | `DeployEvent` |
| 141 | `LaunchEvent` |
| 143 | `Deploy` |
| 143 | `Launch` |
| 153 | `None` |
| 269 | `ShowResources` |
| 274 | `ShowResources` |
| 353 | `__SPAWN_TRANSFORM_ROTATED` |
| 356 | `__SPAWN_TRANSFORM_ROTATED` |
| 435 | `DeployEvent` |
| 441 | `Launch` |
| 446 | `Container` |
| 492 | `LaunchEvent` |
| 543 | `-before_launch` |
| 606 | `Show` |

### Containers\DeployableKitContainerConstrains.cs

| 行 | 原文 |
|---|---|
| 8 | `None` |
| 9 | `Bulkhead` |
| 10 | `Length` |
| 11 | `Width` |
| 12 | `Height` |
| 28 | `None` |
| 34 | `m` |
| 41 | `m` |
| 48 | `m` |
| 55 | `m` |
| 60 | `ConstrainLength` |
| 61 | `ConstrainWidth` |
| 62 | `ConstrainHeight` |
| 63 | `ConstrainBulkhead` |
| 64 | `ConstraintType` |
| 70 | `ConstraintType` |
| 76 | `ConstrainLength` |
| 77 | `ConstrainWidth` |
| 78 | `ConstrainHeight` |
| 79 | `ConstrainBulkhead` |
| 85 | `ConstrainBulkhead` |
| 89 | `ConstrainLength` |
| 93 | `ConstrainWidth` |
| 97 | `ConstrainHeight` |
| 101 | `ConstrainLength` |
| 102 | `ConstrainWidth` |
| 106 | `ConstrainLength` |
| 107 | `ConstrainHeight` |
| 111 | `ConstrainWidth` |
| 112 | `ConstrainHeight` |

### Containers\DeployableModel.cs

| 行 | 原文 |
|---|---|
| 276 | `model` |
| 278 | `DeployHintsMesh` |
| 330 | `Deploying` |
| 333 | `Deploying` |
| 338 | `Deployed` |
| 508 | `-before_deployment` |
| 529 | `{GetInstanceID()}-deployment-warning` |

### Containers\DockedKitContainer.cs

| 行 | 原文 |
|---|---|
| 21 | `bottom` |
| 38 | `Yes` |
| 38 | `No` |
| 283 | `Launch` |
| 285 | `Dock` |
| 288 | `Wield` |

### DIYKits\DIYKit.cs

| 行 | 原文 |
|---|---|
| 30 | `DIY_KIT` |
| 146 | `<b>{0}</b>` |

### DIYKits\PartKit.cs

| 行 | 原文 |
|---|---|
| 15 | `PART_KIT` |

### DIYKits\VesselKit.cs

| 行 | 原文 |
|---|---|
| 19 | `VESSEL_KIT` |
| 252 | `part` |
| 272 | `part` |
| 275 | `0` |
| 350 | `(D)` |

### Properties\AssemblyInfo-OTRC.cs

| 行 | 原文 |
|---|---|
| 13 | `OneTimeResourceConverter` |
| 22 | `{Major}.{Minor}.{Build}.{Revision}` |
| 23 | `{Major}.{Minor}.*` |
| 24 | `{Major}.{Minor}.{Build}.*` |
| 26 | `1.0.0.0` |
| 27 | `OneTimeResourceConverter` |

### Properties\AssemblyInfo.cs

| 行 | 原文 |
|---|---|
| 15 | `GroundConstruction` |
| 24 | `{Major}.{Minor}.{Build}.{Revision}` |
| 25 | `{Major}.{Minor}.*` |
| 26 | `{Major}.{Minor}.{Build}.*` |
| 29 | `2.7.*` |
| 31 | `2.7.1` |
| 33 | `GroundConstruction` |

### UI\RecyclerWindow.cs

| 行 | 原文 |
|---|---|
| 168 | `)}` |
| 186 | `)}` |

### WorkshopModel\AssemblyWorkshop.cs

| 行 | 原文 |
|---|---|
| 19 | `DIYKit` |
| 216 | `ASSEMBLY` |
| 312 | `Close` |
| 312 | `Open` |

### WorkshopModel\ConstructionWorkshop.cs

| 行 | 原文 |
|---|---|
| 366 | `u` |
| 400 | `CONSTRUCTION` |
| 420 | `Add` |
| 431 | `Deploy` |
| 455 | `Add` |

### WorkshopModel\ProtoGroundWorkshop.cs

| 行 | 原文 |
|---|---|
| 50 | `Workforce_Display` |
| 51 | `EndUT` |
| 54 | `KitUnderConstruction` |
| 103 | `Stalled...` |
| 107 | `▶▶` |

### WorkshopModel\ProtoWorkshop.cs

| 行 | 原文 |
|---|---|
| 57 | `Workforce_Display` |
| 58 | `EndUT` |
| 61 | `CurrentTaskName` |
| 105 | `Stalled...` |
| 109 | `▶▶` |
| 121 | `\n` |
| 127 | `\n` |
| 157 | `KitName` |

### WorkshopModel\VesselKitWorkshop.cs

| 行 | 原文 |
|---|---|
| 173 | `Stalled...` |
| 244 | `<b>Paused</b>` |

### WorkshopModel\WorkshopBase.cs

| 行 | 原文 |
|---|---|
| 55 | `Stalled...` |
| 174 | `WindowPos` |
| 175 | `Workforce_Display` |
| 178 | `CurrentTaskName` |
| 184 | `WindowPos` |
| 243 | `Idle` |
| 245 | `Deploying\n{deployable.DeploymentInfo}` |
| 247 | `Deployed` |

### WorkshopModel\WorkshopManager.cs

| 行 | 原文 |
|---|---|
| 128 | `Workshops` |
| 135 | `Workshops` |
| 213 | `persistent` |
| 216 | `persistent` |

### Workshops\GroundWorkshop.cs

| 行 | 原文 |
|---|---|
| 21 | `P1` |