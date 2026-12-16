//   ModuleConstructionKit.cs
//
//  Author:
//       Allis Tauri <allista@gmail.com>
//
//  Copyright (c) 2016 Allis Tauri

using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using AT_Utils;

namespace GroundConstruction
{
    public class ModuleConstructionKit : DeployableKitContainer
    {
        private readonly List<Transform> spawn_transforms = new List<Transform>();
        [KSPField] public string SpawnTransforms;

        private ATGroundAnchor anchor;

        public override void OnStart(StartState startState)
        {
            base.OnStart(startState);
            anchor = part.FindModuleImplementing<ATGroundAnchor>();
            if(string.IsNullOrEmpty(SpawnTransforms))
                return;
            foreach(var t in Utils.ParseLine(SpawnTransforms, Utils.Whitespace))
            {
                var transforms = part.FindModelTransforms(t);
                if(transforms == null || transforms.Length == 0)
                    continue;
                spawn_transforms.AddRange(transforms);
            }
        }

        #region Deployment
        protected override Vector3 get_point_of_growth() =>
            get_deploy_transform(Vector3.zero, out _).position;

        protected override Transform get_deploy_transform_unrotated(
            Vector3 size,
            out Vector3 spawn_offset
        )
        {
            var minT = part.transform;
            spawn_offset = new Vector3(0, size.y / 2, 0);
            if(spawn_transforms.Count > 0)
            {
                var alt = double.MaxValue;
                for(int i = 0, spawn_transformsCount = spawn_transforms.Count;
                    i < spawn_transformsCount;
                    i++)
                {
                    var T = spawn_transforms[i];
                    var position = T.position;
                    var t_alt = vessel != null ? vessel.mainBody.GetAltitude(position) : position.y;
                    if(t_alt < alt)
                    {
                        alt = t_alt;
                        minT = T;
                    }
                }
            }
            return minT;
        }

        protected override bool can_deploy()
        {
            if(!base.can_deploy())
                return false;
            if(!vessel.Landed)
            {
                Utils.Message(GCLoc.Loc("#LOC_GC_ModuleConstructionKit_CannotDeployConstructionKitUnlessLanded"));
                return false;
            }
            if(vessel.srfSpeed > GLB.DeployMaxSpeed)
            {
                Utils.Message(GCLoc.Loc("#LOC_GC_ModuleConstructionKit_CannotDeployConstructionKitWhileMoving"));
                return false;
            }
            if(vessel.angularVelocity.sqrMagnitude > GLB.DeployMaxAV)
            {
                Utils.Message(GCLoc.Loc("#LOC_GC_ModuleConstructionKit_CannotDeployConstructionKitWhileRotating"));
                return false;
            }
            return true;
        }

        private bool kit_is_settled =>
            vessel.srfSpeed < GLB.DeployMaxSpeed
            && vessel.angularVelocity.sqrMagnitude < GLB.DeployMaxAV;

        private readonly RealTimer settled_timer = new RealTimer(3);
        private readonly ActionDamper message_damper = new ActionDamper(1);

        private IEnumerable wait_for_ground_contact(string wait_message)
        {
            settled_timer.Reset();
            while(!settled_timer.RunIf(part.GroundContact && kit_is_settled))
            {
                if(!part.GroundContact)
                    message_damper.Run(() =>
                        Utils.Message(1, GCLoc.Loc("#LOC_GC_ModuleConstructionKit_NoGroundContact"), kit.Name));
                else if(!kit_is_settled)
                    message_damper.Run(() => Utils.Message(1, GCLoc.Loc("#LOC_GC_ModuleConstructionKit_KitIsMoving"), kit.Name));
                else
                    message_damper.Run(() =>
                        Utils.Message(1, GCLoc.Loc("#LOC_GC_ModuleConstructionKit_WaitMessage"), wait_message, settled_timer.Remaining));
                yield return null;
            }
        }

        protected override IEnumerable prepare_deployment()
        {
            foreach(var _ in base.prepare_deployment())
                yield return null;
            if(part.parent)
                part.decouple(2);
            yield return null;
            while(part.children.Count > 0)
            {
                part.children[0].decouple(2);
                yield return null;
            }
            foreach(var _ in wait_for_ground_contact(GCLoc.Cat("#LOC_GC_ModuleConstructionKit_DeployingKitIn", kit.Name, "#LOC_GC_ModuleConstructionKit_DeployingKitIn_Suffix", "\n")))
                yield return null;
        }

        protected override IEnumerable finalize_deployment()
        {
            foreach(var _ in base.finalize_deployment())
                yield return null;
            foreach(var _ in wait_for_ground_contact(GCLoc.Cat("#LOC_GC_ModuleConstructionKit_FixingKitIn", kit.Name, "#LOC_GC_ModuleConstructionKit_FixingKitIn_Suffix", "\n")))
                yield return null;
            if(anchor != null)
                anchor.ForceAttach();
            Utils.Message(6, GCLoc.Loc("#LOC_GC_ModuleConstructionKit_DeployedAndFixed"), vessel.vesselName);
        }
        #endregion

        #region Launching
        protected override bool can_launch()
        {
            if(!base.can_launch())
                return false;
            if(!vessel.Landed)
            {
                Utils.Message(GCLoc.Loc("#LOC_GC_ModuleConstructionKit_CannotLaunchConstructedShipUnlessLanded"));
                return false;
            }
            if(vessel.srfSpeed > GLB.DeployMaxSpeed)
            {
                Utils.Message(GCLoc.Loc("#LOC_GC_ModuleConstructionKit_CannotLaunchConstructedShipWhileMooving"));
                return false;
            }
            if(vessel.angularVelocity.sqrMagnitude > GLB.DeployMaxAV)
            {
                Utils.Message(GCLoc.Loc("#LOC_GC_ModuleConstructionKit_CannotLaunchConstructedShipWhileRotating"));
                return false;
            }
            return true;
        }

        protected override IEnumerator launch(ShipConstruct construct)
        {
            var launch_transform = get_deploy_transform(get_deployed_size(), out _);
            vessel_spawner.SpawnShipConstructToGround(construct,
                    launch_transform,
                    Vector3.zero,
                    null,
                    on_vessel_loaded,
                    null,
                    on_vessel_launched,
                    GLB.EasingFrames);
            yield return vessel_spawner.WaitForLaunch;
        }
        #endregion
    }
}
