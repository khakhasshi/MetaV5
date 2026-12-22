# COMMENCAL META V5 Chalk · VCS kinematics


[3D viewer](https://khakhasshi.github.io/MTB-Lab/#metav5) · [Idler variant](https://khakhasshi.github.io/MTB-Lab/#metav5-idler) · [Downloads](https://github.com/khakhasshi/MetaV5/releases/latest) · [中文](README.md)

![COMMENCAL META V5](gallery/Profile.jpg)

A photo reconstruction of the [COMMENCAL META V5 T-Type Chalk](https://www.commencal.com/en/bikes/bikes/enduro/meta%20v5/BT4MTRV5SG1.html). The [VCS suspension](https://www.commencal.com/en/landing-vcs.html) uses two co-rotating short links to guide a rigid rear triangle. Hidden pivot coordinates, tube sections and component shapes are inferred. This study has no load, fatigue or manufacturing validation.

Open MetaV5_Rig.blend in Blender 5.2 and press Space. For manual control select CTRL in collection 00, open Object Properties and set custom property 08 to zero. Use 01 for crank angle, 02 for steering, 03 for fork stroke, 04 for rear rise, 05 for cumulative coasting, 06 for pitch compensation and 07 for rollout. Set 06 and 07 to zero for a fixed frame. Mode 09 selects riding, fixed wheel or locked brake. The two bench modes solve crank rotation from rear travel under rigid engagement.

The 29-inch wheels, 160 mm fork, 150 mm rear travel, 210 × 55 mm shock and 32T × 28T drivetrain use native Blender transforms, drivers and Geometry Nodes. MetaV5.blend contains the frame, MetaV5_Bike.blend the static bike and Motion/MetaV5_Motion.blend a 13-second camera edit.

MetaV5_Idler.blend adds a drive-side smooth roller with a 124-link chain. At full travel the fixed-wheel reverse crank angle falls from 18.90° to 9.01°. The locked-brake angle changes from 2.14° to −7.76°. The sign reversal can transfer kickback to rebound. Real freehub overrun and backlash affect engagement. View the [interactive curves](https://khakhasshi.github.io/MTB-Lab/metav5.html) or see [build instructions](BUILD.md).

Original code by JIANG JINGZHE (khakhasshi) under [GPL-3.0-or-later](LICENSE), adapted from [Sandstone](https://github.com/khakhasshi/Sandstone) and [Enduro](https://github.com/khakhasshi/Enduro). Original art and measurements under [CC BY 4.0](LICENSE-ART). Credit JIANG JINGZHE (khakhasshi), link this repository and the license, and describe any changes. Third-party marks and reference images are excluded. No manufacturer affiliation.

Derived from [Stumpjumper](https://github.com/khakhasshi/Stumpjumper/tree/v1.0.0), [Nomad](https://github.com/khakhasshi/Nomad/tree/v1.0.0), [Slash](https://github.com/khakhasshi/Slash), [Sandstone](https://github.com/khakhasshi/Sandstone) and [Enduro](https://github.com/khakhasshi/Enduro) by JIANG JINGZHE (khakhasshi).
