# -*- coding: utf-8 -*-
"""补齐手工改造时新建的键的英文原文。

这些键是在第 5-9 轮手工改造时建的，脚本没有记录英文。
英文取自上游源码（upstream/）的原始字面量。
"""
import io
import json
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = os.path.normpath(os.path.join(HERE, '..', 'analysis', 'keys_auto.json'))

# 手工改造时新建的键 -> 上游英文原文
MANUAL = {
    '#LOC_GC_AssemblySpace_NotEnoughResource': 'Not enough {0} to make the container',
    '#LOC_GC_AssemblyWorkshop_InPlaceConstructionTip':
        'It is possible to construct this kit directly in the assembly space',
    '#LOC_GC_ConstructionWorkshop_NoSpaceLeft': "No space left for '{0}'.",
    '#LOC_GC_ConstructionWorkshop_SkippedCrewInside':
        "Skipped '{0}' because the crew was inside",
    '#LOC_GC_ConstructionWorkshop_TransferResources': 'Transfer resources to {0}',
    '#LOC_GC_DIYKit_Construction': ' Construction:',
    '#LOC_GC_DIYKit_Needs': 'Needs: ',
    '#LOC_GC_DIYKit_Of': ' of ',
    '#LOC_GC_DIYKit_Requirements':
        'Requirements: work {0}, energy {1}, amount {2}, mass {3}, resource {4}',
    '#LOC_GC_DeployableModel_AreYouSure': 'Are you sure?',
    '#LOC_GC_DeployableModel_DeploymentCannotBeUndone': 'Deployment cannot be undone.',
    '#LOC_GC_DeployableModel_IfDeployedMayProceed':
        ' if deployed. You may proceed with the deployment if you are sure '
        'the constructed vessel will not collide with anything when launched.',
    '#LOC_GC_DockedKitContainer_CannotAttach': 'Cannot attach the construction to {0}',
    '#LOC_GC_DockedKitContainer_NoSuitableNode':
        'No suitable attachment node found in "{0}" to dock it to the {1}',
    '#LOC_GC_GroundAssemblyWorkshop_EfficiencyDueToDistance':
        'Efficiency due to distance: {0:P1}',
    '#LOC_GC_GroundAssemblyWorkshop_TooFarAway': '{0} is too far away.',
    '#LOC_GC_GroundWorkshop_Efficiency': 'Efficiency: {0}',
    '#LOC_GC_GroundWorkshop_EfficiencyDueToDistance':
        'Efficiency (due to distance): {0:P1}',
    '#LOC_GC_GroundWorkshop_InfoPane':
        '<color=silver>Efficiency:</color> <b>{0:P1}</b> '
        '<color=silver>Workforce:</color> <b>{1:F1}</b>/{2:F1} SK',
    '#LOC_GC_GroundWorkshop_MaxWorkforce': 'Max Workforce: {0} SK',
    '#LOC_GC_GroundWorkshop_TooFarAway': '{0} is too far away.',
    '#LOC_GC_GroundWorkshop_TooFarAwayNeedsCloser':
        '{0} is too far away. Needs to be closer that {1}m',
    '#LOC_GC_ModuleConstructionKit_DeployedAndFixed':
        '{0} is deployed and fixed to the ground.',
    '#LOC_GC_ModuleConstructionKit_DeployingKitIn': 'Deploying {0} Kit in',
    '#LOC_GC_ModuleConstructionKit_FixingKitIn': 'Fixing {0} Kit in',
    '#LOC_GC_ModuleConstructionKit_KitIsMoving': '{0} Kit is moving...',
    '#LOC_GC_ModuleConstructionKit_NoGroundContact': '{0} Kit: no ground contact!',
    '#LOC_GC_ModuleConstructionKit_WaitMessage': '{0} {1:F1}s',
    '#LOC_GC_OneTimeResourceConverter_CannotBeUndone':
        '<color=red><b>This cannot be undone!</b></color>',
    '#LOC_GC_OneTimeResourceConverter_ConvertIntro':
        "This will convert '{0}' resource into '{1}' by mass in every part "
        'that contains it.',
    '#LOC_GC_OneTimeResourceConverter_ErrSwitchBack':
        "ERROR: Unable to switch the SwitchableTank in the '{0}' back to "
        'its original resource.',
    '#LOC_GC_OneTimeResourceConverter_SaveFirst':
        'It is best that you <b>save the game</b> before doing this.',
    '#LOC_GC_OneTimeResourceConverter_WarnSwitchToNew':
        "WARNING: Unable to switch the SwitchableTank in the '{0}' to the new resource.",
    '#LOC_GC_ProtoGroundWorkshop_EngineersShouldAssemble':
        "Engineers at '{0}' should have assembled the '{1}' by now.",
    '#LOC_GC_ProtoGroundWorkshop_PressToOpenWindow': 'Press to open Construction Window',
    '#LOC_GC_ProtoGroundWorkshop_Stalled': 'Stalled...',
    '#LOC_GC_ProtoGroundWorkshop_ToStringAssembled': '"{0}:{1}" assembled "{2}".',
    '#LOC_GC_ProtoGroundWorkshop_ToStringBuilding': '"{0}:{1}" is building "{2}". {3}',
    '#LOC_GC_ProtoGroundWorkshop_ToStringIdle': '"{0}:{1}" is idle.',
    '#LOC_GC_ProtoWorkshop_EngineersShouldComplete':
        "Engineers at '{0}' should have completed the work on the '{1}' by now.",
    '#LOC_GC_ProtoWorkshop_PressToOpenWindow': 'Press to open Workshop Window',
    '#LOC_GC_ProtoWorkshop_Stalled': 'Stalled...',
    '#LOC_GC_ProtoWorkshop_TimeLeft': 'Time left: {0}',
    '#LOC_GC_RecyclerWindow_Requires': 'Requires: {0}',
    '#LOC_GC_VesselKitWorkshop_AdditionalResources':
        'Additional resources required for <b>{0}</b>',
    '#LOC_GC_VesselKitWorkshop_ConstructionOptions':
        'Construction options for <b>{0}</b>',
    '#LOC_GC_VesselKitWorkshop_NotEnoughEnergy':
        'Not enough energy. The work on {0} was put on hold.',
    '#LOC_GC_VesselKitWorkshop_NotEnoughResource':
        'Not enough {0}. The work on {1} was put on hold.',
    '#LOC_GC_VesselKitWorkshop_TimeLeft': 'Time left: {0}',
    '#LOC_GC_VesselKitWorkshop_Workforce':
        '<color=silver>Workforce:</color> <b>{0:F1}</b>/{1:F1} SK',
    '#LOC_GC_VesselKit_NoContainerModule':
        '{0} has no DeployableKitContainer-dervied MODULE',
    '#LOC_GC_WorkshopBase_Deploying': 'Deploying',
    '#LOC_GC_WorkshopBase_PartStatus': '{0}: {1}',
    '#LOC_GC_WorkshopBase_Workforce': 'Workforce: {0:F1}/{1:F1} SK',
    '#LOC_GC_X_Need': 'Needs: ',
}

# 废弃键（早期误生成，源码已不用）
DROP = [
    '#LOC_GC_DIYKit_NeedsUtilsFormatBigValueFloatRemainder',
    '#LOC_GC_RecyclerWindow_RequiresUtilsFormatBigValueFloatEc',
]


def main():
    keys = json.load(io.open(KEYS, encoding='utf-8'))
    before = len(keys)

    for k, v in MANUAL.items():
        keys[k] = v
    for k in DROP:
        keys.pop(k, None)

    io.open(KEYS, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(keys, ensure_ascii=False, indent=1, sort_keys=True))
    print(f'键表: {before} -> {len(keys)}')
    print(f'  新增 {len(MANUAL)} 个手工键')
    print(f'  删除 {len(DROP)} 个废弃键')
    return 0


if __name__ == '__main__':
    sys.exit(main())
