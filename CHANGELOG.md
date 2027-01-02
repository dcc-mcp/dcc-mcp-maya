# Changelog

## [0.9.56](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.55...v0.9.56) (2027-01-02)


### Bug Fixes

* confirm Maya dispatch readiness and await scene reuse ([fa7ebe2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fa7ebe29ed4e8d125fb62eef37980b75b05467e6))

## [0.9.55](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.54...v0.9.55) (2026-12-31)


### Features

* confirm the Maya plug-in sidecar identity on demand ([05fbe6e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/05fbe6ee9d658fe9919985c344c45dd800249294))
* confirm the plug-in-owned Maya sidecar identity on demand ([cf960d3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cf960d34357b2f934e9346158ebbc3b9d99d9e1f))
* verify scene-bound Maya selections on the main thread ([#683](https://github.com/dcc-mcp/dcc-mcp-maya/issues/683)) ([459adc6](https://github.com/dcc-mcp/dcc-mcp-maya/commit/459adc6db702829f79a125d1ab2689c55d4f7080))

## [0.9.54](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.53...v0.9.54) (2026-12-29)


### Features

* **maya-dynamics:** add read-only nCache descriptor, attachment, and clock inspection ([#680](https://github.com/dcc-mcp/dcc-mcp-maya/issues/680)) ([6905407](https://github.com/dcc-mcp/dcc-mcp-maya/commit/69054076d3f4de6b1d09051462d68f52be2dd44b))
* **maya-geometry:** add typed export_usd tool ([#671](https://github.com/dcc-mcp/dcc-mcp-maya/issues/671)) ([b1fef9c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b1fef9c5872ff38f7a6220777dac8a830a0f8548))


### Bug Fixes

* avoid conflicting namespace and prefix flags in Maya FBX imports ([3bf1094](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3bf10949f4718335c09a25d8f10618d16c9ae3e0))
* avoid conflicting namespace and prefix flags in Maya FBX imports ([71adc08](https://github.com/dcc-mcp/dcc-mcp-maya/commit/71adc08b2853d85c015f3ad784657b967ceeb606))
* create passive Nucleus colliders on hosts without cmds.nRigid ([4888f70](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4888f70a451dcfbbcb589baa3f562f7986deae4a))
* map Nucleus substeps to the native subSteps plug ([150f84a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/150f84a24ec1fede7a3698506448633b9c4c8938))
* **maya:** report nCloth and solver clocks and verify scoped DG restoration ([539244f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/539244fcb5095ab6531e43b8069bfef0a77dccdf))
* **maya:** write nCloth cache data and scope optional DG evaluation ([00bd9bf](https://github.com/dcc-mcp/dcc-mcp-maya/commit/00bd9bf1466528a84c8cc280b6a4a976cf9208ea))
* reject empty or stale nCache write receipts ([58b9f61](https://github.com/dcc-mcp/dcc-mcp-maya/commit/58b9f61c638342ce76bfeac75af406118f1c51cf))
* use the native passive collider command when Maya lacks cmds.nRigid ([bb42fcf](https://github.com/dcc-mcp/dcc-mcp-maya/commit/bb42fcf1ea5ffb940974b98b57f2c191dda56651))
* write nCloth caches and optionally evaluate in DG mode ([efbd7e3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/efbd7e3fb1d735ac7f37f354c35812cddaf1d5ff))


### Documentation

* refresh the generated DCC Buddy host matrix pointer ([#669](https://github.com/dcc-mcp/dcc-mcp-maya/issues/669)) ([345beb1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/345beb140f25b973a19afab25d3e3b1dcc83dcc8))

## [0.9.53](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.52...v0.9.53) (2026-12-24)


### Features

* declare RecallContext metadata for all shipped skills ([5bda05a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5bda05aa761c3c81195152db5b01313ccd81891a))
* declare RecallContext metadata for all shipped skills ([af0ef27](https://github.com/dcc-mcp/dcc-mcp-maya/commit/af0ef2719a9a8a173ee714c628cf117a9fb5cdba))
* expose non-blocking current Maya instance identity ([43b1f33](https://github.com/dcc-mcp/dcc-mcp-maya/commit/43b1f33b0815f4f0a2ec2304fe60872218e66a61))
* expose read-only embedded Maya MCP instance identity ([dac20bc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/dac20bcd478bb9326230f235ddce446b36be8de7))


### Bug Fixes

* rename embedded instance lookup to avoid sidecar export collision ([01ceb72](https://github.com/dcc-mcp/dcc-mcp-maya/commit/01ceb72afbb9254f5def042dbf59698775ed9e48))


### Code Refactoring

* read published Maya instance identity through Core ([af382f2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/af382f20a3016f7a582dd44622f004445140d5fa))

## [0.9.52](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.51...v0.9.52) (2026-12-20)


### Bug Fixes

* **ci:** pin valid dcc-mcp/.github workflow SHA ([9037063](https://github.com/dcc-mcp/dcc-mcp-maya/commit/903706314f4bc77fae549706ce8cd7abd028dbb2))
* **ci:** use current VX toolchain workflow ([6b5b4d5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6b5b4d536a2480c5dc06071b3b764887295b317f))
* **ci:** use vx-org toolchain workflow ([c3ef49d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c3ef49d2a4cd1b2c09f97707d46709046bc93fa5))
* **docs:** preserve generated coverage-pointer and quickstart marker blocks ([cf2ae76](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cf2ae7607ef48b4435815db52dc2d1f4412bfab1))
* reject non-positive published schema versions ([50cc184](https://github.com/dcc-mcp/dcc-mcp-maya/commit/50cc184b5a17e2fae41e114bc25c37df5eed91d0))
* reject non-positive published schema versions ([6e05101](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6e05101eecee1e4b5c8bd4954f9a839a9ac4d8ff))


### Documentation

* **readme:** move Why Use It and Showcase ahead of Install for continuous reading ([f8b1e20](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f8b1e206de8560433cab55bd8bf288fe810bfb9d))
* **readme:** move Why Use It and Showcase ahead of Install for continuous reading ([3e97e18](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3e97e182a082969eb453137ec9c930b1d48c96f1))

## [0.9.51](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.50...v0.9.51) (2026-12-14)


### Bug Fixes

* make scene outline enumeration resilient to ls head kwarg quirk ([09b85ea](https://github.com/dcc-mcp/dcc-mcp-maya/commit/09b85ea5095290c6a80ddf15b5de9382c7c0fb36))
* make scene outline enumeration resilient to ls head kwarg quirk ([da58205](https://github.com/dcc-mcp/dcc-mcp-maya/commit/da58205444692952f7fe2f5a6bea3e5c434f46ac))


### Documentation

* **maya-rigging:** reconcile rigging standards with shipped contracts ([c993396](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c993396525297e90ac6af44245e4c4fe3cd9ca73))

## [0.9.50](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.49...v0.9.50) (2026-12-12)


### Features

* expose bounded Maya scene and mesh evidence ([8fd3c26](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8fd3c263b41b77ee5a4701868a75e3bafe7cde5d))
* refresh DCC Buddy branding for Maya ([19f63f4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/19f63f4b591dfb9c227d79465a5b00595460c9e0))
* refresh DCC Buddy branding for Maya ([9aca76f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9aca76f2a275816793f00849a0c98e3eb73679c6))


### Bug Fixes

* correct truncation marker and unknown modified state in scene context ([7f9d70d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/7f9d70d1e80416ff471d991cb4f1cc70d7b37377))
* use py37-safe call kwargs access in scene context test ([6121cce](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6121cce8b2d85a50dd9b9fef6ce232bab7a0e7ee))


### Documentation

* pin the reviewed DCC Buddy quickstart generator ([b17e867](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b17e867572c9fcf5b477f3b7d5b55fbe535c19d8))
* **skills:** add canonical 5-stage rigging standards to maya-rigging ([#649](https://github.com/dcc-mcp/dcc-mcp-maya/issues/649)) ([c1b2d97](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c1b2d977443bdd0911bf1e534b0fdf715b5edf2f))

## [0.9.49](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.48...v0.9.49) (2026-12-11)


### Features

* add read-only scene health audit and clearance tools ([95b09eb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/95b09eb897f42de949a5461a0836d81ce06ca041))
* add read-only scene health audit and clearance tools ([cfcf8fb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cfcf8fbf14af3f01f32b35443ba2bc3a1c2d5704))


### Bug Fixes

* close scene-audit review findings on instances and aliases ([950fc24](https://github.com/dcc-mcp/dcc-mcp-maya/commit/950fc2483d7be39808c860f6b9f8b6da71f3f449))
* harden scene audit findings and clearance unit semantics ([363b0b1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/363b0b1e921798175c88c5005f0fc99cfc1479cd))
* **packaging:** address managed hook review findings ([a9133ef](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a9133ef92edace71d93058807142113e79811012))
* **packaging:** refresh managed userSetup hook on portable upgrades ([b78b196](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b78b196120618c54d21802880960dc55a2ae3026))
* **packaging:** refresh managed userSetup hook on portable upgrades ([dd0c9a7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/dd0c9a720bca81b9c751af2fa73d5718573ed7a7))
* shorten clearance tool description to fit size budget ([935f46a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/935f46a23e66d71062d0e0e981f942eb5c436272))

## [0.9.48](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.47...v0.9.48) (2026-12-10)


### Bug Fixes

* emit parseable JSON for execute_python JSON results ([6e7525b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6e7525b75c029f49cf972885c182ed6f5b546ccf))
* emit parseable JSON for execute_python JSON/VALUE results ([9979d52](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9979d529abf35ac79b30642dade8e06e773c74ba))
* forward native host_dispatcher to HostExecutionBridge ([#636](https://github.com/dcc-mcp/dcc-mcp-maya/issues/636)) ([73addf1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/73addf1845c908a2f958d4f9e4dd5d3746eeaf93))
* freeze execute_python results inside the execution boundary ([037ea74](https://github.com/dcc-mcp/dcc-mcp-maya/commit/037ea748eb1d9b4ca97514609450ab8d577b61ab))
* harden execute_python result serialization ([3cd204c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3cd204c1b228b3ddebd43ad0436809c85f1864c5))
* honor JSON contract and Core envelope in execute_python ([24a6f61](https://github.com/dcc-mcp/dcc-mcp-maya/commit/24a6f6175185e84278a0d606d85fefae03aef8f6))
* ignore superseded registry retries after newer publication ([95165be](https://github.com/dcc-mcp/dcc-mcp-maya/commit/95165be877d3153c58222e162930e354d4a38db9))
* keep registry retry pending across successive lock contentions ([8e73161](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8e7316181afa7ec40ee06473157792576e1622dc))
* keep retry worker active until its exit is committed ([7302085](https://github.com/dcc-mcp/dcc-mcp-maya/commit/73020851352e12e942213d9a85eb5b5f3d9b6f77))
* **launch:** dispatch new scene and honor explicit bootstrap module ([e775919](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e775919ba9af513601f1691b420f22bdd25f178c))
* **launch:** require explicit readiness and validate tools/call results ([4500db1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4500db1440c02ad46e1547dc4a28bb2c00d0bde3))
* **launch:** reuse an existing routable Maya before spawning a host ([88644cf](https://github.com/dcc-mcp/dcc-mcp-maya/commit/88644cf2d3a168909afbd05ae255c7a579b371a4))
* **launch:** reuse an existing routable Maya before spawning a host ([7994d79](https://github.com/dcc-mcp/dcc-mcp-maya/commit/7994d797866c72b34c70f7142dd2db41372299bc))
* **launch:** verify routing before reporting a reusable Maya ([0b61690](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0b61690da566185b5002f3a3215d45837e651ae4))
* load the Maya plug-in safely in batch mode ([cf10f3f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cf10f3f36c9b392a5076b9c37af822f3ca400359))
* publish native MCP state in embedded registry rows ([09c334d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/09c334dc3ea59583d2f692aa070d795815af5b4e))
* retire userSetup auto-loaded server before headless mayapy serving ([#635](https://github.com/dcc-mcp/dcc-mcp-maya/issues/635)) ([7cb272d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/7cb272d3db031049dee4a4cb8c5180d343f7c65d))
* retry embedded registry metadata patch after lock contention ([d61a3f8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d61a3f84cca5ce2dcc6e0a6914fd32f35b4f2bf6))
* skip MCP plug-in auto-load in batch Maya sessions ([fae4c6b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fae4c6bb068d666f125ae5085767f27b062d55a9))
* skip MCP plug-in auto-load in batch Maya sessions ([10eb589](https://github.com/dcc-mcp/dcc-mcp-maya/commit/10eb589c960a187d8743677f53ce84debe4d45ee))


### Documentation

* clarify viewport capture focus ([4a3e16c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4a3e16ca29ef9f17060aff613d954d9a6c8f2dc2))
* correct Maya runtime guidance ([065241b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/065241be0614073464726d3885a9801a4e26d7f1))
* translate Maya snapshot guidance ([b85fc38](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b85fc38f01102a6d7b1dcbe1d6c16710fbee0608))

## [0.9.47](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.46...v0.9.47) (2026-12-05)


### Bug Fixes

* preserve public Arnold texture bindings ([6af93a1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6af93a18f384865d7ffc4719d9622e0196cc7b4c))
* resolve registry dir through Core ([#631](https://github.com/dcc-mcp/dcc-mcp-maya/issues/631)) ([58b811e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/58b811ed0e5cb799f4683e959696bb0168e7e730))
* verify Maya setup against the selected release ([8db2942](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8db294250feaa9d483cd93581800c52a7897fd2e))
* verify the declared Core floor in Maya 2022 CI ([bb71bd6](https://github.com/dcc-mcp/dcc-mcp-maya/commit/bb71bd6bee89c416a2fdc3d98c564c8f975e4ff3))


### Documentation

* clarify CLI upgrades and routing ([71c12c7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/71c12c7df0dbb1fc1e15a8823beeefd25a57cd3e))
* make dccmcp CLI the standard install path ([#628](https://github.com/dcc-mcp/dcc-mcp-maya/issues/628)) ([1fe96ed](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1fe96ed80f4ff2462083c8c554f39dd34ab1581c))
* refresh Maya agent CLI guidance ([0f30c12](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0f30c1205c3be5783b68a1d6a5e7ae469c2531db))

## [0.9.46](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.45...v0.9.46) (2026-12-02)


### Features

* add Maya modeling validation skill ([71ea967](https://github.com/dcc-mcp/dcc-mcp-maya/commit/71ea967b5120058e79622bc3c0e1ae6271d22d1e))
* adopt dcc-mcp-core 0.22.2 and migrate CLI docs to dccmcp ([#621](https://github.com/dcc-mcp/dcc-mcp-maya/issues/621)) ([1e6579d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1e6579d4f7a640cf69d1e865b27b315ff0855544))
* complete render, texture, rigging, and sidecar issue closures ([#619](https://github.com/dcc-mcp/dcc-mcp-maya/issues/619)) ([ab53e4f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ab53e4f01f86f9d24e13016fb9ccbca7aaa2de86))
* **maya-mesh-ops:** add typed extrude, bevel, inset, boolean, and edge-loop verbs ([#622](https://github.com/dcc-mcp/dcc-mcp-maya/issues/622)) ([8944099](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8944099d8bf925c6697e928ba132cf902c4e4be9))


### Bug Fixes

* align Maya registration with Core updates ([ae13fc2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ae13fc26a73b2319c6b39f008dd577714ed66944))
* complete Maya modeling evidence ([18c7917](https://github.com/dcc-mcp/dcc-mcp-maya/commit/18c7917c14b70391243711e7ead8501486f961a9))
* harden Maya model evidence ([aa22000](https://github.com/dcc-mcp/dcc-mcp-maya/commit/aa220006703e4b54d87d6b82fefce20464159268))
* harden Maya modeling validation ([a8131bc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a8131bcef05320201b585b80af4d39560a1a2953))
* harden Maya modeling validation evidence ([3bf9cbf](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3bf9cbfe7575cdaed32a688315525a19b46dc45f))
* pin legacy Python CI runners ([7dbbbd9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/7dbbbd935563fe40fb2b41650208dd47cd3f13c8))
* reject Maya components in array verification ([cae1326](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cae13261edf5705e9fbb5f1bae09aeebeb88b530))
* require Core 0.20.54 for Maya modeling validation ([3acb090](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3acb090a91ff9b45083d345f2ec517f12c1c9c4f))
* support legacy Python CI ([1a88096](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1a88096551bdc0490944a7b7444b697d5f81b94c))


### Documentation

* refresh the generated DCC-MCP host matrix pointer ([#615](https://github.com/dcc-mcp/dcc-mcp-maya/issues/615)) ([d19f64a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d19f64af3788211067c120d48445220a4ee305b0))

## [0.9.45](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.44...v0.9.45) (2026-11-01)


### Bug Fixes

* enforce arbitrary-script policy across all code-bearing tools ([26ecf7e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/26ecf7ef3aa7b7a0f9c060b41619f9da01f4de2b))
* extend arbitrary-script policy to maya-dev and plugin loading ([007773d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/007773d956b0c7b152f50da8da49952d4ea2e8c9))
* prove undo chunk ownership before rolling back verified mutations ([3c6ab97](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3c6ab9777920b7f2e49980e8cb62ab0bc88cf7d7))

## [0.9.44](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.43...v0.9.44) (2026-10-28)


### Features

* forward trusted UI runtime options ([b3f727d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b3f727da66a65e059a80e39bc7037bdc71a7a634))


### Bug Fixes

* audit keyword as a standard library module ([0fe375e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0fe375e5ba5ad1074dce3d2b841c66b8fc7b4e9b))
* audit keyword as a standard library module ([be0df05](https://github.com/dcc-mcp/dcc-mcp-maya/commit/be0df055ece98857b3a55f5b1c63442990f30898))
* correct macOS module tokens and viewport output discovery ([9413252](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9413252e3ddf1c7cd8b16f014820c4e4b5a0708f))
* **docs:** restore project Pages assets and navigation ([d08f46a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d08f46a64ff74756c465e67a9d3d5916eafa912b))
* **docs:** restore project Pages assets and navigation ([7d4bd4e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/7d4bd4e88bd1e180c922e3483c18cdec97fb5330))
* preserve native animation infinity modes in readback ([2f7b177](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2f7b177ce3db6d39e4fdd4f7f6146f475d7fb039))


### Documentation

* clarify cooperative Windows standalone shutdown boundaries ([102b51f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/102b51f3da15b92ef69d787c7c1cd555f1e223e5))
* label standalone wrapper as a shutdown skeleton ([22a64a5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/22a64a53a515b33550f519dd367ecb4f16f027b3))
* refresh the generated DCC-MCP host matrix pointer ([04f9140](https://github.com/dcc-mcp/dcc-mcp-maya/commit/04f91403b76c635161e15188d68e52d3299abf42))
* **standalone:** document Windows graceful shutdown for headless mode ([f50abd9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f50abd98eb9cb7fe8941707efda82803d90449e3))
* **standalone:** document Windows graceful shutdown for headless mode ([43a90a3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/43a90a3cc4bea84989a9ce5519a4ea1f52e92b5d))

## [0.9.43](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.42...v0.9.43) (2026-10-24)


### Bug Fixes

* enable selected render camera temporarily ([0c1fa4f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0c1fa4f9436757855cad5e8773d49bd1c4fc43de))
* isolate selected camera output and restore flags ([9d435e5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9d435e5b9b7077d02bae325a6238bd0cfb7ac2cf))
* normalize render camera DAG paths ([19199c3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/19199c376db5aa3c9ec3a8dc64685c3b1fc2be3a))
* normalize render prefixes for Maya paths ([f78f3e5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f78f3e5c1077f19ecce15ca8a70601e11c5a5d76))
* preserve unique camera DAG identity ([a1162a9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a1162a92f098a9f18a3499a8f2beee46e1805cda))
* reject ambiguous cameras before type queries ([a23af12](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a23af12b1200cb6e5617b9bfa943d39f22a6b41f))
* remove server lifecycle controls from Maya menu ([af2a698](https://github.com/dcc-mcp/dcc-mcp-maya/commit/af2a698efa381308ff602fe71bc91bb3bc4dcc75))
* report configured view transform in frame renders ([706124c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/706124c35f25ad4cde97b7d6765f0056cfb8437a))
* report unisolatable render cameras safely ([463fe2e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/463fe2e4d663ce1c0a5ae9d5494d980a745a4d14))
* respect Maya host tick intervals ([#597](https://github.com/dcc-mcp/dcc-mcp-maya/issues/597)) ([3d1d31e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3d1d31e4d2944648976c92fe5ab1d9c6d4c2b824))
* retain bake results when cleanup fails ([df9b996](https://github.com/dcc-mcp/dcc-mcp-maya/commit/df9b99689ed496876c88d559fd34528c2aa8efab))
* simplify Maya menu to admin and version information ([2e98588](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2e98588f4e9b6805a91391ac72a0cd19736a9441))
* simplify Maya menu to admin and version information ([397ecf0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/397ecf0927d41e37a05fdefc048eaf7cc32f8717))
* use supported diffuse texture sampling contract ([2a3ae26](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2a3ae263bd820106fb625a9b606bca6bcba73d15))
* validate bake outputs and restore scene state ([079efcf](https://github.com/dcc-mcp/dcc-mcp-maya/commit/079efcf42d3800a4c7919fb29b9c7e373eb54d93))

## [0.9.42](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.41...v0.9.42) (2026-10-22)


### Bug Fixes

* report locked install backups as deferred cleanup ([#590](https://github.com/dcc-mcp/dcc-mcp-maya/issues/590)) ([e5a4e03](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e5a4e035ad0d332d29d2f64de062607c29fe75f3))

## [0.9.41](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.40...v0.9.41) (2026-10-22)


### Bug Fixes

* keep automatic Maya startup free of viewport popups ([#588](https://github.com/dcc-mcp/dcc-mcp-maya/issues/588)) ([173e071](https://github.com/dcc-mcp/dcc-mcp-maya/commit/173e07115f9d9757328b43e376fd8a6a6c9608f5))
* keep Maya gateway loopback-only by default ([#587](https://github.com/dcc-mcp/dcc-mcp-maya/issues/587)) ([1b40efc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1b40efc668da291c03649c6aaed1a3d309b89a47))

## [0.9.40](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.39...v0.9.40) (2026-10-22)


### Bug Fixes

* align install publication bytecode digest ([674ff7d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/674ff7d4a4ced2ca4de80cad7e37a3ea2513a9ac))
* make Maya lifecycle installs self-contained ([668d9fe](https://github.com/dcc-mcp/dcc-mcp-maya/commit/668d9feb68a55dcdc4fdf6be56463b78c2e0c49a))


### Documentation

* clarify Maya startup diagnostic safety ([a99fa26](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a99fa260d579a24d9779d480a7019eeab310e50e))
* clarify Maya startup diagnostic safety ([0a58a0e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0a58a0eac1ce365b31cbd647e13eedea5aef5626))

## [0.9.39](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.38...v0.9.39) (2026-10-21)


### Bug Fixes

* unblock Maya startup and main-thread standalone requests ([a172887](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a172887933c51f000b1d487b594f4e97b15fcd45))

## [0.9.38](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.37...v0.9.38) (2026-10-19)


### Bug Fixes

* bound the shared bootstrap JSONL on the watch side too ([89eb2d4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/89eb2d4bca9664e77c26e31ade08f30ddd484e6c))
* **install:** initialize Maya standalone during preflight ([b9dfe94](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b9dfe947e8850ba39af5c2917b3ae15a6f6e0139))
* **install:** initialize standalone for mayapy preflight ([fffc964](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fffc964c20ac90ca1dc838bd60ce50a1f718f0c3))

## [0.9.37](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.36...v0.9.37) (2026-10-17)


### Code Refactoring

* remove third-party version dependency from Maya runtime ([#575](https://github.com/dcc-mcp/dcc-mcp-maya/issues/575)) ([ba0bb86](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ba0bb8688585063631b17eade154654fda124d2b))

## [0.9.36](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.35...v0.9.36) (2026-10-17)


### Bug Fixes

* bundle compatible packaging in offline Maya module ZIPs ([#572](https://github.com/dcc-mcp/dcc-mcp-maya/issues/572)) ([#573](https://github.com/dcc-mcp/dcc-mcp-maya/issues/573)) ([2399bb6](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2399bb6ecd3f095a0e34d5b5051957e3fddae1e4))

## [0.9.35](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.34...v0.9.35) (2026-10-10)


### Features

* **import-to-scene:** declare source unit and up axis on import ([6285152](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6285152d2e06ce28e08c3405e3da529c70976b47))


### Bug Fixes

* dispatch scene resource refreshes on the main thread ([#569](https://github.com/dcc-mcp/dcc-mcp-maya/issues/569)) ([3acde89](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3acde897e0bd3f025db97cb975fe480d781d6502))
* raise declared dcc-mcp-core floor to 0.20.0 ([#554](https://github.com/dcc-mcp/dcc-mcp-maya/issues/554)) ([d264801](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d264801bd63086ab3a268aba9c4ed31f19945fc0))


### Documentation

* **import-to-scene:** state that unit/up-axis declarations are OBJ-only ([#567](https://github.com/dcc-mcp/dcc-mcp-maya/issues/567)) ([6c387c0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6c387c0ca0e5460d951c980f7643d9c256948444))
* **readme:** add the generated DCC-MCP host matrix pointer ([#564](https://github.com/dcc-mcp/dcc-mcp-maya/issues/564)) ([5614eb3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5614eb3fe594222a87bef94031b321bf5acee431))
* refresh the generated DCC-MCP host matrix pointer ([#570](https://github.com/dcc-mcp/dcc-mcp-maya/issues/570)) ([5240742](https://github.com/dcc-mcp/dcc-mcp-maya/commit/524074209e2b58cbb1a41a4f63a1cbf9522a1a7b))

## [0.9.34](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.33...v0.9.34) (2026-10-05)


### Bug Fixes

* de-flake the GUI readiness probe wait test ([2a4c736](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2a4c7361f3e809226444b82cd66bf6e2fd59845d))
* dedupe userSetup failure records against core and harden the JSONL channel ([4bfbca8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4bfbca8e273b7bae59c582221a755f77e1025e8d))
* drop the deprecated INSTALL_SOP_SCHEMA_VERSION alias ([#558](https://github.com/dcc-mcp/dcc-mcp-maya/issues/558)) ([84dcaa4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/84dcaa45660b04ed608e133338fa861fa9cc8992))
* keep the local userSetup record when core cannot capture it ([83f080d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/83f080d1adad0d71ee8964888acc25867e4fcdb2))
* rotate before overflow and keep rotated records readable ([f7c6613](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f7c6613208fc9611fd8646f10a7e1bc74b34ad4b))
* write the shared bootstrap JSONL with LF endings from the watchdog ([5596561](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5596561dc661c883c26befb7d377870069fba605))

## [0.9.33](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.32...v0.9.33) (2026-10-01)


### Bug Fixes

* keep scene-event ids whose scriptJob kill failed ([#557](https://github.com/dcc-mcp/dcc-mcp-maya/issues/557)) ([7f95561](https://github.com/dcc-mcp/dcc-mcp-maya/commit/7f955612b5b1ecbdedfcca1238d22cf729b0d978))
* keep scriptJob teardown on Maya's main thread during stop/restart ([874b61e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/874b61e65c2ac688ff16a3707e8bf061b72f064e))

## [0.9.32](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.31...v0.9.32) (2026-09-30)


### Features

* serve standalone Maya through official Mayapy entrypoint ([#553](https://github.com/dcc-mcp/dcc-mcp-maya/issues/553)) ([9f24211](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9f24211b058e391a7bd376c2ccccc4fb8fcab460))
* **userSetup:** make a hanging auto-load observable with started/finished markers ([55fa620](https://github.com/dcc-mcp/dcc-mcp-maya/commit/55fa620cd41c66e9333fd433f0f2fbe5896df4c6))


### Bug Fixes

* **ci:** install package in editable mode before release tests ([1eff754](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1eff754a0106cb34007d0c6ebdfbf0ee4fba1419))
* make Maya plug-in auto-load reliable and never silent ([#550](https://github.com/dcc-mcp/dcc-mcp-maya/issues/550)) ([5f75bc9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5f75bc9345a00d07527258430c0ac2fc6f7cf718))
* **userSetup:** report auto-load failures and keep cmds.evalDeferred ([80fcf4c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/80fcf4c362bcc2a30858ef4dc18cb741dbc6f7fb))
* **userSetup:** report auto-load failures and keep cmds.evalDeferred ([80fcf4c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/80fcf4c362bcc2a30858ef4dc18cb741dbc6f7fb))


### Documentation

* fix VitePress dead links and add ZH integration mirrors ([7178b24](https://github.com/dcc-mcp/dcc-mcp-maya/commit/7178b242d0b1417469de39a0c964c398acc538d5))
* single-source agent contract into AGENTS.md ([6bb6b3e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6bb6b3e7b9611acb62bc5eff3055458773439670))

## [0.9.31](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.30...v0.9.31) (2026-09-23)


### Features

* single-source adapter version and startup drift self-check ([#541](https://github.com/dcc-mcp/dcc-mcp-maya/issues/541)) ([5b2132d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5b2132dea531317a0c8dfb45f752200fed55fa48))


### Bug Fixes

* **install:** read the report schema version from Core's published document ([76920e5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/76920e5b7ece64f5c5e96fbaff4f9418daa8b955))
* **server:** resolve default MCP port before handing options to core ([#540](https://github.com/dcc-mcp/dcc-mcp-maya/issues/540)) ([d6a9404](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d6a940461fb5bb38ccfaa5f632feec0fbca54488))
* **version-check:** report dist-info granularity and harden the py3.7 scan fallback ([#542](https://github.com/dcc-mcp/dcc-mcp-maya/issues/542)) ([2ad0ad1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2ad0ad1299776715e4a2f55e400dc655489e29ce))

## [0.9.30](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.29...v0.9.30) (2026-09-23)


### Bug Fixes

* **packaging:** retry transient PyPI fetches and annotate optional plug-in record ([3f2e058](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3f2e058c6c118e35568f290ef8d2f41f9eb08c69))

## [0.9.29](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.28...v0.9.29) (2026-09-22)


### Features

* add maya-compositing and maya-plugins skills ([#532](https://github.com/dcc-mcp/dcc-mcp-maya/issues/532)) ([9206279](https://github.com/dcc-mcp/dcc-mcp-maya/commit/92062793c2591629fc8dd1327e1c43082d4909a7))


### Bug Fixes

* **ci:** unblock Release build job so wheels reach PyPI again ([9bcb68b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9bcb68b9f76dae5b444dcc7e28f3143b005daa35))
* **dynamics:** constrain cmds field create flags and harden nCache deletion ([#530](https://github.com/dcc-mcp/dcc-mcp-maya/issues/530)) ([437da3c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/437da3c8a5900633142cc14470df63e3c10d3e3b))
* **dynamics:** guard compound field attributes on the create and edit paths ([0fbf632](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0fbf632a514d4bd468c5de19adfc44a1fe8fe699))
* **plugins:** exclude directories from inventory and key diagnosis off registered state ([#533](https://github.com/dcc-mcp/dcc-mcp-maya/issues/533)) ([f01075e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f01075e4bfccefa271cd7a45bca0562e8c46a83f))
* **plugins:** only .bundle may be a directory in the plug-in inventory ([91ba100](https://github.com/dcc-mcp/dcc-mcp-maya/commit/91ba100e36e36cf041a2451ee2b23155f263306e))

## [0.9.28](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.27...v0.9.28) (2026-09-22)


### Features

* **dynamics:** add maya-particles skill, Nucleus nCloth/nCache tools and Bifrost simulation cache ([2979a76](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2979a768edd3d22d289c8e4ddf39608d0074d481))
* **dynamics:** add nParticle skill, Nucleus nCloth/nCache tools and Bifrost simulation cache ([06847b7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/06847b7a200db76a193cfbed4f8696157f841deb))
* **render:** add maya-render-setup skill for render layers, AOVs and comp output planning ([1c25de2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1c25de20f4b50d16d33fd5356b72ed6b3cddeafd))


### Bug Fixes

* **dynamics:** use real Maya cache flags and drop unsupported instancer cycle ([526aaf1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/526aaf145db8813cfddb6844dad97dbd2b06b7b1))
* **nucleus:** make cache deletion refuse to guess nodes or files ([da13903](https://github.com/dcc-mcp/dcc-mcp-maya/commit/da139033f7fb1458d6c1359c003d0d05cce9498c))
* **nucleus:** match exact cache file names when deleting cached files ([b2d1cec](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b2d1cec62a4e7b42291b499659501c77aceeaff8))
* **tests:** avoid staticmethod factory call in class body for Python 3.7-3.9 ([cce9c17](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cce9c178adbf8c4cd15e707af5fcfb9f27e70580))


### Documentation

* **dynamics:** document gravity tool split and keep create_gravity_field ([f6d3211](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f6d3211602947cedf9fb5b274081cc779fba291c))
* **rigging:** generalize joint orientation workflow ([f50f65c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f50f65ca265f23fee9805e5080dfc28ab5a1c122))

## [0.9.27](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.26...v0.9.27) (2026-09-12)


### Features

* add typed texture binding ([e4316f5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e4316f5412d20641ad206e8cac39f44e29392301))


### Bug Fixes

* activate renderer before texture baking ([567d413](https://github.com/dcc-mcp/dcc-mcp-maya/commit/567d413dfcf20a8ee11bfa3358c40464bc572e44))
* address texture binding review ([286081a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/286081a574a9a016c78b91f1dcfbf47874e94463))
* default texture baking to Arnold ([6d45e58](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6d45e5857011348b2d28a605fef97f0c563f3198))
* harden geometry import skill contract ([c17d4fd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c17d4fd20f7e5c839b1e4b5c0fca6e46f18d753f))
* keep audit docs and tests py37 compatible ([545a6a6](https://github.com/dcc-mcp/dcc-mcp-maya/commit/545a6a660096fd3ce9f8f7aa3ea3f3e9109c3d9b))
* prepare native geometry import translators ([fad9c3c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fad9c3c66790a503624b28d094dc223a2a1b8e28))
* query UV sets without mutating scene state ([d5390d4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d5390d49aadda28385fe2ebc93d82d644eac38ed))
* register scene render tool ([8c69a2e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8c69a2ecffd3f7bcf0b1421a5f2c3715f9203537))
* stabilize backend job routing tests ([9d15eee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9d15eee9add65e89b628ff9cd97dfaec0fffe03f))


### Documentation

* add canonical agent quickstart ([#516](https://github.com/dcc-mcp/dcc-mcp-maya/issues/516)) ([fd2a4da](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fd2a4daf9092cd09478cc109a557d6f36902f282))
* record SpeedTree import acceptance gaps ([71d63f9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/71d63f94288bc2799bcfee66f68669316e0e0faf))
* **rigging:** guide mesh-informed joint placement and orientation ([793d1ba](https://github.com/dcc-mcp/dcc-mcp-maya/commit/793d1ba7b48cfd593be00d72cabce63635e5974e))

## [0.9.26](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.25...v0.9.26) (2026-08-29)


### Features

* add AssetSync controller editability evidence ([f5f5fca](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f5f5fcab9bae64c8cd35ad5ad9794e0061f8b035))
* add AssetSync texture dependency evidence ([5580457](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5580457eb9eb9a8d977f8765aa8c3740134a4962))
* preserve AssetSync skeleton editability ([1fa59b6](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1fa59b635e9b9f594eba5c7394d24aabf01f1e2e))


### Bug Fixes

* improve AssetSync Arnold lookdev ([12caf48](https://github.com/dcc-mcp/dcc-mcp-maya/commit/12caf48456740753ff89cb63a3f6faaf0dc5a352))
* refine AssetSync v2 fur lookdev ([69433b1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/69433b1fec4acb3292492f30b208cfe60abf9d5d))
* render AssetSync v2 showcase with Arnold ([76f2ac3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/76f2ac313168631038e43f847e1a6dd522bbfad2))
* restore AssetSync v2 wings and fur ([4f8e880](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4f8e880f5a914f175c1224427edc8457d207fc1d))


### Documentation

* add editable wing controls showcase ([f1f4588](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f1f45885b49a8a5412b44feaeca000f4925102eb))
* update Arnold honeybee showcase ([30ae793](https://github.com/dcc-mcp/dcc-mcp-maya/commit/30ae7930c235fc9dee9afdf75dec49b0065fb2be))

## [0.9.25](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.24...v0.9.25) (2026-08-27)


### Features

* add Maya modeling recipe pack ([365b4d8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/365b4d84323754a7d353a2bf663d1f39cdf964cc))


### Bug Fixes

* harden large-scene handoff contracts ([a98ce50](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a98ce504a8a2a639a6f36da5fbb94e992092c51d))
* honor explicit GUI registry path ([e97107c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e97107cb5f0b6ad8a6bc3f0cafc73338cd57bedc))
* make mirror recipe contract truthful ([5f2c30d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5f2c30dc41d5eaa0a39fb84b3b3c3c02a7b1a8a4))

## [0.9.24](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.23...v0.9.24) (2026-08-25)


### Features

* add Maya install lifecycle ([#499](https://github.com/dcc-mcp/dcc-mcp-maya/issues/499)) ([f2171b7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f2171b7d25f8368022172218c0f25fd3e36be74e))
* add typed Maya animation and rigging vocabulary ([6e83dea](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6e83dea44d3e09954d40480dacad044ae3911cb7)), Refs [#493](https://github.com/dcc-mcp/dcc-mcp-maya/issues/493)
* add typed polygon modeling vocabulary ([#500](https://github.com/dcc-mcp/dcc-mcp-maya/issues/500)) ([851e892](https://github.com/dcc-mcp/dcc-mcp-maya/commit/851e89286704c4d6e7f61a3386e6aff9ad9ff9e1))


### Bug Fixes

* diagnose Maya GUI bootstrap readiness ([#498](https://github.com/dcc-mcp/dcc-mcp-maya/issues/498)) ([81736ed](https://github.com/dcc-mcp/dcc-mcp-maya/commit/81736ed5702cd8c91b88bd2f2d26c4d920dda955))
* dispatch Maya sidecar feedback builtin ([#504](https://github.com/dcc-mcp/dcc-mcp-maya/issues/504)) ([7f2cc7e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/7f2cc7e407204316f8f0cc848316aa296c0dc43f))
* reject unavailable Maya viewports ([#505](https://github.com/dcc-mcp/dcc-mcp-maya/issues/505)) ([242d406](https://github.com/dcc-mcp/dcc-mcp-maya/commit/242d4064c392ee3f8d163e623556e9c78e68b29c))
* restore Core 0.20 compatibility ([#507](https://github.com/dcc-mcp/dcc-mcp-maya/issues/507)) ([53e1902](https://github.com/dcc-mcp/dcc-mcp-maya/commit/53e19027d69709d973fb60ba154c5d0b80fd5557))
* select compatible pip bootstrap requirement ([8b4b9d1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8b4b9d1286e5cc1538c8ca9767daeb78616f8342))

## [0.9.23](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.22...v0.9.23) (2026-08-12)


### Features

* add typed editable guide curves ([#481](https://github.com/dcc-mcp/dcc-mcp-maya/issues/481)) ([7420084](https://github.com/dcc-mcp/dcc-mcp-maya/commit/74200848504cfe11515b43dfbf92cfddaf1b5edf))

## [0.9.22](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.21...v0.9.22) (2026-08-11)


### Bug Fixes

* support Maya 2026 FBX export ([#478](https://github.com/dcc-mcp/dcc-mcp-maya/issues/478)) ([1efd6d4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1efd6d4a688538d60bfeba0aa75b795f55f1b872))

## [0.9.21](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.20...v0.9.21) (2026-08-10)


### Bug Fixes

* accept typed Maya attribute values ([#476](https://github.com/dcc-mcp/dcc-mcp-maya/issues/476)) ([d154488](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d154488406776f01fba3cc2bdf624e9b30b077e3))

## [0.9.20](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.19...v0.9.20) (2026-08-10)


### Bug Fixes

* ignore non-image Arnold render outputs ([#473](https://github.com/dcc-mcp/dcc-mcp-maya/issues/473)) ([ace7ebe](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ace7ebecc664a23c7f909fd29406610cf88cd965))

## [0.9.19](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.18...v0.9.19) (2026-08-10)


### Bug Fixes

* support Arnold rendering in Maya 2026 ([#471](https://github.com/dcc-mcp/dcc-mcp-maya/issues/471)) ([af0195c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/af0195c404de924da9e7c6b7ab49c062b0ff1200))

## [0.9.18](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.17...v0.9.18) (2026-07-31)


### Features

* add ocio lookdev rendering controls ([3117892](https://github.com/dcc-mcp/dcc-mcp-maya/commit/311789225f165156447b3ac544a5f9da36622067))


### Bug Fixes

* report imported nodes and frame viewport camera ([#465](https://github.com/dcc-mcp/dcc-mcp-maya/issues/465)) ([391f474](https://github.com/dcc-mcp/dcc-mcp-maya/commit/391f474635b92a0b7dcee45bed2d363e9d384c7e))
* **scene:** fit the selected camera view ([#468](https://github.com/dcc-mcp/dcc-mcp-maya/issues/468)) ([c1bfb2c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c1bfb2cdc87a1ec832e1b5ff4d853bb7300efae7))


### Documentation

* add Maya round-trip showcase ([#467](https://github.com/dcc-mcp/dcc-mcp-maya/issues/467)) ([cc453d3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cc453d377ce7568583e60f33aa2275e18bd4d662))
* show Dragon remesh wireframe ([#469](https://github.com/dcc-mcp/dcc-mcp-maya/issues/469)) ([5facf36](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5facf36cadaac8e198407717d32a49ee37a6c173))

## [0.9.17](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.16...v0.9.17) (2026-07-24)


### Features

* unify Maya menu with Copy Instance ID, Server Info, and About ([79e97f6](https://github.com/dcc-mcp/dcc-mcp-maya/commit/79e97f6d30c1bd89e621af48fd324ff500c40b2e))


### Bug Fixes

* raise __skill__ stub budget from 1KB to 1.25KB ([0581dc8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0581dc864e04e173b2af04d43ebe36de2ac9cd61))
* raise capability manifest per-record budget from 640B to 850B ([ef17fd4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ef17fd41b48ab3ff2e8c64a942c1d86fdf0cf9e1))
* use host_pid instead of pid for sidecar registry assertion ([97f1583](https://github.com/dcc-mcp/dcc-mcp-maya/commit/97f1583d617de4c1ab7c9b8188678334ae420d3a))


### Documentation

* document CLI install and updates ([4d8fb1a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4d8fb1afb97816f0b1feb4925f143662fad7f869))

## [0.9.16](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.15...v0.9.16) (2026-07-19)


### Bug Fixes

* align adapter contracts and branding ([b4142c2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b4142c26fdbc87c07ab1e6078d61d37a23dd83f6))

## [0.9.15](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.14...v0.9.15) (2026-07-18)


### Bug Fixes

* schedule userSetup on Maya deferred queue ([#458](https://github.com/dcc-mcp/dcc-mcp-maya/issues/458)) ([db805a0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/db805a0b34f553f2a2ba6a99986dba8902638587))


### Code Refactoring

* remove procedural house domain ([#456](https://github.com/dcc-mcp/dcc-mcp-maya/issues/456)) ([17da7c3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/17da7c3110ec17918e81532a180fb011365a4941))

## [0.9.14](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.13...v0.9.14) (2026-07-17)


### Features

* add GUI and standalone house showcase ([#455](https://github.com/dcc-mcp/dcc-mcp-maya/issues/455)) ([d18674f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d18674f0b36e5fe39eebb4b0cdd9d6414683b61c))
* add procedural Bifrost house generator ([#454](https://github.com/dcc-mcp/dcc-mcp-maya/issues/454)) ([923d29d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/923d29d8cf1b507ac4e9b3e7c55c3e8437bf73e6))
* add typed Bifrost graph authoring tools ([#452](https://github.com/dcc-mcp/dcc-mcp-maya/issues/452)) ([e84e020](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e84e0207df8020d1d44a98ca15197e408dba477c))

## [0.9.13](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.12...v0.9.13) (2026-07-17)


### Bug Fixes

* expose the dynamic default port ([#451](https://github.com/dcc-mcp/dcc-mcp-maya/issues/451)) ([519510c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/519510c0d72d2f33e2849ea5a17156d645a52eff))
* use OS-assigned MCP instance ports ([#449](https://github.com/dcc-mcp/dcc-mcp-maya/issues/449)) ([e8ecfe9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e8ecfe9401534264ee3998d7e8c4d0a489bcc547))

## [0.9.12](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.11...v0.9.12) (2026-07-14)


### Bug Fixes

* avoid conflicting Maya import flags ([#447](https://github.com/dcc-mcp/dcc-mcp-maya/issues/447)) ([ccb8a64](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ccb8a64d84fe54fe6a3e35bf47eb0b46c1d7f3a9))

## [0.9.11](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.10...v0.9.11) (2026-07-13)


### Bug Fixes

* remove legacy Maya module descriptor ([#445](https://github.com/dcc-mcp/dcc-mcp-maya/issues/445)) ([c351c0f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c351c0ff20631ae643ee1e33907a2671650a97e3))

## [0.9.10](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.9...v0.9.10) (2026-07-13)


### Bug Fixes

* parse Maya module version in installer ([695de42](https://github.com/dcc-mcp/dcc-mcp-maya/commit/695de42bff7d8c29ef5af6a2bbe963763cd8b60b))

## [0.9.9](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.8...v0.9.9) (2026-07-13)


### Bug Fixes

* align material value schema ([ca888a8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ca888a83df04c65109fe4c974bd3576e2feaa698))
* apply ruff format for Linux CI compatibility ([72aa22b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/72aa22b595847e35599b906e102ccef0401bbbac))
* apply ruff format to test_maya_materials_skill.py ([653ac9a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/653ac9af8fac1c12c64a7b8b5be082a293b0c378))
* honor cylinder subdivision schema ([d3681d9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d3681d955124078b4b6375e3a3339c56a7af513f))

## [0.9.8](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.7...v0.9.8) (2026-07-13)


### Bug Fixes

* reload skills through Maya sidecar ([#439](https://github.com/dcc-mcp/dcc-mcp-maya/issues/439)) ([c84ca9a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c84ca9acf3a243dfee26a1a24bf1746f116720bc))

## [0.9.7](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.6...v0.9.7) (2026-07-12)


### Bug Fixes

* clear Maya selection with explicit targets ([#437](https://github.com/dcc-mcp/dcc-mcp-maya/issues/437)) ([6a0da67](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6a0da6743563ceb077f7c77eb4948be780132d4b))

## [0.9.6](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.5...v0.9.6) (2026-07-08)


### Bug Fixes

* record release module version matrix ([484d6f2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/484d6f22f95372b8eeaaa7222c578c31fb9b0685))

## [0.9.5](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.4...v0.9.5) (2026-07-07)


### Bug Fixes

* pin dcc-mcp-core&lt;0.19.5 and enforce upper bound in resolver ([be34c3a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/be34c3aa92395b969e58aac201906c2c50f2c383))

## [0.9.4](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.3...v0.9.4) (2026-07-06)


### Bug Fixes

* **plugin:** fallback when core host dispatchers are unavailable ([#428](https://github.com/dcc-mcp/dcc-mcp-maya/issues/428)) ([fa9de81](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fa9de81f49c6932d43afe1bce79b96c41d6de23b))

## [0.9.3](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.2...v0.9.3) (2026-07-06)


### Bug Fixes

* **ci:** pin dcc-mcp-core for mayapy py37 wheel compat ([bba3b6e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/bba3b6e08c1401390d9199f13603ae578c798d81))

## [0.9.2](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.1...v0.9.2) (2026-07-03)


### Bug Fixes

* downgrade dcc-mcp-core minimum to &gt;=0.19.2 to unblock CI ([90351bb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/90351bbe3a160c89bfb891c4e696d2ae6ca81fc0))

## [0.9.1](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.9.0...v0.9.1) (2026-06-30)


### Bug Fixes

* lint + strict-scan hook wiring for shared registration pipeline (PIP-689) ([4106b1c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4106b1c96e51bc6e88f3f424a9e0c35bb9c0bad4))
* restore local capability/project modules after premature core migration ([b0ad010](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b0ad010614bb6c177238a5d1383a72efd8d8631e))
* stop registration phase recursion in core builtin hook ([8d1a743](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8d1a743fd0700ec83a637aa5ab282b5a1691adf8))


### Code Refactoring

* migrate builtin registration to shared core pipeline (PIP-689) ([f6b54f7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f6b54f7be09e3e90ebb09001d79fd52a54b587c2))
* migrate builtin registration to shared core pipeline (PIP-689) ([89adc14](https://github.com/dcc-mcp/dcc-mcp-maya/commit/89adc14f4b80879a5ca0fd10a5f2a8bce5848cf6))
* migrate to canonical registration hooks (PIP-689) ([3e547a7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3e547a7924d2a3cf3ef872e4e3f40a7d37d781a6))
* use core abstractions for host modules (PIP-684) ([6e71360](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6e71360bb46614eae9c3fa44cdb09e5f7607d3f7))

## [0.9.0](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.8.16...v0.9.0) (2026-06-27)


### ⚠ BREAKING CHANGES

* Removes dcc-mcp-ipc and fastmcp dependencies. The MCP server now runs directly inside Maya using dcc-mcp-core's McpHttpServer (MCP 2025-03-26 Streamable HTTP spec).

### Features

* add agent setup skill ([732d39c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/732d39c123c9dc278029d9215eaff42a314714a8))
* add defaults block to all skill tools.yaml files ([3184be5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3184be545b5acfa7ae433e0b2482efe0174e4fa3))
* add maya dev artifacts and node refs ([1f3d4d0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1f3d4d05e56aac3ea5bd9b6a0c2ce556d6a915c5))
* add maya dev assistant skill ([1a74f36](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1a74f3677b1876c22fe21d8ebeacbdb443b445ac))
* add maya-link/maya-unlink/maya-dev recipes for local development ([c043af9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c043af9c61461b1a01313fa83c95c7decacacbd2))
* add minimal-mode default tool surface with progressive loading ([#80](https://github.com/dcc-mcp/dcc-mcp-maya/issues/80)) ([a4b8034](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a4b8034bc452184d1d62d71b8a4a0bbd172602a1))
* add skill discovery API, search-hint fields, and test rounds 35-40 ([ec04b4a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ec04b4a290ac001c266d5dcc95aca3174265521a))
* add SKILL.md lint checker, fix merge conflicts, add pyyaml dev dep ([26c20ba](https://github.com/dcc-mcp/dcc-mcp-maya/commit/26c20bad4c491625bd894f035e581b24a261c6d6))
* adopt core host dispatcher for Maya skills ([#177](https://github.com/dcc-mcp/dcc-mcp-maya/issues/177)) ([c826faa](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c826faa1ca3ddbff2f0e6fb4f4b08fa796a5047e)), closes [#136](https://github.com/dcc-mcp/dcc-mcp-maya/issues/136) [#173](https://github.com/dcc-mcp/dcc-mcp-maya/issues/173) [#176](https://github.com/dcc-mcp/dcc-mcp-maya/issues/176)
* **api:** add batch_validate_nodes, require_any_param, get_param_list helpers; refactor skinning-utils to use validate_node_exists ([5510a1b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5510a1b46a12c82e29ad6769f9ff30cbc24243da))
* **api:** add dcc_mcp_maya.api — unified skill authoring helpers ([24ff160](https://github.com/dcc-mcp/dcc-mcp-maya/commit/24ff1602920405f3a119e6c7318a4c7c6398f514))
* **api:** add ensure_valid_name, build_context_dict, cross-DCC model helpers; feat(test): add conftest load_and_call helpers + test_skills_round10 (90 tests) ([ff6e8e2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ff6e8e2e2b1f286b5f8395833be10d41f50f1db1))
* **api:** add require_param, validate_node_exists, validate_node_type helpers; add prompt= to all 172 skill scripts ([eb5387f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/eb5387f2839ae411553fd3bb5d41e6ed28cbcb0d))
* **api:** emit maya_warning on Arnold fallback in create_hdri_dome and create_render_pass; add test_skills_round42 (27 tests) ([6ac6ed4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6ac6ed41dfbdf71eadfaedba47a49f27e3303544))
* **api:** emit maya_warning on Arnold fallback in load_hdri; achieve 100% coverage (test_skills_round41) ([45c4f2e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/45c4f2e980c657379101aed643f4564741bc1348))
* **capabilities:** add DccCapabilities module, server.get_capabilities(), get_frame_range skill; fix test_round41 port conflict; add test_skills_round44 (47 tests) ([7081b96](https://github.com/dcc-mcp/dcc-mcp-maya/commit/7081b96c5b53fe1a364a6b7861eb68dac5bcdad8))
* **capability:** publish unloaded skills in capability manifest ([#178](https://github.com/dcc-mcp/dcc-mcp-maya/issues/178)) ([2b66124](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2b661243ad9870069e0abae0de78a7c931b040cc)), closes [#174](https://github.com/dcc-mcp/dcc-mcp-maya/issues/174)
* **ci:** add Maya .mod module distribution with offline packaging ([ecdf1b5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ecdf1b5218855238fdf3820c2cb5cbbfa1921efa))
* **core-0.14.22:** wire tool_exposure + cursor-safe names, typed output helper ([#172](https://github.com/dcc-mcp/dcc-mcp-maya/issues/172)) ([bf1f617](https://github.com/dcc-mcp/dcc-mcp-maya/commit/bf1f61769fead1c64a1c1af05d149e1b514dea31))
* **dispatcher:** add MayaUiDispatcher + MayaUiPump + MayaStandaloneDispatcher ([2d1c869](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2d1c8695f780cd3f64c5058707e2e54768f0f961)), closes [#66](https://github.com/dcc-mcp/dcc-mcp-maya/issues/66)
* **dispatcher:** add submit_async_callable + gateway integration tests ([#85](https://github.com/dcc-mcp/dcc-mcp-maya/issues/85) [#86](https://github.com/dcc-mcp/dcc-mcp-maya/issues/86) [#88](https://github.com/dcc-mcp/dcc-mcp-maya/issues/88)) ([62cb6dc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/62cb6dc0a65f5e9515ab04b341a241b6c7d3a267))
* **dispatcher:** cooperative cancellation + pump overrun stats ([#85](https://github.com/dcc-mcp/dcc-mcp-maya/issues/85)) ([0be12e1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0be12e1e8bc0fe9bb9623633d24ae101ce37764c))
* **docker:** Add Docker-based multi-version Maya testing support ([39a757b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/39a757bccc7b253d66578ba3d7f7c66ea6cf160e))
* **execute_python:** auto-marshal user code onto Maya's main thread ([dd007fc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/dd007fcf44a81f8d10939ee96f6f8796b0005b86))
* **execute_python:** single-writer queue for concurrent main-thread marshalling ([b616801](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b6168013e5209892f14abb9305c64f4f2e709d60))
* **executor:** universal main-thread safety net + affinity field enforcement ([6b486c4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6b486c41d4b056fc081066a7f8e42c44ef0f3896))
* expand maya atomic skills ([da30f77](https://github.com/dcc-mcp/dcc-mcp-maya/commit/da30f778bd96381f14e4465775d49dfd6572eeae))
* finalize maya-dev tooling ([69ba690](https://github.com/dcc-mcp/dcc-mcp-maya/commit/69ba6907fed79f9c237fab1cd5c12726cf9dc841))
* **gateway:** compact capability manifest + context snapshot ([#163](https://github.com/dcc-mcp/dcc-mcp-maya/issues/163), [#164](https://github.com/dcc-mcp/dcc-mcp-maya/issues/164), [#165](https://github.com/dcc-mcp/dcc-mcp-maya/issues/165)) ([#166](https://github.com/dcc-mcp/dcc-mcp-maya/issues/166)) ([a04158f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a04158ffff8902c98763f113d4080944fea19437))
* **hotreload:** automatic skill hot-reload without server restart ([39adb42](https://github.com/dcc-mcp/dcc-mcp-maya/commit/39adb4287cc64698c5fde7a4d6b4b9546d1bd9b7))
* label standalone gateway sidecars ([6cf4b33](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6cf4b33b9276717dbaf6d79f64dd079baf1dcbb7))
* migrate to release-please for automated versioning and PyPI publish ([#13](https://github.com/dcc-mcp/dcc-mcp-maya/issues/13)) ([b40acb1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b40acb1af1a1425df0865ce6e746a8899f242001))
* normalize maya node contexts ([4a90858](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4a9085830f089727c85e14f22171251bee3a9fe9))
* **plugin:** default gateway mode + non-blocking restart + startup banner ([978069b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/978069b42a8caf7dad2a8a30b2052ddf8d69032a))
* **plugin:** replace MCP menu items with OpenAPI docs and Admin panel links ([86c6649](https://github.com/dcc-mcp/dcc-mcp-maya/commit/86c6649ead2edbaf12cb72160c3f497702b5c6d4))
* **project:** wire dcc-mcp-core register_project_tools into MayaMcpServer ([#576](https://github.com/dcc-mcp/dcc-mcp-maya/issues/576)) ([#169](https://github.com/dcc-mcp/dcc-mcp-maya/issues/169)) ([419bfa1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/419bfa109d1200188ea8ccd581d37bba334324fb))
* publish maya-dev run check events ([cf7e475](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cf7e475d27bb2e05263fcd2e78b2ba696ee45a08))
* **queue:** wedge detection + drain_pending + io action=drain (auto-unwedge) ([ee396a8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ee396a824d49e09837d4538a8c9403fc541ed43d))
* **readiness:** wire three-state ReadinessProbe into MayaMcpServer ([#184](https://github.com/dcc-mcp/dcc-mcp-maya/issues/184)) ([#188](https://github.com/dcc-mcp/dcc-mcp-maya/issues/188)) ([932d8ee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/932d8ee7a26d43c56d74dd8717c09e6ab9acb0cf))
* refactor to new architecture — McpHttpServer embedded in Maya ([#8](https://github.com/dcc-mcp/dcc-mcp-maya/issues/8)) ([dca6180](https://github.com/dcc-mcp/dcc-mcp-maya/commit/dca618054d8dc2a841ea949bbbb75ebf36cb6286))
* **resources:** wire Maya scene + producers into core 0.15.0 ResourceRegistry ([#187](https://github.com/dcc-mcp/dcc-mcp-maya/issues/187)) ([#190](https://github.com/dcc-mcp/dcc-mcp-maya/issues/190)) ([8feca51](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8feca51158dda7c30ed499ceb1e30aa810583541))
* **scripting:** spill long inline execute_python to host temp file ([0cf1b59](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0cf1b5997114d6aa514e5d609f268e7465e5cc78))
* **server:** add gateway support + rename plugin to fix namespace collision ([e4733ca](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e4733ca44f695e6b6069121a9cf3e7a73ded7ab9))
* **server:** add is_skill_loaded, get_skill_info to MayaMcpServer; add test_skills_round45 (48 tests) ([cb28026](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cb28026091db66c1105d7aab4654524c6bc41015))
* **server:** auto-include dcc-mcp-core bundled skills by default ([1318bc7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1318bc7968d8d52c6ceaf6b35f2b0902cc0dfb88))
* **server:** DCC_MCP_MAYA_STRICT_SKILL_SCAN + stale-aware discovery ([#144](https://github.com/dcc-mcp/dcc-mcp-maya/issues/144)) ([4eff2ee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4eff2ee8a5d9878028f37d7f36536c529570b3b3))
* **server:** DCC_MCP_MAYA_STRICT_SKILL_SCAN + stale-aware discovery ([#144](https://github.com/dcc-mcp/dcc-mcp-maya/issues/144)) ([c6e513a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c6e513a4d48eec4265deca99ed4547d6f3269d99))
* **server:** drain attached MayaUiDispatcher on stop() ([#85](https://github.com/dcc-mcp/dcc-mcp-maya/issues/85), [#89](https://github.com/dcc-mcp/dcc-mcp-maya/issues/89)) ([664936f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/664936fd8755fed89416ed1503de2f643859619c))
* **server:** register diagnostic IPC handlers for dcc-diagnostics skill ([a17d038](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a17d038d609b28bb1eaa2ae73328ad97785d2f4e))
* **server:** wire Prometheus metrics, job persistence, and gateway routing ([#86](https://github.com/dcc-mcp/dcc-mcp-maya/issues/86), [#87](https://github.com/dcc-mcp/dcc-mcp-maya/issues/87), [#89](https://github.com/dcc-mcp/dcc-mcp-maya/issues/89)) ([a348d36](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a348d364fcd0a467c6a713e1c2fa757f704b9ac7))
* **server:** wire workflows + job recovery knobs ([#145](https://github.com/dcc-mcp/dcc-mcp-maya/issues/145)) ([355449c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/355449cc7e8f1f07f8151d0295df2b5c46df4b14))
* **server:** wire workflows + job recovery knobs ([#145](https://github.com/dcc-mcp/dcc-mcp-maya/issues/145)) ([f73e4f7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f73e4f7aaf63fefb0227af5d107536fc2b666421))
* **shutdown:** harden plugin for non-cooperative Maya exits ([#186](https://github.com/dcc-mcp/dcc-mcp-maya/issues/186)) ([#189](https://github.com/dcc-mcp/dcc-mcp-maya/issues/189)) ([148e931](https://github.com/dcc-mcp/dcc-mcp-maya/commit/148e93111c7260fa0e54184eb4a7793e35e198bc))
* **sidecar:** Maya-side wire-frame dispatcher — closes the sidecar → DCC loop (RFC [#998](https://github.com/dcc-mcp/dcc-mcp-maya/issues/998) Phase 2) ([#246](https://github.com/dcc-mcp/dcc-mcp-maya/issues/246)) ([d4cb34a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d4cb34ac396957c58ff29aba8de4756d237f1ceb))
* **sidecar:** opt-in dcc-mcp-server sidecar shim + Maya plug-in (RFC [#998](https://github.com/dcc-mcp/dcc-mcp-maya/issues/998)) ([#244](https://github.com/dcc-mcp/dcc-mcp-maya/issues/244)) ([9893f52](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9893f52a2fa85d9a2116a56ae20813e5007be9d4))
* **sidecar:** switch Maya wire to qtserver:// (RFC [#998](https://github.com/dcc-mcp/dcc-mcp-maya/issues/998) Addendum B item 2) ([95316fc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/95316fc791d17337f876630f9664bde8f3dedb43))
* **sidecar:** use core launch lifecycle contract ([4231896](https://github.com/dcc-mcp/dcc-mcp-maya/commit/42318963642856755b79c656e5d4cdb64d0a4739))
* Skills-first architecture — inline scripts, remove actions layer, SkillCatalog API ([e8a3aac](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e8a3aac8377dd30b18fe07f45a6259890d368811))
* **skills:** add defaults block to tools.yaml for DRY configuration ([9aae495](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9aae495516f3e5583772dbbcc735f25405eaa5ae))
* **skills:** add inputSchema to high-impact tools ([#149](https://github.com/dcc-mcp/dcc-mcp-maya/issues/149)) ([963cf6d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/963cf6dc313d5c810bac0b245fae5582963f2991))
* **skills:** add Maya introspect provider + OpenMaya per-version index ([#117](https://github.com/dcc-mcp/dcc-mcp-maya/issues/117), [#115](https://github.com/dcc-mcp/dcc-mcp-maya/issues/115)) ([c61ca52](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c61ca52822314c88106fda6d0acac60541216370))
* **skills:** add maya-annotation, maya-audio, maya-cache, maya-color-grading, maya-constraints-advanced skills ([766a058](https://github.com/dcc-mcp/dcc-mcp-maya/commit/766a058aac8472e2cb5d2def0379ab22dcf8f1f4))
* **skills:** add maya-blend-shape-utils, maya-xform-utils, maya-spline-ik, maya-gpu-cache, maya-instancer skills ([9666097](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9666097a1021199bde7729aa236c1dce8f8d5efc))
* **skills:** add maya-expressions scripts, maya-mocap, maya-muscle, maya-scene-assembly, maya-proxy-mesh skills ([48102c5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/48102c534be06535b03876fd866d5e1a7f222614))
* **skills:** add maya-fluid, maya-ocean, maya-cloth-sim, maya-grooming, maya-export-preset skills ([25971e2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/25971e201ffc5d08901b83ee905c5064b93cf19e))
* **skills:** add maya-paint-effects, maya-hdri, maya-camera-sequence, maya-namespaces, maya-texture-bake skills ([4b5bbee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4b5bbee1294a1a46218fb592bbaca7bbb2794ddb))
* **skills:** add maya-scripting, maya-utility, maya-pipeline skills ([1da44ae](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1da44ae1f52dd1f14d9bb4b3406d808f1605f384))
* **skills:** add maya-shot-export, maya-material-library, maya-toon, maya-nparticles, maya-render-farm skills ([5e8920a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5e8920a5e2a8a465faebe5ad3a789571d687550e))
* **skills:** add maya-skinning-utils, maya-rig-utils, maya-render-passes, maya-pose-library, maya-light-rig skills ([afb86a8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/afb86a8fbf645b6cc081459217db15f0cf83e212))
* **skills:** add mtoa plugin availability guards to all 5 maya-arnold-aov scripts; add test_skills_round43 (28 tests) ([c2bc336](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c2bc336b069355accb749031b373ff1aacbba15a))
* **skills:** add ToolAnnotations and SkillGroup to all 64 skills ([e41a1a1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e41a1a175c72a3dff4959f25b6ab82ee2d8fa4bd))
* **skills:** annotate bundled tools.yaml with execution/affinity ([#84](https://github.com/dcc-mcp/dcc-mcp-maya/issues/84)) ([#91](https://github.com/dcc-mcp/dcc-mcp-maya/issues/91)) ([1b63b82](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1b63b82c42d4fd7f0c76fe41dcc563aa5a91123a))
* **skills:** elevate maya-scripting as primary fall-through entry (bitter-lesson) ([c2a5ac2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c2a5ac2e6f25cbe15d2057b819e259505a7dc454)), closes [#114](https://github.com/dcc-mcp/dcc-mcp-maya/issues/114)
* **skills:** implement layered skill architecture with explicit routing ([#100](https://github.com/dcc-mcp/dcc-mcp-maya/issues/100)) ([f24f4c7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f24f4c7e4bc8e4890f8f57e39efc85aeff36663e))
* **skills:** maya-render-farm honours cooperative cancellation ([#85](https://github.com/dcc-mcp/dcc-mcp-maya/issues/85)) ([6d0db98](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6d0db98889e907f46724f51acf581a4f43b09d26))
* **skills:** migrate all 369 skill scripts to dcc_mcp_core.skill API ([fb7a926](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fb7a92600190cf601935f58e0aa07e63a9f8b6e3))
* **skills:** restore 10 bundled skills for mayapy E2E coverage ([#180](https://github.com/dcc-mcp/dcc-mcp-maya/issues/180)) ([253280c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/253280cf46ddde9556e798e70add51fc480e02b1))
* **skills:** Skills SOP — 179+ Maya MCP actions, E2E coverage, multi-instance tests ([f211cbd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f211cbdbe0ada022866d766ead2fa465bd3a7b8d))
* wire maya sidecar remote gateway ([6137d7b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6137d7b2c86761f93f9bc1ee46e954ca706ec1cf))


### Bug Fixes

* Add mayapy availability check and lint fixes for CI ([21089e9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/21089e9bb9d78dd0ceadf2c2704b4a8478e3300c))
* address maya-dev review feedback ([a168652](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a168652eaf59976a9e245b4ee453efb631ad7a71))
* align maya CI with core 0.15.9 ([27707ac](https://github.com/dcc-mcp/dcc-mcp-maya/commit/27707ac067f0c5eab8be05ec2a9e079235170be8))
* align maya with core 0.17.9 ([494f3ee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/494f3ee6e2347c1688b1576956e35d5f88f2a815))
* align MayaMcpServer with DccServerBase 0.15.9 ([783dacc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/783daccc6fa090f77f4c20a24e4e5ae30cf23f72))
* align scripting schema contract tests ([d81e990](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d81e990e22540862e91367c38bcdd831541e2d56))
* align with dcc-mcp-core 0.14.13 API (find_skills -&gt; search_skills) ([185e164](https://github.com/dcc-mcp/dcc-mcp-maya/commit/185e16412fed9c9b07c7bdde53a9853623ab2135))
* **annotation:** use hasattr check for standalone cmds.annotate detection ([9d6b89a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9d6b89a833d5eb61240df64d66ad108271178d7c))
* Apply ruff format to resolve formatting issues ([2d43a7e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2d43a7e5bcd658a3647d4da67f15aacbf7a9d445))
* auto-install GUI dispatcher for start_server ([7af9b95](https://github.com/dcc-mcp/dcc-mcp-maya/commit/7af9b9584df946d54a31e376e92af803c93d0fc2))
* **ci:** exclude integration tests from standard CI run ([3eb3f20](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3eb3f200548976b94e4633600930e2ff013f9db2))
* **ci:** exclude packaging marker from default test run and fix lint issues ([e08012b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e08012b635849e96ea4cd76e5c74c64acde416a3))
* **ci:** fix e2e PYTHONPATH expansion and narrow test collection ([dec6763](https://github.com/dcc-mcp/dcc-mcp-maya/commit/dec6763fcb1c14d53263aa75db23d52909ec8340))
* **ci:** fix ruff I001 import order and annotator idempotency ([10b97bb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/10b97bb7bd393ea3c9f9c9c8661c026364eada38))
* **ci:** fix SSL certificate failure in assemble step on Maya 2022/2023 ([46fd348](https://github.com/dcc-mcp/dcc-mcp-maya/commit/46fd3482b60e591aa43d43000dfda1d4d2d76b78))
* **ci:** format diagnostics.py and fix test_start_server assertion ([a2e3c54](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a2e3c54b4a3fe9d6f3cee1c39dd3d68272fa4e99))
* **ci:** install pytest deps into mayapy before running e2e tests ([404df33](https://github.com/dcc-mcp/dcc-mcp-maya/commit/404df332ce5ad42bccfe7e663e16508dda595241))
* **ci:** require Python 3.8+ for dcc-mcp-core 0.17.3 and stub _config in tests ([ab93c66](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ab93c66e306b22e5277334a42276ac29e82618f2))
* **ci:** update e2e.yml for new assemble output paths ([9567833](https://github.com/dcc-mcp/dcc-mcp-maya/commit/956783310cd0c0c132a0b00783025e022f0ce7e5))
* **ci:** use ubuntu-22.04 for Python 3.7 (ubuntu-latest is 24.04, dropped 3.7) ([#12](https://github.com/dcc-mcp/dcc-mcp-maya/issues/12)) ([ccda505](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ccda505d4fb21a08260cbdc7e36a409fcd70e3b3))
* **deps:** bump dcc-mcp-core to 0.14.19 for three-tier gateway election ([#143](https://github.com/dcc-mcp/dcc-mcp-maya/issues/143)) ([3a78593](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3a78593bedbc31c72702919d4ae105603e43aee6))
* **deps:** bump dcc-mcp-core to 0.14.19 for three-tier gateway election ([#143](https://github.com/dcc-mcp/dcc-mcp-maya/issues/143)) ([23387e0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/23387e09f5b46938c14845fcd409504225f175bb))
* disable in-process gateway for maya sidecar ([e2a6feb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e2a6feb4c75ac705c37f829a0cb2cd926a874ce5))
* **docs:** validate VitePress build on PRs ([#234](https://github.com/dcc-mcp/dcc-mcp-maya/issues/234)) ([9bdf9b5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9bdf9b556a86f4fba86d54cd58c8af6c659b8323))
* document sidecar runtime for module archives ([d8318c7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d8318c7275d56b6f54a8ea32a600e97ea140e136))
* **e2e:** exclude packaging marker from unit test step in e2e workflow ([f558bd3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f558bd35a938c41a7085aecbc61319f916d5147e))
* **e2e:** fix annotation, metadata, script node and Python 3.7 test failures ([ac46ac4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ac46ac447b96488a4ec58068a4d3ee9f69ce2079))
* **e2e:** fix deformer E2E tests and mark HTTP tool-call tests as xfail ([592be22](https://github.com/dcc-mcp/dcc-mcp-maya/commit/592be2284471bf5f8a570d468b293b250210bb23))
* **e2e:** lazy-import requests in GatewayTestClient to fix E2E conftest loading ([d913259](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d91325975b70e42f462f4959bc775f2d17e146e3))
* **e2e:** PIP-181 — phantom skill cleanup, Alembic export, MayaOutputCapture opt-in ([f915de6](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f915de636ab712852f02347de9012190de3d90c4))
* **e2e:** PIP-181 — phantom skill cleanup, Alembic export, MayaOutputCapture opt-in ([b6b95da](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b6b95dadc07e60036a52e646e34c5642c6dc3a5d))
* **e2e:** resolve all e2e test failures ([eff4f31](https://github.com/dcc-mcp/dcc-mcp-maya/commit/eff4f31d20ea81ae4f1a1e7ac73797ecfc683f7a))
* enforce maya affinity and default sidecar ([c38657d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c38657dd5cee0defc1a8270b9d8b46e142a75f41))
* ensure Python 3.7+ compatibility across all source files ([#10](https://github.com/dcc-mcp/dcc-mcp-maya/issues/10)) ([8952145](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8952145390a381ad677250cf84dc5f5350048937))
* exclude __skill__*/__group__* stubs from tools/list (issue [#174](https://github.com/dcc-mcp/dcc-mcp-maya/issues/174)) ([#185](https://github.com/dcc-mcp/dcc-mcp-maya/issues/185)) ([05e1d6a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/05e1d6ae3f4a52b254d19fac155149ac93fb5490))
* **execute_python:** default MayaOutputCapture to no-op; opt-in via env var ([e1fd2ac](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e1fd2ac1b3fb7647dfb563f4138bf02e2e4e178f))
* **executor:** honor tools.yaml affinity: any at runtime ([#168](https://github.com/dcc-mcp/dcc-mcp-maya/issues/168)) ([f17ea96](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f17ea96287d1a10436060f43542fe43747cc3c1c))
* **executor:** replace catalog.set_in_process_executor with register_handler for core 0.14.14 ([a829f74](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a829f748a987bab4227790c519a55bdb04182300)), closes [#122](https://github.com/dcc-mcp/dcc-mcp-maya/issues/122)
* **executor:** wrap dispatcher errors + pass DeferredToolResult through ([#151](https://github.com/dcc-mcp/dcc-mcp-maya/issues/151), [#153](https://github.com/dcc-mcp/dcc-mcp-maya/issues/153)) ([9eef36b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9eef36b61bb8214c57bcadb526ec8266984189a9))
* guard cmds file prompts ([314c0dd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/314c0dd8be784d126bf4ef914c6a783ff34ac8f8))
* guard Maya playblast empty outputs ([7e612e8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/7e612e845706a82997cb5f0c61d5367ec673979f))
* harden ci compatibility tests ([381c6a2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/381c6a2179444af4d173b939071bef0f0df537df))
* harden maya file prompt paths ([da1c559](https://github.com/dcc-mcp/dcc-mcp-maya/commit/da1c559de0c759923841ba302f658be800a15423))
* harden Maya plugin threading and execute_python ([3ef789a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3ef789a6f4cade4d44ecc5c5221fbcfa276ab671)), closes [#211](https://github.com/dcc-mcp/dcc-mcp-maya/issues/211) [#212](https://github.com/dcc-mcp/dcc-mcp-maya/issues/212) [#213](https://github.com/dcc-mcp/dcc-mcp-maya/issues/213) [#214](https://github.com/dcc-mcp/dcc-mcp-maya/issues/214) [#215](https://github.com/dcc-mcp/dcc-mcp-maya/issues/215) [#216](https://github.com/dcc-mcp/dcc-mcp-maya/issues/216) [#217](https://github.com/dcc-mcp/dcc-mcp-maya/issues/217) [#218](https://github.com/dcc-mcp/dcc-mcp-maya/issues/218)
* harden maya small failure paths ([edb9e6c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/edb9e6c5ddec0998ae876efa4fcd2a8cb917c85a))
* keep standalone skill discovery stdlib-only ([e6f99c5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e6f99c5d78efda054dadadfede69c2d96c48d985))
* **lint:** add missing maya.cmds import in phantom-skip e2e file ([21b7a06](https://github.com/dcc-mcp/dcc-mcp-maya/commit/21b7a062a7d9ae2f56ccb4fbf4e441185a33b9a7))
* **lint:** remove unused call import and fix import order in test_skills_round46 ([186d4f1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/186d4f12e276b703af3474f091a9585d0b94293d))
* make get_maya_version_string thread-safe with caching ([cac7828](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cac782846dd7c0f428dbd65e23487cc1b1fc1b1e))
* make get_maya_version_string thread-safe without breaking unit tests ([84de7fd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/84de7fd9a039ebf82871a5b326cbf79302fde0aa))
* **maya:** commandPort hygiene and timeout_hint_secs in dispatcher ([#249](https://github.com/dcc-mcp/dcc-mcp-maya/issues/249)) ([87eca41](https://github.com/dcc-mcp/dcc-mcp-maya/commit/87eca41866750302792cd91b768b864c1b06fd35))
* **maya:** delegate gateway election to sidecar when SIDECAR=1 ([24b9f49](https://github.com/dcc-mcp/dcc-mcp-maya/commit/24b9f4965bf5092b284e8e0f91d57ee33e49c79b))
* optimize maya affinity compatibility ([ddb20f2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ddb20f25848221b808c5548c99b43356e6c71d8d))
* **packaging:** add README.txt fallback in assemble_mod when file not in git checkout ([cf61cc0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cf61cc055b2a1e4ccec7050bcc13a488a9c677f1))
* **packaging:** add README.txt to git tracking (was excluded by *.txt in .gitignore) ([a90ac8e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a90ac8e2dd6633703fc80d68e4b16d208cca25f2))
* **packaging:** ensure packaged .mod module works in Maya standalone/batch mode ([b36f689](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b36f689eab0c07750124dce96501d21455e17921))
* **packaging:** replace pip download with PyPI JSON API for cross-platform wheel retrieval ([9331ca3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9331ca3e2d6e5c91c14aeccd46d250a25254914e))
* **packaging:** replace pip download with PyPI JSON API for cross-platform wheel retrieval ([85ca7c8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/85ca7c83e0c358f5b18fd84a93646a915f308a09))
* **plugin:** defer startup via evalDeferred when autoloaded in interactive Maya ([9b40caf](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9b40caf05d2bace33ae6c08035de28af4e2bc51d))
* **plugin:** disable Maya AutoSave for the duration of MCP session ([eda14dd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/eda14dd70531c32d9c8bc8cb38b888762b42887c))
* **plugin:** export DCC_MCP_PYTHON_EXECUTABLE / init snippet before server start ([2f57c4e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2f57c4ea124a9054f6b071abaebdf826cb5b6d05)), closes [#63](https://github.com/dcc-mcp/dcc-mcp-maya/issues/63)
* **plugin:** guard sidecar spawn when handle still set ([1ebb049](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1ebb0491f83dba65964bb133dc4f19915ebb97ac))
* **plugin:** OpenAPI docs uses instance URL, Admin uses gateway URL ([db93dc3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/db93dc3e5d38703056bb34fb74bdd03444e01a87))
* **plugin:** robust cleanup in uninitializePlugin + stale instance warning ([#130](https://github.com/dcc-mcp/dcc-mcp-maya/issues/130)) ([d993e11](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d993e1126dafbf1b44224858137e1d782de2c507))
* **plugin:** stop sidecar on Restart MCP Server ([011d089](https://github.com/dcc-mcp/dcc-mcp-maya/commit/011d08920b7509a5b6763bf00098a674bb6a1a7b))
* **plugin:** suppress commandPort security warning at startup ([#148](https://github.com/dcc-mcp/dcc-mcp-maya/issues/148)) ([14375aa](https://github.com/dcc-mcp/dcc-mcp-maya/commit/14375aad9dd462d56779e0610815b387b710f022))
* **plugin:** unify sidecar + in-process FileRegistry directory (split-brain gateway election) ([31fe06a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/31fe06a581e9a036e355ee00cc7a5e16545a3813))
* **plugin:** use gateway URL for OpenAPI docs and Admin panel ([16b1f21](https://github.com/dcc-mcp/dcc-mcp-maya/commit/16b1f21f2090cdc1fd6ec79dd345388cb4ce99aa))
* **plugin:** use maya.api.OpenMaya (API 2.0) to resolve MFnPlugin AttributeError ([4653cd3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4653cd3c7e776ba0d6d4782ab4fe13e4786bcd4e))
* prepare standalone skill metadata overrides ([a99260d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a99260d9a177c8a1c7cedd414dd5c9f6073c627e))
* prune Maya log files on startup ([#207](https://github.com/dcc-mcp/dcc-mcp-maya/issues/207)) ([d8d621b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d8d621b36a64b7cc72b0902ac88bb1d373c5fa60))
* **pyexec:** auto-correct DCC_MCP_PYTHON_EXECUTABLE when set to a GUI binary ([#129](https://github.com/dcc-mcp/dcc-mcp-maya/issues/129)) ([ae1c74f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ae1c74f9625cb92ff98c14ce0e262e0217442b18))
* quiet maya ci metadata warnings ([abaf37c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/abaf37cb86654107aa97c3ed0e8aae9204ee6b09))
* recover main from v0.8.16 ([c20146a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c20146a68623152d2466a1ef2c11f51274697ac8))
* **release:** add workflow_dispatch input for manual build-mod; fix Python 3.14-&gt;3.12 ([69c10d1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/69c10d1befc4b79caf0d868e9331cf43ed7de1f8))
* **release:** use inputs.tag_name as fallback for version/tag in manual workflow dispatch ([60cea92](https://github.com/dcc-mcp/dcc-mcp-maya/commit/60cea920710d50dfd5f0d7fae9e848ebede842a3))
* **release:** use PERSONAL_ACCESS_TOKEN for release-please PR creation ([#16](https://github.com/dcc-mcp/dcc-mcp-maya/issues/16)) ([ed795a8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ed795a8608539111e69c1a0d5c7959eddef8598a))
* Remove unused imports and blank line whitespace ([4b7e6ef](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4b7e6eff83322fff3cf1ad98b543137e7e3688f1))
* **render:** capture_viewport falls back to off-screen render ([#152](https://github.com/dcc-mcp/dcc-mcp-maya/issues/152)) ([a7191c1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a7191c1323f8d9ca5983842b554f69e4266c4ccd))
* repair CI failures after dcc-mcp-core 0.18.x API changes ([8bacb2c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8bacb2c53d12dbec6831ccc80775c8b503909702))
* require core 0.17.23 safe tool names ([bcb1443](https://github.com/dcc-mcp/dcc-mcp-maya/commit/bcb1443989e4d3382fcfecd89ac4ff1094e31655))
* resolve CI failures and clean up repo ([eb68c2d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/eb68c2da7fce5ca879cbe5daa6bae4ea807083e0))
* resolve ci failures for core 0.17.6 ([c1004dd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c1004dd774f1b2c5a9650a72e7076c6981dde295))
* resolve F401 lint errors in __init__.py and _skill_loader.py ([13fcbf8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/13fcbf8aa44a620f4649bf8966cf1c7987ea338e))
* restore standalone skill affinity overrides ([53c424e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/53c424ee0fbce6dbd009ee728763fb4fc1572506))
* **safe-session:** remove cmds.* dialog monkey-patch (crashes Maya on file new / Arnold) ([a985f0c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a985f0c5b29656632ba7dbe4c5e6ead33256559c))
* **scripting:** cooperative defer cancellation + native stdout capture ([#151](https://github.com/dcc-mcp/dcc-mcp-maya/issues/151), [#153](https://github.com/dcc-mcp/dcc-mcp-maya/issues/153)) ([fb04a8f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fb04a8f44e3aa9d995ff62b5bc00579a75f6e492))
* **scripting:** wire minimal skill handlers after load ([cf94be7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cf94be7a0a0db1cb888eb543e96caff02ddb5f99))
* serialize mayapy standalone dispatch ([8432762](https://github.com/dcc-mcp/dcc-mcp-maya/commit/84327625e34b62cbe002f8ea996eceaa61cc4ea0))
* serialize standalone maya dispatch globally ([6a2a40a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6a2a40a71c826b801be30242608b17633377609e))
* **server:** clear job_storage_path when empty string disables persistence ([178df6c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/178df6cce8370ab7436dea1c463e062392cf29d7))
* **server:** correctly call main(**params) in in-process executor ([#108](https://github.com/dcc-mcp/dcc-mcp-maya/issues/108)) ([6f50992](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6f5099211708c57db2e0b30a66f1eccd5e432be1))
* **server:** pass DccServerOptions with options= keyword ([6f6f3a9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6f6f3a9930087d911036268342c3acb5fce871e2))
* **server:** restore module-level _server_instance for plugin compatibility ([3a618dd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3a618dd58d133f111291a8eabe6f3e250f459b52))
* **server:** use core hotreload API in start_server register_builtins=True branch ([76d194a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/76d194a5ef49d180f2ddbe3f601da893794a19cc))
* **server:** wire in-process executor on dispatcher attach ([#142](https://github.com/dcc-mcp/dcc-mcp-maya/issues/142)) ([597793f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/597793f0304950ac81884976785d5a98ee815d47))
* **server:** wire in-process executor on dispatcher attach ([#142](https://github.com/dcc-mcp/dcc-mcp-maya/issues/142)) ([d66f1b4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d66f1b49e15afffd363abe54b19137b359458583))
* set non-core tool groups to default_active: false for progressive exposure ([82d1c0f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/82d1c0f4c094b3ee5460b21a86d43986cfe68180))
* **sidecar:** route qtserver dispatch through execute_in_process so affinity is respected ([9d4cfe0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9d4cfe0dd6ff3558493b6ebe71291174a6280224))
* simplify maya affinity manifests ([83d6d5b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/83d6d5b7b86cafd9c9c40eaec84ce552cd56b179))
* **skills:** deduplicate bundled skill ownership ([#232](https://github.com/dcc-mcp/dcc-mcp-maya/issues/232)) ([dcb4cda](https://github.com/dcc-mcp/dcc-mcp-maya/commit/dcb4cda7e5fa9b3d9fbc8bbdae03d00b9031bee9))
* **skills:** normalize execute_python/execute_mel params + capture stdout ([#150](https://github.com/dcc-mcp/dcc-mcp-maya/issues/150), [#151](https://github.com/dcc-mcp/dcc-mcp-maya/issues/151), [#153](https://github.com/dcc-mcp/dcc-mcp-maya/issues/153)) ([4c0eb7e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4c0eb7e00717e0b3074305ceb11cafb4f1fd62f8))
* Skip get_capabilities tests until method is implemented ([fb4e626](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fb4e6264f3a97a00157d038b902df4434ae9b1dc))
* Skip test_skills_round44 when DccCapabilities unavailable ([c743c6c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c743c6cedacc23d93e5a81c563a80fcc88573cb1))
* skip unsafe mayapy shutdown hook ([86711cb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/86711cb89308a6532611a0b2d18fe77778fa431b))
* stabilize ci with core 0.17.6 ([2fda4f0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2fda4f00b25014d065fea33118ce42ed77d6bd36))
* stabilize dispatcher CI coverage ([fd7ef9f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fd7ef9fec9b811ae9875b2cc7c07eb656bcb9da1))
* stabilize Maya CI against dcc-mcp-core 0.15.9 ([9a5b575](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9a5b57564d6ccb6c9fd3adcd02a6a6f4c600cff9))
* stabilize Maya MCP execution and discovery ([2e95e37](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2e95e372539f2e7d54b5ef749ad167b5cb9d62f7))
* stabilize Maya standalone E2E on core 0.15.9 ([9459c6e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9459c6e8e617538ae5300094ef855c7b0b798cb0))
* stabilize mayapy ci execution ([0cca1d6](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0cca1d6b2ee65aea7a2c91996c4b4a4b4b4855bb))
* support core dispatch in standalone maya ([2d64a8d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2d64a8d9de148272a5ad2823067f708e11e7311f))
* suppress Maya crash reporter when opted in ([66203c4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/66203c48c10e26daec4185a10695dbedf8c3bad4))
* surface maya recovery dialogs ([f194f81](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f194f81b068a3a8533980c71c92a5bb01bf5d303))
* **test:** force ImportError in test_with_maya_import_error via patch.dict ([05d0278](https://github.com/dcc-mcp/dcc-mcp-maya/commit/05d02785b69bb0c9fd7796ce8b330db39d7704b3))
* **tests:** fix Python 3.7 compat and lint in test_skills_round45 ([e88d0f4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e88d0f4a5ae87d842b77b3dbc3cd71095c780b41))
* **tests:** make search_skills mock assertions Python 3.7 compatible ([d197ece](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d197ecede363906a3aa01c4e7e7efaf2029a3688))
* **tests:** relax maya-scene tool assertion for progressive loading ([#71](https://github.com/dcc-mcp/dcc-mcp-maya/issues/71)) ([d044ee8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d044ee8a8eb61a3556fcce066a4dc869a1695eca))
* **tests:** relax tool assertions for progressive skill loading ([#77](https://github.com/dcc-mcp/dcc-mcp-maya/issues/77)) ([0e773ef](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0e773ef5ef5ff444d105f4a8235ca086bdcd34be))
* **tests:** update E2E assertions for bare tool names (dcc-mcp-core 0.14.1+) ([ea5ff30](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ea5ff30a089df50acf406bbd30adc863809fdbb3))
* **tests:** use tuple indexing for mock.call kwargs on Python 3.7 ([4152a20](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4152a204e5ccd3a103385603dfb76e6eca70de3a))
* **test:** update e2e test for progressive skill/group loading ([17f41c8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/17f41c816e4e9bd3aa6a7809e744696950884ef6))
* **test:** update E2E tool name assertions for core 0.13+ naming convention ([dbf54fb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/dbf54fb93b508c333649a3aebb994208f4a84e9b))
* **test:** update test_skills_round34 for ToolAnnotations/SkillGroup SKILL.md format ([04be232](https://github.com/dcc-mcp/dcc-mcp-maya/commit/04be2320bf1f9dc0bddd6e292ab8ceb0479b7423))
* **test:** update tool name assertions for core 0.13+ naming convention ([e4ed560](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e4ed560bb92752f5c5ff64df7ed2805cb9ca7eb0))
* **test:** use correct param name for activate_tool_group ([18c8ddb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/18c8ddb89dc28dd69b07851df131502bfbfad049))
* update justfile to use create_skill_server (renamed in core 0.13+) ([#74](https://github.com/dcc-mcp/dcc-mcp-maya/issues/74)) ([13eb584](https://github.com/dcc-mcp/dcc-mcp-maya/commit/13eb584159f21f168445e4c27b859cee7b59824c))
* update skill schema fields and render survival coverage ([9485b11](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9485b11ff2ea42477d43a4d8625941a24a437c76))
* Upgrade upload-artifact to v4 ([43dc989](https://github.com/dcc-mcp/dcc-mcp-maya/commit/43dc98939397321423462c56dec232fc03c3d498))
* use core 0.17.31 skill object api ([f922dd1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f922dd17f770f77271c68562641443151e0b62da))
* use core skill load transforms ([e624807](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e62480743be2dae255c3c7995a6dd2a1015464c3))
* use core skill object loading for standalone affinity ([87ec6b2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/87ec6b27c85f8975727ca7ed62b36f1a1ad81c4c))
* **version-probe:** avoid cmds.about off main thread ([a15839f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a15839f40b8a96537f7313daeadd08a70fe09866))


### Performance Improvements

* **maya-scene:** reduce get_scene_info polling cost ([ed80ac2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ed80ac27eaf0b8de69ef4796ecd3e4bb6f4c21a0))


### Code Refactoring

* align Maya adapter with core contracts ([56e520c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/56e520cbf7d3a82ab3ddb6200cd5c30d1ac8eeac))
* align with dcc-mcp-core 0.13 API ([11b2e54](https://github.com/dcc-mcp/dcc-mcp-maya/commit/11b2e54e641dc45242cffb5ac3afb051419862d8))
* **api:** fix Python 3.7 type annotations; refactor 14 skill scripts to use validate_node_exists/batch_validate_nodes; add test_skills_round26 (61 tests) ([f566c19](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f566c19d1945101bcc32d7144d001ac186fb5ec2))
* **api:** replace hand-written objExists guards with validate_node_exists/batch_validate_nodes in maya-attributes, maya-scene, maya-uv-ops, maya-constraints, maya-materials (34 files, 36 objExists removed); add test_skills_round27 (42 tests) ([6eacdee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6eacdeee65a0ee8012ce3d0230206d833e948805))
* **dispatcher:** adopt core HostUiDispatcherBase for Maya UI thread ([35f7ba4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/35f7ba4b996ff6037d16a9f8e8226af84f0b88a8))
* **dispatcher:** split dispatcher.py into a dispatcher/ directory module ([#131](https://github.com/dcc-mcp/dcc-mcp-maya/issues/131)) ([a2d6c7c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a2d6c7c398011b36f30f7e401b07b60b71c57540))
* narrow typed output exception handling ([6ffdd21](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6ffdd21065a120f27409f36df0558a5a628350b9))
* **packaging:** generate .mod file at install time from module-info.json ([333a665](https://github.com/dcc-mcp/dcc-mcp-maya/commit/333a665297ec61d00530ef29f24d3ad57d828738))
* **packaging:** rewrite install scripts and add portable/pipeline ZIP variants ([c01cda5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c01cda55444ebd59cdcf17bb5e97e9e70b310ab9))
* **plugin:** add maya_useNewAPI(); simplify to direct API 2.0 import ([30204b8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/30204b8b42b650dc2019e847448be3ed170fe280))
* reduce bundled skills from 64 to 12 core pipeline skills ([2c57f0d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2c57f0d212140f6fff23a228d6fd1660e4308763))
* remove legacy gateway toggles and align scripting surface ([4933a04](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4933a041d5e3b208fd402d2200c9eac9285f5f69))
* **safe-session:** remove _safe_session module entirely ([4d15510](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4d15510800c730b789c27084de60bc1a25c19c92))
* **server:** migrate to create_skill_manager API + remove dead executor code ([#23](https://github.com/dcc-mcp/dcc-mcp-maya/issues/23)) ([f0e14da](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f0e14da94d021b5fc0ebb110bf9405a39bd07c4f))
* **server:** split MayaMcpServer per SRP into env / executor / loader / probe / transport modules ([#133](https://github.com/dcc-mcp/dcc-mcp-maya/issues/133)) ([58043dc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/58043dc8a4223e08f9fbc35baf02afe0ace26a11))
* **skills:** bulk migrate 136 scripts from cmds.objExists to validate_node_exists; add test_skills_round29 (25 tests) ([c0a4bab](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c0a4babd00bee1ca115b9353aa9c94ce6a709f95))
* **skills:** migrate 18 cmds.objExists guards to validate_node_exists; add test_skills_round31 (70 tests); fix ruff E741 in test_round30 ([0ca9756](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0ca9756a3a5644549dbc4e0067c47e93e55fe539))
* **skills:** migrate 26 list-comp cmds.objExists to batch_validate_nodes; add test_skills_round32 (76 tests) ([951c3bf](https://github.com/dcc-mcp/dcc-mcp-maya/commit/951c3bfdde3bacb628aaaafa114fc512e8c29066))
* **skills:** migrate 44 cmds.objExists guards to validate_node_exists/batch_validate_nodes; add test_skills_round30 (36 tests) ([0b665cd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0b665cdd265ff05fdf0ec83c8689b2634320ab6f))
* **skills:** migrate all 369 skill scripts to dcc_mcp_maya.api ([c4a4552](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c4a4552dd1d55c4a85d9616064b0f90001eaeeb3))
* **skills:** migrate all skills to sibling-file pattern (dcc-mcp-core [#356](https://github.com/dcc-mcp/dcc-mcp-maya/issues/356)) ([#90](https://github.com/dcc-mcp/dcc-mcp-maya/issues/90)) ([2598538](https://github.com/dcc-mcp/dcc-mcp-maya/commit/259853848cfb71aa17261aa01e83b43dfabef6c2))
* **skills:** migrate maya-mash, maya-selection, maya-xgen 15 scripts to skill_entry style; update test_skills_round13 for new API; add test_skills_round28 (49 tests) ([d494184](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d494184e7591622612e0a8d6d569f4526c5049bb))
* split Maya registration into phases ([#208](https://github.com/dcc-mcp/dcc-mcp-maya/issues/208)) ([ac686c0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ac686c09783b3d5066d0946efba60c410f50bf94))
* split standalone e2e scenarios ([fda8c59](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fda8c59495c6428985c1f3fbf0e34237f81b825a))
* **test:** split progressive-loading test into two focused tests ([8483640](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8483640da4d1382c01db2c8c872ac8d736bd3a20))
* use core sidecar dispatchers ([d0b68bf](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d0b68bf9cc9723538772ce8ffe22dffe6022ec4a))
* use DccServerBase from dcc-mcp-core ([#54](https://github.com/dcc-mcp/dcc-mcp-maya/issues/54)) ([906779d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/906779d84d931755dd7838e236d8f2348e3df6b1))


### Documentation

* add AI-friendly documentation and fix VitePress navigation ([a3c7ac0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a3c7ac0701ee6bbd0097567e1a960563dca43a6c))
* add local docs link check ([f54709c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f54709c4ddb159f0215f61686586da36ad70aa32))
* add README status badges ([6e66ad9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6e66ad94ef3cffd77cb50d4f6bc22c73586b15b6))
* add standalone mayapy guide ([a5ae2ac](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a5ae2ac39746a659142570eaf389a8e03b2c6683))
* **advanced:** document defer=True long-running script workflow ([#153](https://github.com/dcc-mcp/dcc-mcp-maya/issues/153)) ([927471c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/927471c0819fbe0d866fb8b24d37fc34f70a390e))
* **agents:** link upstream dcc-mcp-core llms.txt as authoritative API reference ([#134](https://github.com/dcc-mcp/dcc-mcp-maya/issues/134)) ([6f285ee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6f285eebc32c3f13bdace24eaf638b3d2b4297a3))
* clarify sidecar as default runtime ([32aed58](https://github.com/dcc-mcp/dcc-mcp-maya/commit/32aed58b06a3190da1421cc97e82550cc9adda4c))
* clean agent entry docs ([97bfb6f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/97bfb6f28b5ca23f4aa1e57ef99663302af29c70))
* document bundled skills, IPC diagnostics, and include_bundled param ([ce01865](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ce018656d5a5950f7e88c1af02a655619bf7138c))
* document rez skill paths ([4c5f28e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4c5f28e8c5fc27c2f62b9f545aca25af3f336ef1))
* **env:** document DCC_MCP_MAYA_EXCLUDE_STUBS_FROM_TOOLS_LIST ([#238](https://github.com/dcc-mcp/dcc-mcp-maya/issues/238)) ([370d347](https://github.com/dcc-mcp/dcc-mcp-maya/commit/370d3477c4baa411f2608c65003b00e983a0f1b4))
* fix core dependency version inconsistency ([633a9be](https://github.com/dcc-mcp/dcc-mcp-maya/commit/633a9be7413bc83c6aa993698ebee96a79d7cd84))
* fix core dependency version inconsistency in llms.txt and llms-full.txt ([9f39a09](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9f39a0978dca92760bb7b090544b0ab6c8135c46))
* fix tool/skill count errors and add README_zh.md ([6bcca3f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6bcca3f15a407647cb33b32d2d5cc08652da570a))
* fix tool/skill count errors and add README_zh.md ([33c609c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/33c609cf7294a86299b293243ed15e23d737e645))
* fix VitePress AGENTS links ([09e3021](https://github.com/dcc-mcp/dcc-mcp-maya/commit/09e3021801e0ab10b0b939fd6d6d9650162c3711))
* improve Maya install guide ([aa6b7a3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/aa6b7a3f9d8f74e84127779237742226e195b462))
* **maya:** P0-P2 token path, FBX contract, bulk workflow ([be1ca96](https://github.com/dcc-mcp/dcc-mcp-maya/commit/be1ca96d4105c1b6951bc00403a1ccb4afde05f0))
* mention agent setup in quick start ([33391d2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/33391d2e0cccd03b67f859c3fc362ec2d439f948))
* mirror testing strategy in zh ([ab9472e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ab9472e9895f09283c324343aada3d0c1c95a6d0))
* multi-Maya-instance deployment on a single workstation ([#88](https://github.com/dcc-mcp/dcc-mcp-maya/issues/88)) ([#92](https://github.com/dcc-mcp/dcc-mcp-maya/issues/92)) ([297aa02](https://github.com/dcc-mcp/dcc-mcp-maya/commit/297aa029df57a1ce05ebb8356df1a2aa720f385d))
* point AGENTS to upstream VRS gateway replay traces ([b1c5bba](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b1c5bba6e5712b8129f60809e5a639f2730b5892))
* point AGENTS to upstream VRS gateway replay traces ([944cd70](https://github.com/dcc-mcp/dcc-mcp-maya/commit/944cd701e8143775ddc5d226483e9dc7b15d9888))
* refresh readme architecture ([d026b94](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d026b9465d8fe9ba1e6f27d8d7c12d5181088f29))
* remove stale skill_executor references; fix plugin path in AGENTS ([48ef104](https://github.com/dcc-mcp/dcc-mcp-maya/commit/48ef10462e54a07d4e9dc70da167c44f280464e5))
* **skills:** warn about rigidBody dynamics crashes in execute_python ([8e3ebf1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8e3ebf1937940722e749a4643c3307992100c8d5))
* update architecture documentation ([6bfe7f0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6bfe7f00f5dbbeef033e4413f52ac795dc83b7f5))
* update docs site with adapter/scene/snapshot API pages and additional guides ([c8d58f6](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c8d58f68dd8697dc0f9a9524877088d3ec112a61))
* update skill count from 64 to 12 packages (73 scripts) ([8896a25](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8896a25edd60e80c6d598a951ca74244b88de710))
* update skill count from 64 to 12 packages (73 scripts) ([#141](https://github.com/dcc-mcp/dcc-mcp-maya/issues/141)) ([0b4c749](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0b4c749e8a1a00066dd9d713c509d2171ed70f69))
* update version to 0.2.20 and add Rust-backed dispatcher documentation ([f7416fc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f7416fcae2444ec7b6a581bd1a07b3a5b1851954))
* update version to 0.2.20 and add Rust-backed dispatcher documentation ([fcd2303](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fcd23036cdfad7d260cce4d4311772335d714d45))
* use github links for agent setup ([5c71511](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5c71511bf26199d3e0933766bd4b4991386e8882))

## [0.8.16](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.8.15...v0.8.16) (2026-06-21)


### Features

* add maya-asset-source and maya-import-to-scene skills (Wave 2) ([f24acec](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f24acec2a8588aaac39406af93e121245b38dc1e))

## [0.8.15](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.8.14...v0.8.15) (2026-06-21)


### Features

* **maya-render:** add render_scene and setup_hdr_arnold tools ([ef4bc89](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ef4bc89e356f7e10e62f6fc793700a3f726b6567))


### Bug Fixes

* **maya-render:** trim manifest descriptions ([9be1ceb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9be1ceb41f0886cf5e376fff330636a1fe827e98))
* **maya-render:** trim tool descriptions for CI token-budget (PIP-1920) ([2ae4135](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2ae41353eb96e0eac0b02ff98ac15a8c833ada01))


### Documentation

* align tool counts with tools/list surface (72+ instead of 198) ([#399](https://github.com/dcc-mcp/dcc-mcp-maya/issues/399)) ([0deca89](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0deca890fec4663e964806be82dd8aeda7172b02))

## [0.8.14](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.8.13...v0.8.14) (2026-06-21)


### Features

* add docs drift checker ([11641d0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/11641d05aa276bd7f86b943b2bee4b1c99b065da))
* add maya-import-to-scene skill with AssetDescriptor contract support ([73be6ba](https://github.com/dcc-mcp/dcc-mcp-maya/commit/73be6ba6379e4f581d0cdbd51cd50d320dffd869))


### Bug Fixes

* add maya-import-to-scene to affinity annotator and trim input_schema ([c29fbd6](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c29fbd65f61f3a090965d12a22ff4ea9666fdf9c))
* **ci:** guard docs drift export failures ([c2dca5d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c2dca5d024a913bc2c8a3ed46d50cf7d32f0c270))
* **ci:** skip docs drift check on invalid tools list ([dc323b4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/dc323b4ffb62d33cb85fa7d2cd9663ea0406e405))
* resolve ruff E741 and F841 in maya-import-to-scene ([6215e17](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6215e17a30a0772c622255b373459f7379f83f7f))
* update doc tool counts to 77+ and relax docs drift checker ([a5c2c62](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a5c2c627950318d85850508b1397bd91c73e75a2))


### Documentation

* align tool counts with current surface ([ea739e6](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ea739e64f69fa34ae9f5a6df3d5c0969d6daff6c))
* sync skill counts (26 packages, 74+ tools) and core dependency version ([01bbc64](https://github.com/dcc-mcp/dcc-mcp-maya/commit/01bbc64c3b3119704afd15c750ee3a30672c4aa1))

## [0.8.13](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.8.12...v0.8.13) (2026-06-15)


### Bug Fixes

* publish sidecar discovery endpoint ([1507336](https://github.com/dcc-mcp/dcc-mcp-maya/commit/15073362f6f266afb7ca6bb2b94065ca93bdca95))

## [0.8.12](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.8.11...v0.8.12) (2026-06-14)


### Bug Fixes

* add source_file and main() router for maya-scripting introspect tools ([2726da3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2726da38a9fb143d7354b2c25f49c1cf384e74d2))
* align maya-primitives inputSchema with script parameter names ([3552cd8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3552cd8912ba03ffafe3f2f4fb2551f43da55503))

## [0.8.11](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.8.10...v0.8.11) (2026-06-14)


### Features

* provide complete input_schema for all 203 built-in Maya tools ([fcc50b8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fcc50b8a90e763011e4b7544f592112246b9f4da))


### Bug Fixes

* remove extraneous f-prefix in test assertion ([ce0df13](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ce0df130314ac26c35795229f40603ef40d101ad))

## [0.8.10](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.8.9...v0.8.10) (2026-06-14)


### Bug Fixes

* implement load_skill and get_skill_info as built-in sidecar actions in Maya dispatcher ([f8bed41](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f8bed41a31629ffa559ae7426be68f2c8bd3f462))

## [0.8.9](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.8.8...v0.8.9) (2026-06-12)


### Bug Fixes

* align cli smoke with gateway slugs ([0309e02](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0309e0267bb00467563238af1a0820e8a95ab9ea))
* align maya sidecar diagnostics ([949e92e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/949e92eea407ce0d0b44a4bc9d8da8fdeafb095b))
* keep maya sidecar diagnostics visible ([b1b5a95](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b1b5a9587d34cae9b64aa91246e41a1f1feea1c5))
* sanitize maya sidecar instance ids ([02f25a7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/02f25a7a5171e8fa9668f5b6bce6e14448173b34))

## [0.8.8](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.8.7...v0.8.8) (2026-06-11)


### Bug Fixes

* remove core compatibility shims ([5f2bdf3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5f2bdf3b69777e55aaf2acad9bceca663b7650f5))

## [0.8.7](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.8.6...v0.8.7) (2026-06-11)


### Bug Fixes

* align core registration and gateway runtime ([5088127](https://github.com/dcc-mcp/dcc-mcp-maya/commit/50881271229cbb9c9fc4c35585ef713b3fed8e30))
* expose packaged gateway binary to core ([61fd166](https://github.com/dcc-mcp/dcc-mcp-maya/commit/61fd166e37d749aea08f4d836f0e08912a61afd8))

## [0.8.6](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.8.5...v0.8.6) (2026-06-10)


### Bug Fixes

* **maya:** improve gateway banner messaging and add deferred health probe ([8b03f81](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8b03f8166fe2c9edbb366c992348eb701f973d3a))

## [0.8.5](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.8.4...v0.8.5) (2026-06-08)


### Features

* **maya:** adapt to core v0.18.14 — shared registration + 4 seam controllers ([860924a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/860924ab4849a77c411eac449155d1d82576a229))


### Bug Fixes

* **maya:** fallback import for dcc_mcp_core._registration backward compat ([57a94a2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/57a94a2a36c15733a5f50c0e012e63e516664a7f))
* **maya:** remove unused PhaseOutcome/RegistrationReport re-exports ([a76f0ee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a76f0eec576eccdd1e1c688501d328f126b4ceaa))


### Code Refactoring

* **maya:** import shared registration base classes from dcc_mcp_core ([6683f80](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6683f804bb9c2d0852724b01bba65ae726dbd2e7))

## [0.8.4](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.8.3...v0.8.4) (2026-06-08)


### Bug Fixes

* **ci:** add buildkit image retry to handle Docker Hub transient failures ([8d0da1e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8d0da1eaa6cffc222e2543753d273d200be062bc))

## [0.8.3](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.8.2...v0.8.3) (2026-06-08)


### Features

* update maya-render SKILL.md and SKILLS_INDEX.md cross-refs ([bbd8eec](https://github.com/dcc-mcp/dcc-mcp-maya/commit/bbd8eecf439860b9067be21fbd5b71afd42e9f59))

## [0.8.2](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.8.1...v0.8.2) (2026-06-07)


### Bug Fixes

* **ci:** add fetch-depth: 0 to test-mayapy-py37 checkout step ([2cf60d4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2cf60d4d81e0aebc1e994d766d90e60671e09c04))

## [0.8.1](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.8.0...v0.8.1) (2026-06-07)


### Bug Fixes

* **ci:** handle git ls-files failure in shallow checkout and fix lint ([d0e0e5e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d0e0e5e09e5b329091a56a920ab305ed318554c5))

## [0.8.0](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.7.2...v0.8.0) (2026-06-07)


### ⚠ BREAKING CHANGES

* Removes dcc-mcp-ipc and fastmcp dependencies. The MCP server now runs directly inside Maya using dcc-mcp-core's McpHttpServer (MCP 2025-03-26 Streamable HTTP spec).

### Features

* add agent setup skill ([8fca6e1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8fca6e1b75e26b355d30982c9c6c6170575f9916))
* add defaults block to all skill tools.yaml files ([3184be5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3184be545b5acfa7ae433e0b2482efe0174e4fa3))
* add maya dev artifacts and node refs ([58662fe](https://github.com/dcc-mcp/dcc-mcp-maya/commit/58662fe6e2cebb1d0ef05e6caf5c638cfb58cf6d))
* add maya dev assistant skill ([b6db806](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b6db806de0ab0b09f29fe1b81152afffd97643f4))
* add maya-link/maya-unlink/maya-dev recipes for local development ([c043af9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c043af9c61461b1a01313fa83c95c7decacacbd2))
* add minimal-mode default tool surface with progressive loading ([#80](https://github.com/dcc-mcp/dcc-mcp-maya/issues/80)) ([a4b8034](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a4b8034bc452184d1d62d71b8a4a0bbd172602a1))
* add skill discovery API, search-hint fields, and test rounds 35-40 ([ec04b4a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ec04b4a290ac001c266d5dcc95aca3174265521a))
* add SKILL.md lint checker, fix merge conflicts, add pyyaml dev dep ([26c20ba](https://github.com/dcc-mcp/dcc-mcp-maya/commit/26c20bad4c491625bd894f035e581b24a261c6d6))
* adopt core host dispatcher for Maya skills ([#177](https://github.com/dcc-mcp/dcc-mcp-maya/issues/177)) ([c826faa](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c826faa1ca3ddbff2f0e6fb4f4b08fa796a5047e)), closes [#136](https://github.com/dcc-mcp/dcc-mcp-maya/issues/136) [#173](https://github.com/dcc-mcp/dcc-mcp-maya/issues/173) [#176](https://github.com/dcc-mcp/dcc-mcp-maya/issues/176)
* **api:** add batch_validate_nodes, require_any_param, get_param_list helpers; refactor skinning-utils to use validate_node_exists ([5510a1b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5510a1b46a12c82e29ad6769f9ff30cbc24243da))
* **api:** add dcc_mcp_maya.api — unified skill authoring helpers ([24ff160](https://github.com/dcc-mcp/dcc-mcp-maya/commit/24ff1602920405f3a119e6c7318a4c7c6398f514))
* **api:** add ensure_valid_name, build_context_dict, cross-DCC model helpers; feat(test): add conftest load_and_call helpers + test_skills_round10 (90 tests) ([ff6e8e2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ff6e8e2e2b1f286b5f8395833be10d41f50f1db1))
* **api:** add require_param, validate_node_exists, validate_node_type helpers; add prompt= to all 172 skill scripts ([eb5387f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/eb5387f2839ae411553fd3bb5d41e6ed28cbcb0d))
* **api:** emit maya_warning on Arnold fallback in create_hdri_dome and create_render_pass; add test_skills_round42 (27 tests) ([6ac6ed4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6ac6ed41dfbdf71eadfaedba47a49f27e3303544))
* **api:** emit maya_warning on Arnold fallback in load_hdri; achieve 100% coverage (test_skills_round41) ([45c4f2e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/45c4f2e980c657379101aed643f4564741bc1348))
* **capabilities:** add DccCapabilities module, server.get_capabilities(), get_frame_range skill; fix test_round41 port conflict; add test_skills_round44 (47 tests) ([7081b96](https://github.com/dcc-mcp/dcc-mcp-maya/commit/7081b96c5b53fe1a364a6b7861eb68dac5bcdad8))
* **capability:** publish unloaded skills in capability manifest ([#178](https://github.com/dcc-mcp/dcc-mcp-maya/issues/178)) ([2b66124](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2b661243ad9870069e0abae0de78a7c931b040cc)), closes [#174](https://github.com/dcc-mcp/dcc-mcp-maya/issues/174)
* **ci:** add Maya .mod module distribution with offline packaging ([ecdf1b5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ecdf1b5218855238fdf3820c2cb5cbbfa1921efa))
* **core-0.14.22:** wire tool_exposure + cursor-safe names, typed output helper ([#172](https://github.com/dcc-mcp/dcc-mcp-maya/issues/172)) ([bf1f617](https://github.com/dcc-mcp/dcc-mcp-maya/commit/bf1f61769fead1c64a1c1af05d149e1b514dea31))
* **dispatcher:** add MayaUiDispatcher + MayaUiPump + MayaStandaloneDispatcher ([2d1c869](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2d1c8695f780cd3f64c5058707e2e54768f0f961)), closes [#66](https://github.com/dcc-mcp/dcc-mcp-maya/issues/66)
* **dispatcher:** add submit_async_callable + gateway integration tests ([#85](https://github.com/dcc-mcp/dcc-mcp-maya/issues/85) [#86](https://github.com/dcc-mcp/dcc-mcp-maya/issues/86) [#88](https://github.com/dcc-mcp/dcc-mcp-maya/issues/88)) ([62cb6dc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/62cb6dc0a65f5e9515ab04b341a241b6c7d3a267))
* **dispatcher:** cooperative cancellation + pump overrun stats ([#85](https://github.com/dcc-mcp/dcc-mcp-maya/issues/85)) ([0be12e1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0be12e1e8bc0fe9bb9623633d24ae101ce37764c))
* **docker:** Add Docker-based multi-version Maya testing support ([39a757b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/39a757bccc7b253d66578ba3d7f7c66ea6cf160e))
* **execute_python:** auto-marshal user code onto Maya's main thread ([e741a3c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e741a3c5678553263136583c2696218bba93e3dc))
* **execute_python:** single-writer queue for concurrent main-thread marshalling ([edcbd49](https://github.com/dcc-mcp/dcc-mcp-maya/commit/edcbd497a24a15f5e18d3553fce22a6d908c94ef))
* **executor:** universal main-thread safety net + affinity field enforcement ([06f6a92](https://github.com/dcc-mcp/dcc-mcp-maya/commit/06f6a923ac06f28ba1f653e960e8c443602ea63a))
* expand maya atomic skills ([85a17fd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/85a17fda370044e18b0439b92eb7bc44b0952747))
* finalize maya-dev tooling ([aaba1f2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/aaba1f2c88fab6de080108430a61565877a0a230))
* **gateway:** compact capability manifest + context snapshot ([#163](https://github.com/dcc-mcp/dcc-mcp-maya/issues/163), [#164](https://github.com/dcc-mcp/dcc-mcp-maya/issues/164), [#165](https://github.com/dcc-mcp/dcc-mcp-maya/issues/165)) ([#166](https://github.com/dcc-mcp/dcc-mcp-maya/issues/166)) ([a04158f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a04158ffff8902c98763f113d4080944fea19437))
* **hotreload:** automatic skill hot-reload without server restart ([39adb42](https://github.com/dcc-mcp/dcc-mcp-maya/commit/39adb4287cc64698c5fde7a4d6b4b9546d1bd9b7))
* label standalone gateway sidecars ([3b1d03e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3b1d03e3b190eb6281bc7c5a92a439fc3573e3f1))
* **maya-render:** add background render_frame tool ([0e47b08](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0e47b0871129d79779a362fa57b0986fe7a45a7a))
* **maya-render:** add debug capture workflows ([91a0a85](https://github.com/dcc-mcp/dcc-mcp-maya/commit/91a0a85cf6050217c4e86bb622f7328d8e28f01d))
* **maya-render:** promote debug capture workflows ([670468a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/670468ae114ced5919f996c1afd58b61f3c46cd6))
* **maya:** add agent compatibility helpers ([4b2dc16](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4b2dc16600c00319e0315bcf26c8053b070e852d))
* migrate to release-please for automated versioning and PyPI publish ([#13](https://github.com/dcc-mcp/dcc-mcp-maya/issues/13)) ([b40acb1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b40acb1af1a1425df0865ce6e746a8899f242001))
* normalize maya node contexts ([1cd033b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1cd033b49d1724436b23d2f80e467b2bd94899de))
* **plugin:** default gateway mode + non-blocking restart + startup banner ([978069b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/978069b42a8caf7dad2a8a30b2052ddf8d69032a))
* **plugin:** replace MCP menu items with OpenAPI docs and Admin panel links ([86c6649](https://github.com/dcc-mcp/dcc-mcp-maya/commit/86c6649ead2edbaf12cb72160c3f497702b5c6d4))
* **project:** wire dcc-mcp-core register_project_tools into MayaMcpServer ([#576](https://github.com/dcc-mcp/dcc-mcp-maya/issues/576)) ([#169](https://github.com/dcc-mcp/dcc-mcp-maya/issues/169)) ([419bfa1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/419bfa109d1200188ea8ccd581d37bba334324fb))
* publish maya-dev run check events ([4c011d8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4c011d8e033ba40901c916797c97cb06aeda3c1a))
* **queue:** wedge detection + drain_pending + io action=drain (auto-unwedge) ([aebb08b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/aebb08b72ea09faf057f25fed389a11053c88987))
* **readiness:** wire three-state ReadinessProbe into MayaMcpServer ([#184](https://github.com/dcc-mcp/dcc-mcp-maya/issues/184)) ([#188](https://github.com/dcc-mcp/dcc-mcp-maya/issues/188)) ([932d8ee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/932d8ee7a26d43c56d74dd8717c09e6ab9acb0cf))
* refactor to new architecture — McpHttpServer embedded in Maya ([#8](https://github.com/dcc-mcp/dcc-mcp-maya/issues/8)) ([dca6180](https://github.com/dcc-mcp/dcc-mcp-maya/commit/dca618054d8dc2a841ea949bbbb75ebf36cb6286))
* **regression:** add strict skill-only Maya performance regression suite (PIP-481) ([b8db771](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b8db771d719c277e6d39cf0d24dcd803bc788646))
* **resources:** wire Maya scene + producers into core 0.15.0 ResourceRegistry ([#187](https://github.com/dcc-mcp/dcc-mcp-maya/issues/187)) ([#190](https://github.com/dcc-mcp/dcc-mcp-maya/issues/190)) ([8feca51](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8feca51158dda7c30ed499ceb1e30aa810583541))
* **schema:** add input_schema to maya-rigging, maya-scene, maya-render tools.yaml ([319e953](https://github.com/dcc-mcp/dcc-mcp-maya/commit/319e9536d0cda242fcc4576a0c3578d74142c5e3))
* **scripting:** spill long inline execute_python to host temp file ([0cf1b59](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0cf1b5997114d6aa514e5d609f268e7465e5cc78))
* **server:** add gateway support + rename plugin to fix namespace collision ([e4733ca](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e4733ca44f695e6b6069121a9cf3e7a73ded7ab9))
* **server:** add is_skill_loaded, get_skill_info to MayaMcpServer; add test_skills_round45 (48 tests) ([cb28026](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cb28026091db66c1105d7aab4654524c6bc41015))
* **server:** auto-include dcc-mcp-core bundled skills by default ([1318bc7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1318bc7968d8d52c6ceaf6b35f2b0902cc0dfb88))
* **server:** DCC_MCP_MAYA_STRICT_SKILL_SCAN + stale-aware discovery ([#144](https://github.com/dcc-mcp/dcc-mcp-maya/issues/144)) ([4eff2ee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4eff2ee8a5d9878028f37d7f36536c529570b3b3))
* **server:** DCC_MCP_MAYA_STRICT_SKILL_SCAN + stale-aware discovery ([#144](https://github.com/dcc-mcp/dcc-mcp-maya/issues/144)) ([c6e513a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c6e513a4d48eec4265deca99ed4547d6f3269d99))
* **server:** drain attached MayaUiDispatcher on stop() ([#85](https://github.com/dcc-mcp/dcc-mcp-maya/issues/85), [#89](https://github.com/dcc-mcp/dcc-mcp-maya/issues/89)) ([664936f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/664936fd8755fed89416ed1503de2f643859619c))
* **server:** register diagnostic IPC handlers for dcc-diagnostics skill ([a17d038](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a17d038d609b28bb1eaa2ae73328ad97785d2f4e))
* **server:** wire Prometheus metrics, job persistence, and gateway routing ([#86](https://github.com/dcc-mcp/dcc-mcp-maya/issues/86), [#87](https://github.com/dcc-mcp/dcc-mcp-maya/issues/87), [#89](https://github.com/dcc-mcp/dcc-mcp-maya/issues/89)) ([a348d36](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a348d364fcd0a467c6a713e1c2fa757f704b9ac7))
* **server:** wire workflows + job recovery knobs ([#145](https://github.com/dcc-mcp/dcc-mcp-maya/issues/145)) ([355449c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/355449cc7e8f1f07f8151d0295df2b5c46df4b14))
* **server:** wire workflows + job recovery knobs ([#145](https://github.com/dcc-mcp/dcc-mcp-maya/issues/145)) ([f73e4f7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f73e4f7aaf63fefb0227af5d107536fc2b666421))
* **shutdown:** harden plugin for non-cooperative Maya exits ([#186](https://github.com/dcc-mcp/dcc-mcp-maya/issues/186)) ([#189](https://github.com/dcc-mcp/dcc-mcp-maya/issues/189)) ([148e931](https://github.com/dcc-mcp/dcc-mcp-maya/commit/148e93111c7260fa0e54184eb4a7793e35e198bc))
* **sidecar:** Maya-side wire-frame dispatcher — closes the sidecar → DCC loop (RFC [#998](https://github.com/dcc-mcp/dcc-mcp-maya/issues/998) Phase 2) ([#246](https://github.com/dcc-mcp/dcc-mcp-maya/issues/246)) ([4800635](https://github.com/dcc-mcp/dcc-mcp-maya/commit/480063561020da86ced163dfe0b99f9eaecc25a4))
* **sidecar:** opt-in dcc-mcp-server sidecar shim + Maya plug-in (RFC [#998](https://github.com/dcc-mcp/dcc-mcp-maya/issues/998)) ([#244](https://github.com/dcc-mcp/dcc-mcp-maya/issues/244)) ([375fac2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/375fac2a2483235a5ef39f20373367ae7447987e))
* **sidecar:** switch Maya wire to qtserver:// (RFC [#998](https://github.com/dcc-mcp/dcc-mcp-maya/issues/998) Addendum B item 2) ([b92f746](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b92f746ff57b40d730c0d5d513544004878fe70c))
* **sidecar:** use core launch lifecycle contract ([872b7ac](https://github.com/dcc-mcp/dcc-mcp-maya/commit/872b7acc5918c947df1f5b8d4f3282edcaf31ff3))
* Skills-first architecture — inline scripts, remove actions layer, SkillCatalog API ([e8a3aac](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e8a3aac8377dd30b18fe07f45a6259890d368811))
* **skills:** add defaults block to tools.yaml for DRY configuration ([9aae495](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9aae495516f3e5583772dbbcc735f25405eaa5ae))
* **skills:** add inputSchema to high-impact tools ([#149](https://github.com/dcc-mcp/dcc-mcp-maya/issues/149)) ([963cf6d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/963cf6dc313d5c810bac0b245fae5582963f2991))
* **skills:** add Maya introspect provider + OpenMaya per-version index ([#117](https://github.com/dcc-mcp/dcc-mcp-maya/issues/117), [#115](https://github.com/dcc-mcp/dcc-mcp-maya/issues/115)) ([c61ca52](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c61ca52822314c88106fda6d0acac60541216370))
* **skills:** add maya-annotation, maya-audio, maya-cache, maya-color-grading, maya-constraints-advanced skills ([766a058](https://github.com/dcc-mcp/dcc-mcp-maya/commit/766a058aac8472e2cb5d2def0379ab22dcf8f1f4))
* **skills:** add maya-blend-shape-utils, maya-xform-utils, maya-spline-ik, maya-gpu-cache, maya-instancer skills ([9666097](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9666097a1021199bde7729aa236c1dce8f8d5efc))
* **skills:** add maya-expressions scripts, maya-mocap, maya-muscle, maya-scene-assembly, maya-proxy-mesh skills ([48102c5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/48102c534be06535b03876fd866d5e1a7f222614))
* **skills:** add maya-fluid, maya-ocean, maya-cloth-sim, maya-grooming, maya-export-preset skills ([25971e2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/25971e201ffc5d08901b83ee905c5064b93cf19e))
* **skills:** add maya-paint-effects, maya-hdri, maya-camera-sequence, maya-namespaces, maya-texture-bake skills ([4b5bbee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4b5bbee1294a1a46218fb592bbaca7bbb2794ddb))
* **skills:** add maya-scripting, maya-utility, maya-pipeline skills ([1da44ae](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1da44ae1f52dd1f14d9bb4b3406d808f1605f384))
* **skills:** add maya-shot-export, maya-material-library, maya-toon, maya-nparticles, maya-render-farm skills ([5e8920a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5e8920a5e2a8a465faebe5ad3a789571d687550e))
* **skills:** add maya-skinning-utils, maya-rig-utils, maya-render-passes, maya-pose-library, maya-light-rig skills ([afb86a8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/afb86a8fbf645b6cc081459217db15f0cf83e212))
* **skills:** add mtoa plugin availability guards to all 5 maya-arnold-aov scripts; add test_skills_round43 (28 tests) ([c2bc336](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c2bc336b069355accb749031b373ff1aacbba15a))
* **skills:** add ToolAnnotations and SkillGroup to all 64 skills ([e41a1a1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e41a1a175c72a3dff4959f25b6ab82ee2d8fa4bd))
* **skills:** annotate bundled tools.yaml with execution/affinity ([#84](https://github.com/dcc-mcp/dcc-mcp-maya/issues/84)) ([#91](https://github.com/dcc-mcp/dcc-mcp-maya/issues/91)) ([1b63b82](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1b63b82c42d4fd7f0c76fe41dcc563aa5a91123a))
* **skills:** elevate maya-scripting as primary fall-through entry (bitter-lesson) ([c2a5ac2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c2a5ac2e6f25cbe15d2057b819e259505a7dc454)), closes [#114](https://github.com/dcc-mcp/dcc-mcp-maya/issues/114)
* **skills:** implement layered skill architecture with explicit routing ([#100](https://github.com/dcc-mcp/dcc-mcp-maya/issues/100)) ([f24f4c7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f24f4c7e4bc8e4890f8f57e39efc85aeff36663e))
* **skills:** maya-render-farm honours cooperative cancellation ([#85](https://github.com/dcc-mcp/dcc-mcp-maya/issues/85)) ([6d0db98](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6d0db98889e907f46724f51acf581a4f43b09d26))
* **skills:** migrate all 369 skill scripts to dcc_mcp_core.skill API ([fb7a926](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fb7a92600190cf601935f58e0aa07e63a9f8b6e3))
* **skills:** restore 10 bundled skills for mayapy E2E coverage ([#180](https://github.com/dcc-mcp/dcc-mcp-maya/issues/180)) ([253280c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/253280cf46ddde9556e798e70add51fc480e02b1))
* **skills:** Skills SOP — 179+ Maya MCP actions, E2E coverage, multi-instance tests ([f211cbd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f211cbdbe0ada022866d766ead2fa465bd3a7b8d))
* wire maya sidecar remote gateway ([3c377d5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3c377d5ceac189f29338814a4d23b8b9e87695f5))


### Bug Fixes

* Add mayapy availability check and lint fixes for CI ([21089e9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/21089e9bb9d78dd0ceadf2c2704b4a8478e3300c))
* address maya-dev review feedback ([b5d540c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b5d540c730e3d32cd738b4800de40207496814f5))
* align maya CI with core 0.15.9 ([27707ac](https://github.com/dcc-mcp/dcc-mcp-maya/commit/27707ac067f0c5eab8be05ec2a9e079235170be8))
* align maya with core 0.17.9 ([82d8ff2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/82d8ff2141a87bdaed8b692525bd7d089cca6786))
* align MayaMcpServer with DccServerBase 0.15.9 ([783dacc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/783daccc6fa090f77f4c20a24e4e5ae30cf23f72))
* align scripting schema contract tests ([cd72d77](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cd72d779022e8c1c00f579900bf4d354f415a5b0))
* align with dcc-mcp-core 0.14.13 API (find_skills -&gt; search_skills) ([185e164](https://github.com/dcc-mcp/dcc-mcp-maya/commit/185e16412fed9c9b07c7bdde53a9853623ab2135))
* **annotation:** use hasattr check for standalone cmds.annotate detection ([9d6b89a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9d6b89a833d5eb61240df64d66ad108271178d7c))
* Apply ruff format to resolve formatting issues ([2d43a7e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2d43a7e5bcd658a3647d4da67f15aacbf7a9d445))
* auto-install GUI dispatcher for start_server ([744301b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/744301b826caa73a2205b877e6f6a96deb117f09))
* **ci:** apply ruff format to strict skill-only regression files ([a860f36](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a860f363113a80d5a665b3a8380b541bf2bfa73f))
* **ci:** exclude integration tests from standard CI run ([3eb3f20](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3eb3f200548976b94e4633600930e2ff013f9db2))
* **ci:** exclude packaging marker from default test run and fix lint issues ([e08012b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e08012b635849e96ea4cd76e5c74c64acde416a3))
* **ci:** fix e2e PYTHONPATH expansion and narrow test collection ([dec6763](https://github.com/dcc-mcp/dcc-mcp-maya/commit/dec6763fcb1c14d53263aa75db23d52909ec8340))
* **ci:** fix ruff I001 import order and annotator idempotency ([10b97bb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/10b97bb7bd393ea3c9f9c9c8661c026364eada38))
* **ci:** fix SSL certificate failure in assemble step on Maya 2022/2023 ([46fd348](https://github.com/dcc-mcp/dcc-mcp-maya/commit/46fd3482b60e591aa43d43000dfda1d4d2d76b78))
* **ci:** format diagnostics.py and fix test_start_server assertion ([a2e3c54](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a2e3c54b4a3fe9d6f3cee1c39dd3d68272fa4e99))
* **ci:** install pytest deps into mayapy before running e2e tests ([404df33](https://github.com/dcc-mcp/dcc-mcp-maya/commit/404df332ce5ad42bccfe7e663e16508dda595241))
* **ci:** isolate workflow_dispatch from push concurrency in release workflow ([#338](https://github.com/dcc-mcp/dcc-mcp-maya/issues/338)) ([40ab983](https://github.com/dcc-mcp/dcc-mcp-maya/commit/40ab983ed1bfd928e940a6eb3591908b7115cb53))
* **ci:** require Python 3.8+ for dcc-mcp-core 0.17.3 and stub _config in tests ([8fbb44c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8fbb44c8bf3cfa99a2f4452172898be9fa294451))
* **ci:** resolve lint errors, Python 3.7 compat, and missing ZH docs ([1c0b44e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1c0b44ee65f07376277588b70b7abaf4a37d77d4))
* **ci:** update e2e.yml for new assemble output paths ([9567833](https://github.com/dcc-mcp/dcc-mcp-maya/commit/956783310cd0c0c132a0b00783025e022f0ce7e5))
* **ci:** use ubuntu-22.04 for Python 3.7 (ubuntu-latest is 24.04, dropped 3.7) ([#12](https://github.com/dcc-mcp/dcc-mcp-maya/issues/12)) ([ccda505](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ccda505d4fb21a08260cbdc7e36a409fcd70e3b3))
* **deps:** bump dcc-mcp-core to 0.14.19 for three-tier gateway election ([#143](https://github.com/dcc-mcp/dcc-mcp-maya/issues/143)) ([3a78593](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3a78593bedbc31c72702919d4ae105603e43aee6))
* **deps:** bump dcc-mcp-core to 0.14.19 for three-tier gateway election ([#143](https://github.com/dcc-mcp/dcc-mcp-maya/issues/143)) ([23387e0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/23387e09f5b46938c14845fcd409504225f175bb))
* disable in-process gateway for maya sidecar ([59693dd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/59693dd28c1e2bd5ac18799fc00775cce0d11d00))
* **docs:** validate VitePress build on PRs ([#234](https://github.com/dcc-mcp/dcc-mcp-maya/issues/234)) ([8645a56](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8645a5693d2bdf30399de700f39375466bd3fd82))
* document sidecar runtime for module archives ([8e71b0d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8e71b0d9d2c00ba8847c7355c95941290c8c5de5))
* **e2e:** exclude packaging marker from unit test step in e2e workflow ([f558bd3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f558bd35a938c41a7085aecbc61319f916d5147e))
* **e2e:** fix annotation, metadata, script node and Python 3.7 test failures ([ac46ac4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ac46ac447b96488a4ec58068a4d3ee9f69ce2079))
* **e2e:** fix deformer E2E tests and mark HTTP tool-call tests as xfail ([592be22](https://github.com/dcc-mcp/dcc-mcp-maya/commit/592be2284471bf5f8a570d468b293b250210bb23))
* **e2e:** lazy-import requests in GatewayTestClient to fix E2E conftest loading ([d913259](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d91325975b70e42f462f4959bc775f2d17e146e3))
* **e2e:** PIP-181 — phantom skill cleanup, Alembic export, MayaOutputCapture opt-in ([bcdebe2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/bcdebe27bc99b7e27b3d0f44ed3066b2fe701836))
* **e2e:** PIP-181 — phantom skill cleanup, Alembic export, MayaOutputCapture opt-in ([688bedf](https://github.com/dcc-mcp/dcc-mcp-maya/commit/688bedf024fa9cb6e25a82c1cc0f962683d54cb9))
* **e2e:** resolve all e2e test failures ([eff4f31](https://github.com/dcc-mcp/dcc-mcp-maya/commit/eff4f31d20ea81ae4f1a1e7ac73797ecfc683f7a))
* enforce maya affinity and default sidecar ([4caaac8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4caaac86b7940a6e81d0b2cc8933c78ff6642f75))
* ensure Python 3.7+ compatibility across all source files ([#10](https://github.com/dcc-mcp/dcc-mcp-maya/issues/10)) ([8952145](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8952145390a381ad677250cf84dc5f5350048937))
* exclude __skill__*/__group__* stubs from tools/list (issue [#174](https://github.com/dcc-mcp/dcc-mcp-maya/issues/174)) ([#185](https://github.com/dcc-mcp/dcc-mcp-maya/issues/185)) ([05e1d6a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/05e1d6ae3f4a52b254d19fac155149ac93fb5490))
* **execute_python:** default MayaOutputCapture to no-op; opt-in via env var ([b62a7b1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b62a7b1684fddd9fa4e4b969227953541043964d))
* **executor:** honor tools.yaml affinity: any at runtime ([#168](https://github.com/dcc-mcp/dcc-mcp-maya/issues/168)) ([f17ea96](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f17ea96287d1a10436060f43542fe43747cc3c1c))
* **executor:** replace catalog.set_in_process_executor with register_handler for core 0.14.14 ([a829f74](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a829f748a987bab4227790c519a55bdb04182300)), closes [#122](https://github.com/dcc-mcp/dcc-mcp-maya/issues/122)
* **executor:** wrap dispatcher errors + pass DeferredToolResult through ([#151](https://github.com/dcc-mcp/dcc-mcp-maya/issues/151), [#153](https://github.com/dcc-mcp/dcc-mcp-maya/issues/153)) ([9eef36b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9eef36b61bb8214c57bcadb526ec8266984189a9))
* guard cmds file prompts ([4f1d5d0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4f1d5d0e4d5748cb7f7fe220ff600cd20b43a695))
* guard Maya playblast empty outputs ([ff667b5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ff667b5555d8da49d76b46c18212482d03d2a2d2))
* harden ci compatibility tests ([392d77c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/392d77c97b293b3d7728843ddcc605c112d5f806))
* harden maya file prompt paths ([6f1dc4f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6f1dc4fc399c531cf8036a50f0f1fdcfa38bc9ff))
* harden Maya plugin threading and execute_python ([3ef789a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3ef789a6f4cade4d44ecc5c5221fbcfa276ab671)), closes [#211](https://github.com/dcc-mcp/dcc-mcp-maya/issues/211) [#212](https://github.com/dcc-mcp/dcc-mcp-maya/issues/212) [#213](https://github.com/dcc-mcp/dcc-mcp-maya/issues/213) [#214](https://github.com/dcc-mcp/dcc-mcp-maya/issues/214) [#215](https://github.com/dcc-mcp/dcc-mcp-maya/issues/215) [#216](https://github.com/dcc-mcp/dcc-mcp-maya/issues/216) [#217](https://github.com/dcc-mcp/dcc-mcp-maya/issues/217) [#218](https://github.com/dcc-mcp/dcc-mcp-maya/issues/218)
* harden maya small failure paths ([972a01f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/972a01fdd9a93dfad3241bbe66897cc37ff79920))
* keep standalone skill discovery stdlib-only ([6132003](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6132003409fb7d6829b4c2103d5feb5f98dc2db6))
* **lint:** add missing maya.cmds import in phantom-skip e2e file ([35d24fd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/35d24fd3c56cf93d37fdde3ed7b53cc7dd3b3dff))
* **lint:** remove unused call import and fix import order in test_skills_round46 ([186d4f1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/186d4f12e276b703af3474f091a9585d0b94293d))
* make get_maya_version_string thread-safe with caching ([cac7828](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cac782846dd7c0f428dbd65e23487cc1b1fc1b1e))
* make get_maya_version_string thread-safe without breaking unit tests ([84de7fd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/84de7fd9a039ebf82871a5b326cbf79302fde0aa))
* **maya:** commandPort hygiene and timeout_hint_secs in dispatcher ([#249](https://github.com/dcc-mcp/dcc-mcp-maya/issues/249)) ([c866f8a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c866f8aa6cf6368da06d1d57b98bfcaf88434ccf))
* **maya:** delegate gateway election to sidecar when SIDECAR=1 ([24639e4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/24639e4b295794a25a7b6b153b567752682bbf88))
* optimize maya affinity compatibility ([fc2e574](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fc2e574482c9b65362492d622273363d227f204c))
* **packaging:** add README.txt fallback in assemble_mod when file not in git checkout ([cf61cc0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cf61cc055b2a1e4ccec7050bcc13a488a9c677f1))
* **packaging:** add README.txt to git tracking (was excluded by *.txt in .gitignore) ([a90ac8e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a90ac8e2dd6633703fc80d68e4b16d208cca25f2))
* **packaging:** ensure packaged .mod module works in Maya standalone/batch mode ([b36f689](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b36f689eab0c07750124dce96501d21455e17921))
* **packaging:** replace pip download with PyPI JSON API for cross-platform wheel retrieval ([9331ca3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9331ca3e2d6e5c91c14aeccd46d250a25254914e))
* **packaging:** replace pip download with PyPI JSON API for cross-platform wheel retrieval ([85ca7c8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/85ca7c83e0c358f5b18fd84a93646a915f308a09))
* **plugin:** defer startup via evalDeferred when autoloaded in interactive Maya ([7653020](https://github.com/dcc-mcp/dcc-mcp-maya/commit/765302045e3a97fda83ceb5c103f08df5c033187))
* **plugin:** disable Maya AutoSave for the duration of MCP session ([9d7b836](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9d7b836c6490f90f00585777d679d41074488124))
* **plugin:** export DCC_MCP_PYTHON_EXECUTABLE / init snippet before server start ([2f57c4e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2f57c4ea124a9054f6b071abaebdf826cb5b6d05)), closes [#63](https://github.com/dcc-mcp/dcc-mcp-maya/issues/63)
* **plugin:** guard sidecar spawn when handle still set ([e842703](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e8427031444704d4711f9229ca35ac915429c8f1))
* **plugin:** OpenAPI docs uses instance URL, Admin uses gateway URL ([db93dc3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/db93dc3e5d38703056bb34fb74bdd03444e01a87))
* **plugin:** robust cleanup in uninitializePlugin + stale instance warning ([#130](https://github.com/dcc-mcp/dcc-mcp-maya/issues/130)) ([d993e11](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d993e1126dafbf1b44224858137e1d782de2c507))
* **plugin:** stop sidecar on Restart MCP Server ([7bc41f2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/7bc41f2aa325935d6389486ecce41a8f39786ea2))
* **plugin:** suppress commandPort security warning at startup ([#148](https://github.com/dcc-mcp/dcc-mcp-maya/issues/148)) ([14375aa](https://github.com/dcc-mcp/dcc-mcp-maya/commit/14375aad9dd462d56779e0610815b387b710f022))
* **plugin:** unify sidecar + in-process FileRegistry directory (split-brain gateway election) ([2a916eb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2a916eba67a231566f3b231c80024dc0483b5eeb))
* **plugin:** use gateway URL for OpenAPI docs and Admin panel ([16b1f21](https://github.com/dcc-mcp/dcc-mcp-maya/commit/16b1f21f2090cdc1fd6ec79dd345388cb4ce99aa))
* **plugin:** use maya.api.OpenMaya (API 2.0) to resolve MFnPlugin AttributeError ([4653cd3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4653cd3c7e776ba0d6d4782ab4fe13e4786bcd4e))
* prepare standalone skill metadata overrides ([bbb2144](https://github.com/dcc-mcp/dcc-mcp-maya/commit/bbb21442675873a389bb8a90a0c5b9a1a2d73f0e))
* prune Maya log files on startup ([#207](https://github.com/dcc-mcp/dcc-mcp-maya/issues/207)) ([d8d621b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d8d621b36a64b7cc72b0902ac88bb1d373c5fa60))
* **pyexec:** auto-correct DCC_MCP_PYTHON_EXECUTABLE when set to a GUI binary ([#129](https://github.com/dcc-mcp/dcc-mcp-maya/issues/129)) ([ae1c74f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ae1c74f9625cb92ff98c14ce0e262e0217442b18))
* quiet maya ci metadata warnings ([7ee7b66](https://github.com/dcc-mcp/dcc-mcp-maya/commit/7ee7b663847dc64aa4a3e317e5c08eb549c81303))
* re-assert gateway_port on _config after __init__ in test helper ([6f0707c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6f0707c64b2982c6ed74e22242c38ef2841fd296))
* **release:** add workflow_dispatch input for manual build-mod; fix Python 3.14-&gt;3.12 ([69c10d1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/69c10d1befc4b79caf0d868e9331cf43ed7de1f8))
* **release:** scrub internal ids from changelog ([d7896b4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d7896b4cfe13e38b5e52aac0ab15e890c8fb14b9))
* **release:** scrub internal PIP-* references from CHANGELOG ([6e6144e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6e6144e5211feed187ea49821e8a40ec60587053))
* **release:** scrub internal PIP-* references from CHANGELOG ([eaaadbb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/eaaadbb23c24be7d19de5b101115700a7dd98b7b))
* **release:** scrub internal PIP-* references from CHANGELOG ([#344](https://github.com/dcc-mcp/dcc-mcp-maya/issues/344)) ([6e6144e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6e6144e5211feed187ea49821e8a40ec60587053))
* **release:** use inputs.tag_name as fallback for version/tag in manual workflow dispatch ([60cea92](https://github.com/dcc-mcp/dcc-mcp-maya/commit/60cea920710d50dfd5f0d7fae9e848ebede842a3))
* **release:** use PERSONAL_ACCESS_TOKEN for release-please PR creation ([#16](https://github.com/dcc-mcp/dcc-mcp-maya/issues/16)) ([ed795a8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ed795a8608539111e69c1a0d5c7959eddef8598a))
* Remove unused imports and blank line whitespace ([4b7e6ef](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4b7e6eff83322fff3cf1ad98b543137e7e3688f1))
* **render:** capture_viewport falls back to off-screen render ([#152](https://github.com/dcc-mcp/dcc-mcp-maya/issues/152)) ([a7191c1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a7191c1323f8d9ca5983842b554f69e4266c4ccd))
* require core 0.17.23 safe tool names ([13f3cf8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/13f3cf8d83dd7b4e19f379c5431d01a3967e1ee8))
* resolve CI failures and clean up repo ([eb68c2d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/eb68c2da7fce5ca879cbe5daa6bae4ea807083e0))
* resolve ci failures for core 0.17.6 ([0b1e34f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0b1e34fd23b094b4123d397b53742955a5c38891))
* resolve F401 lint errors in __init__.py and _skill_loader.py ([13fcbf8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/13fcbf8aa44a620f4649bf8966cf1c7987ea338e))
* restore standalone skill affinity overrides ([d58fd09](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d58fd09dc213fce87e5ffd5b6a363ed8f12a6103))
* **safe-session:** remove cmds.* dialog monkey-patch (crashes Maya on file new / Arnold) ([3b88ee7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3b88ee77be0ab2dccf34175110e0b2ab2daa3004))
* **scripting:** cooperative defer cancellation + native stdout capture ([#151](https://github.com/dcc-mcp/dcc-mcp-maya/issues/151), [#153](https://github.com/dcc-mcp/dcc-mcp-maya/issues/153)) ([fb04a8f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fb04a8f44e3aa9d995ff62b5bc00579a75f6e492))
* **scripting:** wire minimal skill handlers after load ([cf94be7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cf94be7a0a0db1cb888eb543e96caff02ddb5f99))
* serialize mayapy standalone dispatch ([1ebabec](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1ebabec7f51bead3d9814a978a5875f46e07491b))
* serialize standalone maya dispatch globally ([8dd10cd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8dd10cd1b5022f26bb038e8f70eb53b59e65870d))
* **server:** clear job_storage_path when empty string disables persistence ([178df6c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/178df6cce8370ab7436dea1c463e062392cf29d7))
* **server:** correctly call main(**params) in in-process executor ([#108](https://github.com/dcc-mcp/dcc-mcp-maya/issues/108)) ([6f50992](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6f5099211708c57db2e0b30a66f1eccd5e432be1))
* **server:** pass DccServerOptions with options= keyword ([6f6f3a9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6f6f3a9930087d911036268342c3acb5fce871e2))
* **server:** restore module-level _server_instance for plugin compatibility ([3a618dd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3a618dd58d133f111291a8eabe6f3e250f459b52))
* **server:** use core hotreload API in start_server register_builtins=True branch ([8784a59](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8784a59020a4aa95a4467cc543ad894095a9c2dc))
* **server:** wire in-process executor on dispatcher attach ([#142](https://github.com/dcc-mcp/dcc-mcp-maya/issues/142)) ([597793f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/597793f0304950ac81884976785d5a98ee815d47))
* **server:** wire in-process executor on dispatcher attach ([#142](https://github.com/dcc-mcp/dcc-mcp-maya/issues/142)) ([d66f1b4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d66f1b49e15afffd363abe54b19137b359458583))
* set non-core tool groups to default_active: false for progressive exposure ([82d1c0f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/82d1c0f4c094b3ee5460b21a86d43986cfe68180))
* **sidecar:** route qtserver dispatch through execute_in_process so affinity is respected ([9856983](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9856983a5a1ddc41146fe886afabfaf6e4260aa7))
* simplify maya affinity manifests ([5b7c78f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5b7c78f7043170de1f15c416a2f9aa6ce7dce17f))
* **skills:** deduplicate bundled skill ownership ([#232](https://github.com/dcc-mcp/dcc-mcp-maya/issues/232)) ([dcb4cda](https://github.com/dcc-mcp/dcc-mcp-maya/commit/dcb4cda7e5fa9b3d9fbc8bbdae03d00b9031bee9))
* **skills:** normalize execute_python/execute_mel params + capture stdout ([#150](https://github.com/dcc-mcp/dcc-mcp-maya/issues/150), [#151](https://github.com/dcc-mcp/dcc-mcp-maya/issues/151), [#153](https://github.com/dcc-mcp/dcc-mcp-maya/issues/153)) ([4c0eb7e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4c0eb7e00717e0b3074305ceb11cafb4f1fd62f8))
* Skip get_capabilities tests until method is implemented ([fb4e626](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fb4e6264f3a97a00157d038b902df4434ae9b1dc))
* Skip test_skills_round44 when DccCapabilities unavailable ([c743c6c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c743c6cedacc23d93e5a81c563a80fcc88573cb1))
* skip unsafe mayapy shutdown hook ([40a8a56](https://github.com/dcc-mcp/dcc-mcp-maya/commit/40a8a56745e24698082af37d00bdfd9ee33b163f))
* stabilize ci with core 0.17.6 ([da1a7b6](https://github.com/dcc-mcp/dcc-mcp-maya/commit/da1a7b68a6bd837267925e8f1a94ad98381f7c12))
* stabilize dispatcher CI coverage ([cb76377](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cb763774386df978d379db0856f9213c363ed7e6))
* stabilize Maya CI against dcc-mcp-core 0.15.9 ([9a5b575](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9a5b57564d6ccb6c9fd3adcd02a6a6f4c600cff9))
* stabilize Maya MCP execution and discovery ([2e95e37](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2e95e372539f2e7d54b5ef749ad167b5cb9d62f7))
* stabilize Maya standalone E2E on core 0.15.9 ([9459c6e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9459c6e8e617538ae5300094ef855c7b0b798cb0))
* stabilize mayapy ci execution ([6cb4c79](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6cb4c79cbc94dd0ebcfaeafbe1b5ef476302d425))
* support core dispatch in standalone maya ([59e5d69](https://github.com/dcc-mcp/dcc-mcp-maya/commit/59e5d69bb4d65bd3b77ff3e5d4c4d0f0232eb3a8))
* suppress Maya crash reporter when opted in ([e91cbb4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e91cbb47d480d597d7b6385124f3beec8483c3d2))
* surface maya recovery dialogs ([0c38ee6](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0c38ee688386ea7372c5520b5e3bf0a44f89fe31))
* sync release-please manifest to 0.5.0 after manual version bump ([18da4c1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/18da4c1f6c8b0e5950775be4de729f73478f44e4))
* sync release-please manifest to 0.5.0 after manual version bump ([00795ad](https://github.com/dcc-mcp/dcc-mcp-maya/commit/00795ad519a768fda22896ac8f5679ce70c360a2))
* **test:** force ImportError in test_with_maya_import_error via patch.dict ([05d0278](https://github.com/dcc-mcp/dcc-mcp-maya/commit/05d02785b69bb0c9fd7796ce8b330db39d7704b3))
* **tests:** fix Python 3.7 compat and lint in test_skills_round45 ([e88d0f4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e88d0f4a5ae87d842b77b3dbc3cd71095c780b41))
* **tests:** make search_skills mock assertions Python 3.7 compatible ([d197ece](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d197ecede363906a3aa01c4e7e7efaf2029a3688))
* **tests:** relax maya-scene tool assertion for progressive loading ([#71](https://github.com/dcc-mcp/dcc-mcp-maya/issues/71)) ([d044ee8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d044ee8a8eb61a3556fcce066a4dc869a1695eca))
* **tests:** relax tool assertions for progressive skill loading ([#77](https://github.com/dcc-mcp/dcc-mcp-maya/issues/77)) ([0e773ef](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0e773ef5ef5ff444d105f4a8235ca086bdcd34be))
* **test:** stop overwriting _config with polluted mock in gateway_url tests ([1062f30](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1062f30fe208ee9aa1dbf141bee36cae7a9883d7))
* **tests:** update E2E assertions for bare tool names (dcc-mcp-core 0.14.1+) ([ea5ff30](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ea5ff30a089df50acf406bbd30adc863809fdbb3))
* **tests:** use tuple indexing for mock.call kwargs on Python 3.7 ([4152a20](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4152a204e5ccd3a103385603dfb76e6eca70de3a))
* **test:** update e2e test for progressive skill/group loading ([17f41c8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/17f41c816e4e9bd3aa6a7809e744696950884ef6))
* **test:** update E2E tool name assertions for core 0.13+ naming convention ([dbf54fb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/dbf54fb93b508c333649a3aebb994208f4a84e9b))
* **test:** update test_skills_round34 for ToolAnnotations/SkillGroup SKILL.md format ([04be232](https://github.com/dcc-mcp/dcc-mcp-maya/commit/04be2320bf1f9dc0bddd6e292ab8ceb0479b7423))
* **test:** update tool name assertions for core 0.13+ naming convention ([e4ed560](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e4ed560bb92752f5c5ff64df7ed2805cb9ca7eb0))
* **test:** use correct param name for activate_tool_group ([18c8ddb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/18c8ddb89dc28dd69b07851df131502bfbfad049))
* update justfile to use create_skill_server (renamed in core 0.13+) ([#74](https://github.com/dcc-mcp/dcc-mcp-maya/issues/74)) ([13eb584](https://github.com/dcc-mcp/dcc-mcp-maya/commit/13eb584159f21f168445e4c27b859cee7b59824c))
* update skill schema fields and render survival coverage ([d3ff9a3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d3ff9a3f1fdd5e03699234d71dbf54062d3ed1e5))
* Upgrade upload-artifact to v4 ([43dc989](https://github.com/dcc-mcp/dcc-mcp-maya/commit/43dc98939397321423462c56dec232fc03c3d498))
* use core 0.17.31 skill object api ([511d121](https://github.com/dcc-mcp/dcc-mcp-maya/commit/511d121d5f824ecf19eae04e24558e1e2ce8edcf))
* use core skill load transforms ([61d2cd0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/61d2cd063a6cce823e3b3ecdba7eca490452bda8))
* use core skill object loading for standalone affinity ([fec06db](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fec06dbfbe025cc6fce77362231484a0f6b06300))
* **version-probe:** avoid cmds.about off main thread ([a15839f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a15839f40b8a96537f7313daeadd08a70fe09866))


### Performance Improvements

* **maya-scene:** reduce get_scene_info polling cost ([699738b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/699738b272e2357442f71a124b2139366a9db837))


### Code Refactoring

* align Maya adapter with core contracts ([56e520c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/56e520cbf7d3a82ab3ddb6200cd5c30d1ac8eeac))
* align with dcc-mcp-core 0.13 API ([11b2e54](https://github.com/dcc-mcp/dcc-mcp-maya/commit/11b2e54e641dc45242cffb5ac3afb051419862d8))
* **api:** fix Python 3.7 type annotations; refactor 14 skill scripts to use validate_node_exists/batch_validate_nodes; add test_skills_round26 (61 tests) ([f566c19](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f566c19d1945101bcc32d7144d001ac186fb5ec2))
* **api:** replace hand-written objExists guards with validate_node_exists/batch_validate_nodes in maya-attributes, maya-scene, maya-uv-ops, maya-constraints, maya-materials (34 files, 36 objExists removed); add test_skills_round27 (42 tests) ([6eacdee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6eacdeee65a0ee8012ce3d0230206d833e948805))
* **dispatcher:** adopt core HostUiDispatcherBase for Maya UI thread ([b7e4aa5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b7e4aa5e75a56b8f7578866851f1fa749489e998))
* **dispatcher:** split dispatcher.py into a dispatcher/ directory module ([#131](https://github.com/dcc-mcp/dcc-mcp-maya/issues/131)) ([a2d6c7c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a2d6c7c398011b36f30f7e401b07b60b71c57540))
* narrow typed output exception handling ([6ffdd21](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6ffdd21065a120f27409f36df0558a5a628350b9))
* **packaging:** generate .mod file at install time from module-info.json ([333a665](https://github.com/dcc-mcp/dcc-mcp-maya/commit/333a665297ec61d00530ef29f24d3ad57d828738))
* **packaging:** rewrite install scripts and add portable/pipeline ZIP variants ([c01cda5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c01cda55444ebd59cdcf17bb5e97e9e70b310ab9))
* **plugin:** add maya_useNewAPI(); simplify to direct API 2.0 import ([30204b8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/30204b8b42b650dc2019e847448be3ed170fe280))
* reduce bundled skills from 64 to 12 core pipeline skills ([2c57f0d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2c57f0d212140f6fff23a228d6fd1660e4308763))
* remove legacy gateway toggles and align scripting surface ([4933a04](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4933a041d5e3b208fd402d2200c9eac9285f5f69))
* **safe-session:** remove _safe_session module entirely ([c9bfb5c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c9bfb5c41c53e880e0b3c8ee8f26a173eb6d4a41))
* **server:** migrate to create_skill_manager API + remove dead executor code ([#23](https://github.com/dcc-mcp/dcc-mcp-maya/issues/23)) ([f0e14da](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f0e14da94d021b5fc0ebb110bf9405a39bd07c4f))
* **server:** split MayaMcpServer per SRP into env / executor / loader / probe / transport modules ([#133](https://github.com/dcc-mcp/dcc-mcp-maya/issues/133)) ([58043dc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/58043dc8a4223e08f9fbc35baf02afe0ace26a11))
* **skills:** bulk migrate 136 scripts from cmds.objExists to validate_node_exists; add test_skills_round29 (25 tests) ([c0a4bab](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c0a4babd00bee1ca115b9353aa9c94ce6a709f95))
* **skills:** migrate 18 cmds.objExists guards to validate_node_exists; add test_skills_round31 (70 tests); fix ruff E741 in test_round30 ([0ca9756](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0ca9756a3a5644549dbc4e0067c47e93e55fe539))
* **skills:** migrate 26 list-comp cmds.objExists to batch_validate_nodes; add test_skills_round32 (76 tests) ([951c3bf](https://github.com/dcc-mcp/dcc-mcp-maya/commit/951c3bfdde3bacb628aaaafa114fc512e8c29066))
* **skills:** migrate 44 cmds.objExists guards to validate_node_exists/batch_validate_nodes; add test_skills_round30 (36 tests) ([0b665cd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0b665cdd265ff05fdf0ec83c8689b2634320ab6f))
* **skills:** migrate all 369 skill scripts to dcc_mcp_maya.api ([c4a4552](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c4a4552dd1d55c4a85d9616064b0f90001eaeeb3))
* **skills:** migrate all skills to sibling-file pattern (dcc-mcp-core [#356](https://github.com/dcc-mcp/dcc-mcp-maya/issues/356)) ([#90](https://github.com/dcc-mcp/dcc-mcp-maya/issues/90)) ([2598538](https://github.com/dcc-mcp/dcc-mcp-maya/commit/259853848cfb71aa17261aa01e83b43dfabef6c2))
* **skills:** migrate maya-mash, maya-selection, maya-xgen 15 scripts to skill_entry style; update test_skills_round13 for new API; add test_skills_round28 (49 tests) ([d494184](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d494184e7591622612e0a8d6d569f4526c5049bb))
* split Maya registration into phases ([#208](https://github.com/dcc-mcp/dcc-mcp-maya/issues/208)) ([ac686c0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ac686c09783b3d5066d0946efba60c410f50bf94))
* split standalone e2e scenarios ([fda8c59](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fda8c59495c6428985c1f3fbf0e34237f81b825a))
* **test:** split progressive-loading test into two focused tests ([8483640](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8483640da4d1382c01db2c8c872ac8d736bd3a20))
* use core sidecar dispatchers ([b11a1cc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b11a1ccc79dbfacb9a8cad337fb4c5b5bc5ac7b5))
* use DccServerBase from dcc-mcp-core ([#54](https://github.com/dcc-mcp/dcc-mcp-maya/issues/54)) ([906779d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/906779d84d931755dd7838e236d8f2348e3df6b1))


### Documentation

* add AI-friendly documentation and fix VitePress navigation ([a3c7ac0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a3c7ac0701ee6bbd0097567e1a960563dca43a6c))
* add local docs link check ([0171503](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0171503fd08f667d1278a01956bb4859904f1c54))
* add README status badges ([4deb7b9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4deb7b90aa8e08bae7798f6e1ce5ce1f3ac6c1d9))
* add standalone mayapy guide ([04bbeee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/04bbeee27e04470bc40edf0b702b1d3eb4c1b79c))
* **advanced:** document defer=True long-running script workflow ([#153](https://github.com/dcc-mcp/dcc-mcp-maya/issues/153)) ([927471c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/927471c0819fbe0d866fb8b24d37fc34f70a390e))
* **agents:** link upstream dcc-mcp-core llms.txt as authoritative API reference ([#134](https://github.com/dcc-mcp/dcc-mcp-maya/issues/134)) ([6f285ee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6f285eebc32c3f13bdace24eaf638b3d2b4297a3))
* clarify sidecar as default runtime ([1570be2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1570be27b38c853b324f5dd1022eae8cd468906b))
* clean agent entry docs ([5baf5ea](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5baf5ea2fbb9d7fb4d3dcbe0b555dbcf04bad014))
* document bundled skills, IPC diagnostics, and include_bundled param ([ce01865](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ce018656d5a5950f7e88c1af02a655619bf7138c))
* document rez skill paths ([d28ef58](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d28ef58e32753e3a8104653ce268ea70d36647fc))
* **env:** document DCC_MCP_MAYA_EXCLUDE_STUBS_FROM_TOOLS_LIST ([#238](https://github.com/dcc-mcp/dcc-mcp-maya/issues/238)) ([48af9ea](https://github.com/dcc-mcp/dcc-mcp-maya/commit/48af9ea904b60e082bf0aeb04a8639c32f2ae665))
* fix core dependency version inconsistency ([633a9be](https://github.com/dcc-mcp/dcc-mcp-maya/commit/633a9be7413bc83c6aa993698ebee96a79d7cd84))
* fix core dependency version inconsistency in llms.txt and llms-full.txt ([9f39a09](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9f39a0978dca92760bb7b090544b0ab6c8135c46))
* fix tool/skill count errors and add README_zh.md ([6bcca3f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6bcca3f15a407647cb33b32d2d5cc08652da570a))
* fix tool/skill count errors and add README_zh.md ([33c609c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/33c609cf7294a86299b293243ed15e23d737e645))
* fix VitePress AGENTS links ([09e3021](https://github.com/dcc-mcp/dcc-mcp-maya/commit/09e3021801e0ab10b0b939fd6d6d9650162c3711))
* improve Maya install guide ([75cd78a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/75cd78ad284ddb3d1277101efb8cb420e3d5f13a))
* **maya-scripting:** add Maya 2022 version-safe compatibility recipes ([87b5142](https://github.com/dcc-mcp/dcc-mcp-maya/commit/87b51423512bac9d33bcb26595144b4f6a779bae))
* **maya:** P0-P2 token path, FBX contract, bulk workflow ([be1ca96](https://github.com/dcc-mcp/dcc-mcp-maya/commit/be1ca96d4105c1b6951bc00403a1ccb4afde05f0))
* mention agent setup in quick start ([b468fee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b468fee25494f90d5f7ce67e01ab5bcf3de82e85))
* mirror testing strategy in zh ([20578d5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/20578d5b0c2caeca7b844b5c98dc7b4f87105bc2))
* multi-Maya-instance deployment on a single workstation ([#88](https://github.com/dcc-mcp/dcc-mcp-maya/issues/88)) ([#92](https://github.com/dcc-mcp/dcc-mcp-maya/issues/92)) ([297aa02](https://github.com/dcc-mcp/dcc-mcp-maya/commit/297aa029df57a1ce05ebb8356df1a2aa720f385d))
* point AGENTS to upstream VRS gateway replay traces ([b1c5bba](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b1c5bba6e5712b8129f60809e5a639f2730b5892))
* point AGENTS to upstream VRS gateway replay traces ([944cd70](https://github.com/dcc-mcp/dcc-mcp-maya/commit/944cd701e8143775ddc5d226483e9dc7b15d9888))
* refresh readme architecture ([a3f46ba](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a3f46ba631b5a3d334a0117dff67a7b1c68f3116))
* remove stale skill_executor references; fix plugin path in AGENTS ([48ef104](https://github.com/dcc-mcp/dcc-mcp-maya/commit/48ef10462e54a07d4e9dc70da167c44f280464e5))
* **skills:** warn about rigidBody dynamics crashes in execute_python ([8e3ebf1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8e3ebf1937940722e749a4643c3307992100c8d5))
* update architecture documentation ([d243669](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d243669a11f8677e622ddca306873327d9927852))
* update docs site with adapter/scene/snapshot API pages and additional guides ([c8d58f6](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c8d58f68dd8697dc0f9a9524877088d3ec112a61))
* update skill count from 64 to 12 packages (73 scripts) ([8896a25](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8896a25edd60e80c6d598a951ca74244b88de710))
* update skill count from 64 to 12 packages (73 scripts) ([#141](https://github.com/dcc-mcp/dcc-mcp-maya/issues/141)) ([0b4c749](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0b4c749e8a1a00066dd9d713c509d2171ed70f69))
* update version to 0.2.20 and add Rust-backed dispatcher documentation ([f7416fc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f7416fcae2444ec7b6a581bd1a07b3a5b1851954))
* update version to 0.2.20 and add Rust-backed dispatcher documentation ([fcd2303](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fcd23036cdfad7d260cce4d4311772335d714d45))
* use github links for agent setup ([54d4f13](https://github.com/dcc-mcp/dcc-mcp-maya/commit/54d4f13a676261f6791875088927fbc524d5779e))

## [0.7.2](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.7.1...v0.7.2) (2026-06-07)


### Features

* **schema:** add input_schema to maya-rigging, maya-scene, maya-render tools.yaml ([319e953](https://github.com/dcc-mcp/dcc-mcp-maya/commit/319e9536d0cda242fcc4576a0c3578d74142c5e3))

## [0.7.1](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.7.0...v0.7.1) (2026-06-07)


### Bug Fixes

* **release:** scrub internal PIP-* references from CHANGELOG ([6e6144e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6e6144e5211feed187ea49821e8a40ec60587053))
* **release:** scrub internal PIP-* references from CHANGELOG ([eaaadbb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/eaaadbb23c24be7d19de5b101115700a7dd98b7b))
* **release:** scrub internal PIP-* references from CHANGELOG ([#344](https://github.com/dcc-mcp/dcc-mcp-maya/issues/344)) ([6e6144e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6e6144e5211feed187ea49821e8a40ec60587053))

## [0.7.0](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.6.0...v0.7.0) (2026-06-06)


### ⚠ BREAKING CHANGES

* Removes dcc-mcp-ipc and fastmcp dependencies. The MCP server now runs directly inside Maya using dcc-mcp-core's McpHttpServer (MCP 2025-03-26 Streamable HTTP spec).

### Features

* add agent setup skill ([8fca6e1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8fca6e1b75e26b355d30982c9c6c6170575f9916))
* add defaults block to all skill tools.yaml files ([3184be5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3184be545b5acfa7ae433e0b2482efe0174e4fa3))
* add maya dev artifacts and node refs ([58662fe](https://github.com/dcc-mcp/dcc-mcp-maya/commit/58662fe6e2cebb1d0ef05e6caf5c638cfb58cf6d))
* add maya dev assistant skill ([b6db806](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b6db806de0ab0b09f29fe1b81152afffd97643f4))
* add maya-link/maya-unlink/maya-dev recipes for local development ([c043af9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c043af9c61461b1a01313fa83c95c7decacacbd2))
* add minimal-mode default tool surface with progressive loading ([#80](https://github.com/dcc-mcp/dcc-mcp-maya/issues/80)) ([a4b8034](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a4b8034bc452184d1d62d71b8a4a0bbd172602a1))
* add skill discovery API, search-hint fields, and test rounds 35-40 ([ec04b4a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ec04b4a290ac001c266d5dcc95aca3174265521a))
* add SKILL.md lint checker, fix merge conflicts, add pyyaml dev dep ([26c20ba](https://github.com/dcc-mcp/dcc-mcp-maya/commit/26c20bad4c491625bd894f035e581b24a261c6d6))
* adopt core host dispatcher for Maya skills ([#177](https://github.com/dcc-mcp/dcc-mcp-maya/issues/177)) ([c826faa](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c826faa1ca3ddbff2f0e6fb4f4b08fa796a5047e)), closes [#136](https://github.com/dcc-mcp/dcc-mcp-maya/issues/136) [#173](https://github.com/dcc-mcp/dcc-mcp-maya/issues/173) [#176](https://github.com/dcc-mcp/dcc-mcp-maya/issues/176)
* **api:** add batch_validate_nodes, require_any_param, get_param_list helpers; refactor skinning-utils to use validate_node_exists ([5510a1b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5510a1b46a12c82e29ad6769f9ff30cbc24243da))
* **api:** add dcc_mcp_maya.api — unified skill authoring helpers ([24ff160](https://github.com/dcc-mcp/dcc-mcp-maya/commit/24ff1602920405f3a119e6c7318a4c7c6398f514))
* **api:** add ensure_valid_name, build_context_dict, cross-DCC model helpers; feat(test): add conftest load_and_call helpers + test_skills_round10 (90 tests) ([ff6e8e2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ff6e8e2e2b1f286b5f8395833be10d41f50f1db1))
* **api:** add require_param, validate_node_exists, validate_node_type helpers; add prompt= to all 172 skill scripts ([eb5387f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/eb5387f2839ae411553fd3bb5d41e6ed28cbcb0d))
* **api:** emit maya_warning on Arnold fallback in create_hdri_dome and create_render_pass; add test_skills_round42 (27 tests) ([6ac6ed4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6ac6ed41dfbdf71eadfaedba47a49f27e3303544))
* **api:** emit maya_warning on Arnold fallback in load_hdri; achieve 100% coverage (test_skills_round41) ([45c4f2e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/45c4f2e980c657379101aed643f4564741bc1348))
* **capabilities:** add DccCapabilities module, server.get_capabilities(), get_frame_range skill; fix test_round41 port conflict; add test_skills_round44 (47 tests) ([7081b96](https://github.com/dcc-mcp/dcc-mcp-maya/commit/7081b96c5b53fe1a364a6b7861eb68dac5bcdad8))
* **capability:** publish unloaded skills in capability manifest ([#178](https://github.com/dcc-mcp/dcc-mcp-maya/issues/178)) ([2b66124](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2b661243ad9870069e0abae0de78a7c931b040cc)), closes [#174](https://github.com/dcc-mcp/dcc-mcp-maya/issues/174)
* **ci:** add Maya .mod module distribution with offline packaging ([ecdf1b5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ecdf1b5218855238fdf3820c2cb5cbbfa1921efa))
* **core-0.14.22:** wire tool_exposure + cursor-safe names, typed output helper ([#172](https://github.com/dcc-mcp/dcc-mcp-maya/issues/172)) ([bf1f617](https://github.com/dcc-mcp/dcc-mcp-maya/commit/bf1f61769fead1c64a1c1af05d149e1b514dea31))
* **dispatcher:** add MayaUiDispatcher + MayaUiPump + MayaStandaloneDispatcher ([2d1c869](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2d1c8695f780cd3f64c5058707e2e54768f0f961)), closes [#66](https://github.com/dcc-mcp/dcc-mcp-maya/issues/66)
* **dispatcher:** add submit_async_callable + gateway integration tests ([#85](https://github.com/dcc-mcp/dcc-mcp-maya/issues/85) [#86](https://github.com/dcc-mcp/dcc-mcp-maya/issues/86) [#88](https://github.com/dcc-mcp/dcc-mcp-maya/issues/88)) ([62cb6dc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/62cb6dc0a65f5e9515ab04b341a241b6c7d3a267))
* **dispatcher:** cooperative cancellation + pump overrun stats ([#85](https://github.com/dcc-mcp/dcc-mcp-maya/issues/85)) ([0be12e1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0be12e1e8bc0fe9bb9623633d24ae101ce37764c))
* **docker:** Add Docker-based multi-version Maya testing support ([39a757b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/39a757bccc7b253d66578ba3d7f7c66ea6cf160e))
* **execute_python:** auto-marshal user code onto Maya's main thread ([e741a3c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e741a3c5678553263136583c2696218bba93e3dc))
* **execute_python:** single-writer queue for concurrent main-thread marshalling ([edcbd49](https://github.com/dcc-mcp/dcc-mcp-maya/commit/edcbd497a24a15f5e18d3553fce22a6d908c94ef))
* **executor:** universal main-thread safety net + affinity field enforcement ([06f6a92](https://github.com/dcc-mcp/dcc-mcp-maya/commit/06f6a923ac06f28ba1f653e960e8c443602ea63a))
* expand maya atomic skills ([85a17fd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/85a17fda370044e18b0439b92eb7bc44b0952747))
* finalize maya-dev tooling ([aaba1f2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/aaba1f2c88fab6de080108430a61565877a0a230))
* **gateway:** compact capability manifest + context snapshot ([#163](https://github.com/dcc-mcp/dcc-mcp-maya/issues/163), [#164](https://github.com/dcc-mcp/dcc-mcp-maya/issues/164), [#165](https://github.com/dcc-mcp/dcc-mcp-maya/issues/165)) ([#166](https://github.com/dcc-mcp/dcc-mcp-maya/issues/166)) ([a04158f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a04158ffff8902c98763f113d4080944fea19437))
* **hotreload:** automatic skill hot-reload without server restart ([39adb42](https://github.com/dcc-mcp/dcc-mcp-maya/commit/39adb4287cc64698c5fde7a4d6b4b9546d1bd9b7))
* label standalone gateway sidecars ([3b1d03e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3b1d03e3b190eb6281bc7c5a92a439fc3573e3f1))
* **maya-render:** add background render_frame tool ([0e47b08](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0e47b0871129d79779a362fa57b0986fe7a45a7a))
* **maya-render:** add debug capture workflows ([91a0a85](https://github.com/dcc-mcp/dcc-mcp-maya/commit/91a0a85cf6050217c4e86bb622f7328d8e28f01d))
* **maya-render:** promote debug capture workflows ([670468a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/670468ae114ced5919f996c1afd58b61f3c46cd6))
* **maya:** add agent compatibility helpers ([4b2dc16](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4b2dc16600c00319e0315bcf26c8053b070e852d))
* migrate to release-please for automated versioning and PyPI publish ([#13](https://github.com/dcc-mcp/dcc-mcp-maya/issues/13)) ([b40acb1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b40acb1af1a1425df0865ce6e746a8899f242001))
* normalize maya node contexts ([1cd033b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1cd033b49d1724436b23d2f80e467b2bd94899de))
* **plugin:** default gateway mode + non-blocking restart + startup banner ([978069b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/978069b42a8caf7dad2a8a30b2052ddf8d69032a))
* **plugin:** replace MCP menu items with OpenAPI docs and Admin panel links ([86c6649](https://github.com/dcc-mcp/dcc-mcp-maya/commit/86c6649ead2edbaf12cb72160c3f497702b5c6d4))
* **project:** wire dcc-mcp-core register_project_tools into MayaMcpServer ([#576](https://github.com/dcc-mcp/dcc-mcp-maya/issues/576)) ([#169](https://github.com/dcc-mcp/dcc-mcp-maya/issues/169)) ([419bfa1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/419bfa109d1200188ea8ccd581d37bba334324fb))
* publish maya-dev run check events ([4c011d8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4c011d8e033ba40901c916797c97cb06aeda3c1a))
* **queue:** wedge detection + drain_pending + io action=drain (auto-unwedge) ([aebb08b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/aebb08b72ea09faf057f25fed389a11053c88987))
* **readiness:** wire three-state ReadinessProbe into MayaMcpServer ([#184](https://github.com/dcc-mcp/dcc-mcp-maya/issues/184)) ([#188](https://github.com/dcc-mcp/dcc-mcp-maya/issues/188)) ([932d8ee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/932d8ee7a26d43c56d74dd8717c09e6ab9acb0cf))
* refactor to new architecture — McpHttpServer embedded in Maya ([#8](https://github.com/dcc-mcp/dcc-mcp-maya/issues/8)) ([dca6180](https://github.com/dcc-mcp/dcc-mcp-maya/commit/dca618054d8dc2a841ea949bbbb75ebf36cb6286))
* **regression:** add strict skill-only Maya performance regression suite ([b8db771](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b8db771d719c277e6d39cf0d24dcd803bc788646))

* **resources:** wire Maya scene + producers into core 0.15.0 ResourceRegistry ([#187](https://github.com/dcc-mcp/dcc-mcp-maya/issues/187)) ([#190](https://github.com/dcc-mcp/dcc-mcp-maya/issues/190)) ([8feca51](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8feca51158dda7c30ed499ceb1e30aa810583541))
* **scripting:** spill long inline execute_python to host temp file ([0cf1b59](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0cf1b5997114d6aa514e5d609f268e7465e5cc78))
* **server:** add gateway support + rename plugin to fix namespace collision ([e4733ca](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e4733ca44f695e6b6069121a9cf3e7a73ded7ab9))
* **server:** add is_skill_loaded, get_skill_info to MayaMcpServer; add test_skills_round45 (48 tests) ([cb28026](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cb28026091db66c1105d7aab4654524c6bc41015))
* **server:** auto-include dcc-mcp-core bundled skills by default ([1318bc7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1318bc7968d8d52c6ceaf6b35f2b0902cc0dfb88))
* **server:** DCC_MCP_MAYA_STRICT_SKILL_SCAN + stale-aware discovery ([#144](https://github.com/dcc-mcp/dcc-mcp-maya/issues/144)) ([4eff2ee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4eff2ee8a5d9878028f37d7f36536c529570b3b3))
* **server:** DCC_MCP_MAYA_STRICT_SKILL_SCAN + stale-aware discovery ([#144](https://github.com/dcc-mcp/dcc-mcp-maya/issues/144)) ([c6e513a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c6e513a4d48eec4265deca99ed4547d6f3269d99))
* **server:** drain attached MayaUiDispatcher on stop() ([#85](https://github.com/dcc-mcp/dcc-mcp-maya/issues/85), [#89](https://github.com/dcc-mcp/dcc-mcp-maya/issues/89)) ([664936f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/664936fd8755fed89416ed1503de2f643859619c))
* **server:** register diagnostic IPC handlers for dcc-diagnostics skill ([a17d038](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a17d038d609b28bb1eaa2ae73328ad97785d2f4e))
* **server:** wire Prometheus metrics, job persistence, and gateway routing ([#86](https://github.com/dcc-mcp/dcc-mcp-maya/issues/86), [#87](https://github.com/dcc-mcp/dcc-mcp-maya/issues/87), [#89](https://github.com/dcc-mcp/dcc-mcp-maya/issues/89)) ([a348d36](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a348d364fcd0a467c6a713e1c2fa757f704b9ac7))
* **server:** wire workflows + job recovery knobs ([#145](https://github.com/dcc-mcp/dcc-mcp-maya/issues/145)) ([355449c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/355449cc7e8f1f07f8151d0295df2b5c46df4b14))
* **server:** wire workflows + job recovery knobs ([#145](https://github.com/dcc-mcp/dcc-mcp-maya/issues/145)) ([f73e4f7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f73e4f7aaf63fefb0227af5d107536fc2b666421))
* **shutdown:** harden plugin for non-cooperative Maya exits ([#186](https://github.com/dcc-mcp/dcc-mcp-maya/issues/186)) ([#189](https://github.com/dcc-mcp/dcc-mcp-maya/issues/189)) ([148e931](https://github.com/dcc-mcp/dcc-mcp-maya/commit/148e93111c7260fa0e54184eb4a7793e35e198bc))
* **sidecar:** Maya-side wire-frame dispatcher — closes the sidecar → DCC loop (RFC [#998](https://github.com/dcc-mcp/dcc-mcp-maya/issues/998) Phase 2) ([#246](https://github.com/dcc-mcp/dcc-mcp-maya/issues/246)) ([4800635](https://github.com/dcc-mcp/dcc-mcp-maya/commit/480063561020da86ced163dfe0b99f9eaecc25a4))
* **sidecar:** opt-in dcc-mcp-server sidecar shim + Maya plug-in (RFC [#998](https://github.com/dcc-mcp/dcc-mcp-maya/issues/998)) ([#244](https://github.com/dcc-mcp/dcc-mcp-maya/issues/244)) ([375fac2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/375fac2a2483235a5ef39f20373367ae7447987e))
* **sidecar:** switch Maya wire to qtserver:// (RFC [#998](https://github.com/dcc-mcp/dcc-mcp-maya/issues/998) Addendum B item 2) ([b92f746](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b92f746ff57b40d730c0d5d513544004878fe70c))
* **sidecar:** use core launch lifecycle contract ([872b7ac](https://github.com/dcc-mcp/dcc-mcp-maya/commit/872b7acc5918c947df1f5b8d4f3282edcaf31ff3))
* Skills-first architecture — inline scripts, remove actions layer, SkillCatalog API ([e8a3aac](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e8a3aac8377dd30b18fe07f45a6259890d368811))
* **skills:** add defaults block to tools.yaml for DRY configuration ([9aae495](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9aae495516f3e5583772dbbcc735f25405eaa5ae))
* **skills:** add inputSchema to high-impact tools ([#149](https://github.com/dcc-mcp/dcc-mcp-maya/issues/149)) ([963cf6d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/963cf6dc313d5c810bac0b245fae5582963f2991))
* **skills:** add Maya introspect provider + OpenMaya per-version index ([#117](https://github.com/dcc-mcp/dcc-mcp-maya/issues/117), [#115](https://github.com/dcc-mcp/dcc-mcp-maya/issues/115)) ([c61ca52](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c61ca52822314c88106fda6d0acac60541216370))
* **skills:** add maya-annotation, maya-audio, maya-cache, maya-color-grading, maya-constraints-advanced skills ([766a058](https://github.com/dcc-mcp/dcc-mcp-maya/commit/766a058aac8472e2cb5d2def0379ab22dcf8f1f4))
* **skills:** add maya-blend-shape-utils, maya-xform-utils, maya-spline-ik, maya-gpu-cache, maya-instancer skills ([9666097](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9666097a1021199bde7729aa236c1dce8f8d5efc))
* **skills:** add maya-expressions scripts, maya-mocap, maya-muscle, maya-scene-assembly, maya-proxy-mesh skills ([48102c5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/48102c534be06535b03876fd866d5e1a7f222614))
* **skills:** add maya-fluid, maya-ocean, maya-cloth-sim, maya-grooming, maya-export-preset skills ([25971e2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/25971e201ffc5d08901b83ee905c5064b93cf19e))
* **skills:** add maya-paint-effects, maya-hdri, maya-camera-sequence, maya-namespaces, maya-texture-bake skills ([4b5bbee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4b5bbee1294a1a46218fb592bbaca7bbb2794ddb))
* **skills:** add maya-scripting, maya-utility, maya-pipeline skills ([1da44ae](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1da44ae1f52dd1f14d9bb4b3406d808f1605f384))
* **skills:** add maya-shot-export, maya-material-library, maya-toon, maya-nparticles, maya-render-farm skills ([5e8920a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5e8920a5e2a8a465faebe5ad3a789571d687550e))
* **skills:** add maya-skinning-utils, maya-rig-utils, maya-render-passes, maya-pose-library, maya-light-rig skills ([afb86a8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/afb86a8fbf645b6cc081459217db15f0cf83e212))
* **skills:** add mtoa plugin availability guards to all 5 maya-arnold-aov scripts; add test_skills_round43 (28 tests) ([c2bc336](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c2bc336b069355accb749031b373ff1aacbba15a))
* **skills:** add ToolAnnotations and SkillGroup to all 64 skills ([e41a1a1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e41a1a175c72a3dff4959f25b6ab82ee2d8fa4bd))
* **skills:** annotate bundled tools.yaml with execution/affinity ([#84](https://github.com/dcc-mcp/dcc-mcp-maya/issues/84)) ([#91](https://github.com/dcc-mcp/dcc-mcp-maya/issues/91)) ([1b63b82](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1b63b82c42d4fd7f0c76fe41dcc563aa5a91123a))
* **skills:** elevate maya-scripting as primary fall-through entry (bitter-lesson) ([c2a5ac2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c2a5ac2e6f25cbe15d2057b819e259505a7dc454)), closes [#114](https://github.com/dcc-mcp/dcc-mcp-maya/issues/114)
* **skills:** implement layered skill architecture with explicit routing ([#100](https://github.com/dcc-mcp/dcc-mcp-maya/issues/100)) ([f24f4c7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f24f4c7e4bc8e4890f8f57e39efc85aeff36663e))
* **skills:** maya-render-farm honours cooperative cancellation ([#85](https://github.com/dcc-mcp/dcc-mcp-maya/issues/85)) ([6d0db98](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6d0db98889e907f46724f51acf581a4f43b09d26))
* **skills:** migrate all 369 skill scripts to dcc_mcp_core.skill API ([fb7a926](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fb7a92600190cf601935f58e0aa07e63a9f8b6e3))
* **skills:** restore 10 bundled skills for mayapy E2E coverage ([#180](https://github.com/dcc-mcp/dcc-mcp-maya/issues/180)) ([253280c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/253280cf46ddde9556e798e70add51fc480e02b1))
* **skills:** Skills SOP — 179+ Maya MCP actions, E2E coverage, multi-instance tests ([f211cbd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f211cbdbe0ada022866d766ead2fa465bd3a7b8d))
* wire maya sidecar remote gateway ([3c377d5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3c377d5ceac189f29338814a4d23b8b9e87695f5))


### Bug Fixes

* Add mayapy availability check and lint fixes for CI ([21089e9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/21089e9bb9d78dd0ceadf2c2704b4a8478e3300c))
* address maya-dev review feedback ([b5d540c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b5d540c730e3d32cd738b4800de40207496814f5))
* align maya CI with core 0.15.9 ([27707ac](https://github.com/dcc-mcp/dcc-mcp-maya/commit/27707ac067f0c5eab8be05ec2a9e079235170be8))
* align maya with core 0.17.9 ([82d8ff2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/82d8ff2141a87bdaed8b692525bd7d089cca6786))
* align MayaMcpServer with DccServerBase 0.15.9 ([783dacc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/783daccc6fa090f77f4c20a24e4e5ae30cf23f72))
* align scripting schema contract tests ([cd72d77](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cd72d779022e8c1c00f579900bf4d354f415a5b0))
* align with dcc-mcp-core 0.14.13 API (find_skills -&gt; search_skills) ([185e164](https://github.com/dcc-mcp/dcc-mcp-maya/commit/185e16412fed9c9b07c7bdde53a9853623ab2135))
* **annotation:** use hasattr check for standalone cmds.annotate detection ([9d6b89a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9d6b89a833d5eb61240df64d66ad108271178d7c))
* Apply ruff format to resolve formatting issues ([2d43a7e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2d43a7e5bcd658a3647d4da67f15aacbf7a9d445))
* auto-install GUI dispatcher for start_server ([744301b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/744301b826caa73a2205b877e6f6a96deb117f09))
* **ci:** apply ruff format to strict skill-only regression files ([a860f36](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a860f363113a80d5a665b3a8380b541bf2bfa73f))
* **ci:** exclude integration tests from standard CI run ([3eb3f20](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3eb3f200548976b94e4633600930e2ff013f9db2))
* **ci:** exclude packaging marker from default test run and fix lint issues ([e08012b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e08012b635849e96ea4cd76e5c74c64acde416a3))
* **ci:** fix e2e PYTHONPATH expansion and narrow test collection ([dec6763](https://github.com/dcc-mcp/dcc-mcp-maya/commit/dec6763fcb1c14d53263aa75db23d52909ec8340))
* **ci:** fix ruff I001 import order and annotator idempotency ([10b97bb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/10b97bb7bd393ea3c9f9c9c8661c026364eada38))
* **ci:** fix SSL certificate failure in assemble step on Maya 2022/2023 ([46fd348](https://github.com/dcc-mcp/dcc-mcp-maya/commit/46fd3482b60e591aa43d43000dfda1d4d2d76b78))
* **ci:** format diagnostics.py and fix test_start_server assertion ([a2e3c54](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a2e3c54b4a3fe9d6f3cee1c39dd3d68272fa4e99))
* **ci:** install pytest deps into mayapy before running e2e tests ([404df33](https://github.com/dcc-mcp/dcc-mcp-maya/commit/404df332ce5ad42bccfe7e663e16508dda595241))
* **ci:** isolate workflow_dispatch from push concurrency in release workflow ([#338](https://github.com/dcc-mcp/dcc-mcp-maya/issues/338)) ([40ab983](https://github.com/dcc-mcp/dcc-mcp-maya/commit/40ab983ed1bfd928e940a6eb3591908b7115cb53))
* **ci:** require Python 3.8+ for dcc-mcp-core 0.17.3 and stub _config in tests ([8fbb44c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8fbb44c8bf3cfa99a2f4452172898be9fa294451))
* **ci:** resolve lint errors, Python 3.7 compat, and missing ZH docs ([1c0b44e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1c0b44ee65f07376277588b70b7abaf4a37d77d4))
* **ci:** update e2e.yml for new assemble output paths ([9567833](https://github.com/dcc-mcp/dcc-mcp-maya/commit/956783310cd0c0c132a0b00783025e022f0ce7e5))
* **ci:** use ubuntu-22.04 for Python 3.7 (ubuntu-latest is 24.04, dropped 3.7) ([#12](https://github.com/dcc-mcp/dcc-mcp-maya/issues/12)) ([ccda505](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ccda505d4fb21a08260cbdc7e36a409fcd70e3b3))
* **deps:** bump dcc-mcp-core to 0.14.19 for three-tier gateway election ([#143](https://github.com/dcc-mcp/dcc-mcp-maya/issues/143)) ([3a78593](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3a78593bedbc31c72702919d4ae105603e43aee6))
* **deps:** bump dcc-mcp-core to 0.14.19 for three-tier gateway election ([#143](https://github.com/dcc-mcp/dcc-mcp-maya/issues/143)) ([23387e0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/23387e09f5b46938c14845fcd409504225f175bb))
* disable in-process gateway for maya sidecar ([59693dd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/59693dd28c1e2bd5ac18799fc00775cce0d11d00))
* **docs:** validate VitePress build on PRs ([#234](https://github.com/dcc-mcp/dcc-mcp-maya/issues/234)) ([8645a56](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8645a5693d2bdf30399de700f39375466bd3fd82))
* document sidecar runtime for module archives ([8e71b0d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8e71b0d9d2c00ba8847c7355c95941290c8c5de5))
* **e2e:** exclude packaging marker from unit test step in e2e workflow ([f558bd3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f558bd35a938c41a7085aecbc61319f916d5147e))
* **e2e:** fix annotation, metadata, script node and Python 3.7 test failures ([ac46ac4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ac46ac447b96488a4ec58068a4d3ee9f69ce2079))
* **e2e:** fix deformer E2E tests and mark HTTP tool-call tests as xfail ([592be22](https://github.com/dcc-mcp/dcc-mcp-maya/commit/592be2284471bf5f8a570d468b293b250210bb23))
* **e2e:** lazy-import requests in GatewayTestClient to fix E2E conftest loading ([d913259](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d91325975b70e42f462f4959bc775f2d17e146e3))
* **e2e:** phantom skill cleanup, Alembic export, MayaOutputCapture opt-in ([bcdebe2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/bcdebe27bc99b7e27b3d0f44ed3066b2fe701836))
* **e2e:** phantom skill cleanup, Alembic export, MayaOutputCapture opt-in ([688bedf](https://github.com/dcc-mcp/dcc-mcp-maya/commit/688bedf024fa9cb6e25a82c1cc0f962683d54cb9))

* **e2e:** resolve all e2e test failures ([eff4f31](https://github.com/dcc-mcp/dcc-mcp-maya/commit/eff4f31d20ea81ae4f1a1e7ac73797ecfc683f7a))
* enforce maya affinity and default sidecar ([4caaac8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4caaac86b7940a6e81d0b2cc8933c78ff6642f75))
* ensure Python 3.7+ compatibility across all source files ([#10](https://github.com/dcc-mcp/dcc-mcp-maya/issues/10)) ([8952145](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8952145390a381ad677250cf84dc5f5350048937))
* exclude __skill__*/__group__* stubs from tools/list (issue [#174](https://github.com/dcc-mcp/dcc-mcp-maya/issues/174)) ([#185](https://github.com/dcc-mcp/dcc-mcp-maya/issues/185)) ([05e1d6a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/05e1d6ae3f4a52b254d19fac155149ac93fb5490))
* **execute_python:** default MayaOutputCapture to no-op; opt-in via env var ([b62a7b1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b62a7b1684fddd9fa4e4b969227953541043964d))
* **executor:** honor tools.yaml affinity: any at runtime ([#168](https://github.com/dcc-mcp/dcc-mcp-maya/issues/168)) ([f17ea96](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f17ea96287d1a10436060f43542fe43747cc3c1c))
* **executor:** replace catalog.set_in_process_executor with register_handler for core 0.14.14 ([a829f74](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a829f748a987bab4227790c519a55bdb04182300)), closes [#122](https://github.com/dcc-mcp/dcc-mcp-maya/issues/122)
* **executor:** wrap dispatcher errors + pass DeferredToolResult through ([#151](https://github.com/dcc-mcp/dcc-mcp-maya/issues/151), [#153](https://github.com/dcc-mcp/dcc-mcp-maya/issues/153)) ([9eef36b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9eef36b61bb8214c57bcadb526ec8266984189a9))
* guard cmds file prompts ([4f1d5d0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4f1d5d0e4d5748cb7f7fe220ff600cd20b43a695))
* guard Maya playblast empty outputs ([ff667b5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ff667b5555d8da49d76b46c18212482d03d2a2d2))
* harden ci compatibility tests ([392d77c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/392d77c97b293b3d7728843ddcc605c112d5f806))
* harden maya file prompt paths ([6f1dc4f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6f1dc4fc399c531cf8036a50f0f1fdcfa38bc9ff))
* harden Maya plugin threading and execute_python ([3ef789a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3ef789a6f4cade4d44ecc5c5221fbcfa276ab671)), closes [#211](https://github.com/dcc-mcp/dcc-mcp-maya/issues/211) [#212](https://github.com/dcc-mcp/dcc-mcp-maya/issues/212) [#213](https://github.com/dcc-mcp/dcc-mcp-maya/issues/213) [#214](https://github.com/dcc-mcp/dcc-mcp-maya/issues/214) [#215](https://github.com/dcc-mcp/dcc-mcp-maya/issues/215) [#216](https://github.com/dcc-mcp/dcc-mcp-maya/issues/216) [#217](https://github.com/dcc-mcp/dcc-mcp-maya/issues/217) [#218](https://github.com/dcc-mcp/dcc-mcp-maya/issues/218)
* harden maya small failure paths ([972a01f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/972a01fdd9a93dfad3241bbe66897cc37ff79920))
* keep standalone skill discovery stdlib-only ([6132003](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6132003409fb7d6829b4c2103d5feb5f98dc2db6))
* **lint:** add missing maya.cmds import in phantom-skip e2e file ([35d24fd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/35d24fd3c56cf93d37fdde3ed7b53cc7dd3b3dff))
* **lint:** remove unused call import and fix import order in test_skills_round46 ([186d4f1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/186d4f12e276b703af3474f091a9585d0b94293d))
* make get_maya_version_string thread-safe with caching ([cac7828](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cac782846dd7c0f428dbd65e23487cc1b1fc1b1e))
* make get_maya_version_string thread-safe without breaking unit tests ([84de7fd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/84de7fd9a039ebf82871a5b326cbf79302fde0aa))
* **maya:** commandPort hygiene and timeout_hint_secs in dispatcher ([#249](https://github.com/dcc-mcp/dcc-mcp-maya/issues/249)) ([c866f8a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c866f8aa6cf6368da06d1d57b98bfcaf88434ccf))
* **maya:** delegate gateway election to sidecar when SIDECAR=1 ([24639e4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/24639e4b295794a25a7b6b153b567752682bbf88))
* optimize maya affinity compatibility ([fc2e574](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fc2e574482c9b65362492d622273363d227f204c))
* **packaging:** add README.txt fallback in assemble_mod when file not in git checkout ([cf61cc0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cf61cc055b2a1e4ccec7050bcc13a488a9c677f1))
* **packaging:** add README.txt to git tracking (was excluded by *.txt in .gitignore) ([a90ac8e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a90ac8e2dd6633703fc80d68e4b16d208cca25f2))
* **packaging:** ensure packaged .mod module works in Maya standalone/batch mode ([b36f689](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b36f689eab0c07750124dce96501d21455e17921))
* **packaging:** replace pip download with PyPI JSON API for cross-platform wheel retrieval ([9331ca3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9331ca3e2d6e5c91c14aeccd46d250a25254914e))
* **packaging:** replace pip download with PyPI JSON API for cross-platform wheel retrieval ([85ca7c8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/85ca7c83e0c358f5b18fd84a93646a915f308a09))
* **plugin:** defer startup via evalDeferred when autoloaded in interactive Maya ([7653020](https://github.com/dcc-mcp/dcc-mcp-maya/commit/765302045e3a97fda83ceb5c103f08df5c033187))
* **plugin:** disable Maya AutoSave for the duration of MCP session ([9d7b836](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9d7b836c6490f90f00585777d679d41074488124))
* **plugin:** export DCC_MCP_PYTHON_EXECUTABLE / init snippet before server start ([2f57c4e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2f57c4ea124a9054f6b071abaebdf826cb5b6d05)), closes [#63](https://github.com/dcc-mcp/dcc-mcp-maya/issues/63)
* **plugin:** guard sidecar spawn when handle still set ([e842703](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e8427031444704d4711f9229ca35ac915429c8f1))
* **plugin:** OpenAPI docs uses instance URL, Admin uses gateway URL ([db93dc3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/db93dc3e5d38703056bb34fb74bdd03444e01a87))
* **plugin:** robust cleanup in uninitializePlugin + stale instance warning ([#130](https://github.com/dcc-mcp/dcc-mcp-maya/issues/130)) ([d993e11](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d993e1126dafbf1b44224858137e1d782de2c507))
* **plugin:** stop sidecar on Restart MCP Server ([7bc41f2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/7bc41f2aa325935d6389486ecce41a8f39786ea2))
* **plugin:** suppress commandPort security warning at startup ([#148](https://github.com/dcc-mcp/dcc-mcp-maya/issues/148)) ([14375aa](https://github.com/dcc-mcp/dcc-mcp-maya/commit/14375aad9dd462d56779e0610815b387b710f022))
* **plugin:** unify sidecar + in-process FileRegistry directory (split-brain gateway election) ([2a916eb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2a916eba67a231566f3b231c80024dc0483b5eeb))
* **plugin:** use gateway URL for OpenAPI docs and Admin panel ([16b1f21](https://github.com/dcc-mcp/dcc-mcp-maya/commit/16b1f21f2090cdc1fd6ec79dd345388cb4ce99aa))
* **plugin:** use maya.api.OpenMaya (API 2.0) to resolve MFnPlugin AttributeError ([4653cd3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4653cd3c7e776ba0d6d4782ab4fe13e4786bcd4e))
* prepare standalone skill metadata overrides ([bbb2144](https://github.com/dcc-mcp/dcc-mcp-maya/commit/bbb21442675873a389bb8a90a0c5b9a1a2d73f0e))
* prune Maya log files on startup ([#207](https://github.com/dcc-mcp/dcc-mcp-maya/issues/207)) ([d8d621b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d8d621b36a64b7cc72b0902ac88bb1d373c5fa60))
* **pyexec:** auto-correct DCC_MCP_PYTHON_EXECUTABLE when set to a GUI binary ([#129](https://github.com/dcc-mcp/dcc-mcp-maya/issues/129)) ([ae1c74f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ae1c74f9625cb92ff98c14ce0e262e0217442b18))
* quiet maya ci metadata warnings ([7ee7b66](https://github.com/dcc-mcp/dcc-mcp-maya/commit/7ee7b663847dc64aa4a3e317e5c08eb549c81303))
* **release:** add workflow_dispatch input for manual build-mod; fix Python 3.14-&gt;3.12 ([69c10d1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/69c10d1befc4b79caf0d868e9331cf43ed7de1f8))
* **release:** scrub internal ids from changelog ([d7896b4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d7896b4cfe13e38b5e52aac0ab15e890c8fb14b9))
* **release:** use inputs.tag_name as fallback for version/tag in manual workflow dispatch ([60cea92](https://github.com/dcc-mcp/dcc-mcp-maya/commit/60cea920710d50dfd5f0d7fae9e848ebede842a3))
* **release:** use PERSONAL_ACCESS_TOKEN for release-please PR creation ([#16](https://github.com/dcc-mcp/dcc-mcp-maya/issues/16)) ([ed795a8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ed795a8608539111e69c1a0d5c7959eddef8598a))
* Remove unused imports and blank line whitespace ([4b7e6ef](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4b7e6eff83322fff3cf1ad98b543137e7e3688f1))
* **render:** capture_viewport falls back to off-screen render ([#152](https://github.com/dcc-mcp/dcc-mcp-maya/issues/152)) ([a7191c1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a7191c1323f8d9ca5983842b554f69e4266c4ccd))
* require core 0.17.23 safe tool names ([13f3cf8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/13f3cf8d83dd7b4e19f379c5431d01a3967e1ee8))
* resolve CI failures and clean up repo ([eb68c2d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/eb68c2da7fce5ca879cbe5daa6bae4ea807083e0))
* resolve ci failures for core 0.17.6 ([0b1e34f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0b1e34fd23b094b4123d397b53742955a5c38891))
* resolve F401 lint errors in __init__.py and _skill_loader.py ([13fcbf8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/13fcbf8aa44a620f4649bf8966cf1c7987ea338e))
* restore standalone skill affinity overrides ([d58fd09](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d58fd09dc213fce87e5ffd5b6a363ed8f12a6103))
* **safe-session:** remove cmds.* dialog monkey-patch (crashes Maya on file new / Arnold) ([3b88ee7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3b88ee77be0ab2dccf34175110e0b2ab2daa3004))
* **scripting:** cooperative defer cancellation + native stdout capture ([#151](https://github.com/dcc-mcp/dcc-mcp-maya/issues/151), [#153](https://github.com/dcc-mcp/dcc-mcp-maya/issues/153)) ([fb04a8f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fb04a8f44e3aa9d995ff62b5bc00579a75f6e492))
* **scripting:** wire minimal skill handlers after load ([cf94be7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cf94be7a0a0db1cb888eb543e96caff02ddb5f99))
* serialize mayapy standalone dispatch ([1ebabec](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1ebabec7f51bead3d9814a978a5875f46e07491b))
* serialize standalone maya dispatch globally ([8dd10cd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8dd10cd1b5022f26bb038e8f70eb53b59e65870d))
* **server:** clear job_storage_path when empty string disables persistence ([178df6c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/178df6cce8370ab7436dea1c463e062392cf29d7))
* **server:** correctly call main(**params) in in-process executor ([#108](https://github.com/dcc-mcp/dcc-mcp-maya/issues/108)) ([6f50992](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6f5099211708c57db2e0b30a66f1eccd5e432be1))
* **server:** pass DccServerOptions with options= keyword ([6f6f3a9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6f6f3a9930087d911036268342c3acb5fce871e2))
* **server:** restore module-level _server_instance for plugin compatibility ([3a618dd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3a618dd58d133f111291a8eabe6f3e250f459b52))
* **server:** use core hotreload API in start_server register_builtins=True branch ([8784a59](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8784a59020a4aa95a4467cc543ad894095a9c2dc))
* **server:** wire in-process executor on dispatcher attach ([#142](https://github.com/dcc-mcp/dcc-mcp-maya/issues/142)) ([597793f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/597793f0304950ac81884976785d5a98ee815d47))
* **server:** wire in-process executor on dispatcher attach ([#142](https://github.com/dcc-mcp/dcc-mcp-maya/issues/142)) ([d66f1b4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d66f1b49e15afffd363abe54b19137b359458583))
* set non-core tool groups to default_active: false for progressive exposure ([82d1c0f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/82d1c0f4c094b3ee5460b21a86d43986cfe68180))
* **sidecar:** route qtserver dispatch through execute_in_process so affinity is respected ([9856983](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9856983a5a1ddc41146fe886afabfaf6e4260aa7))
* simplify maya affinity manifests ([5b7c78f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5b7c78f7043170de1f15c416a2f9aa6ce7dce17f))
* **skills:** deduplicate bundled skill ownership ([#232](https://github.com/dcc-mcp/dcc-mcp-maya/issues/232)) ([dcb4cda](https://github.com/dcc-mcp/dcc-mcp-maya/commit/dcb4cda7e5fa9b3d9fbc8bbdae03d00b9031bee9))
* **skills:** normalize execute_python/execute_mel params + capture stdout ([#150](https://github.com/dcc-mcp/dcc-mcp-maya/issues/150), [#151](https://github.com/dcc-mcp/dcc-mcp-maya/issues/151), [#153](https://github.com/dcc-mcp/dcc-mcp-maya/issues/153)) ([4c0eb7e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4c0eb7e00717e0b3074305ceb11cafb4f1fd62f8))
* Skip get_capabilities tests until method is implemented ([fb4e626](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fb4e6264f3a97a00157d038b902df4434ae9b1dc))
* Skip test_skills_round44 when DccCapabilities unavailable ([c743c6c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c743c6cedacc23d93e5a81c563a80fcc88573cb1))
* skip unsafe mayapy shutdown hook ([40a8a56](https://github.com/dcc-mcp/dcc-mcp-maya/commit/40a8a56745e24698082af37d00bdfd9ee33b163f))
* stabilize ci with core 0.17.6 ([da1a7b6](https://github.com/dcc-mcp/dcc-mcp-maya/commit/da1a7b68a6bd837267925e8f1a94ad98381f7c12))
* stabilize dispatcher CI coverage ([cb76377](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cb763774386df978d379db0856f9213c363ed7e6))
* stabilize Maya CI against dcc-mcp-core 0.15.9 ([9a5b575](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9a5b57564d6ccb6c9fd3adcd02a6a6f4c600cff9))
* stabilize Maya MCP execution and discovery ([2e95e37](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2e95e372539f2e7d54b5ef749ad167b5cb9d62f7))
* stabilize Maya standalone E2E on core 0.15.9 ([9459c6e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9459c6e8e617538ae5300094ef855c7b0b798cb0))
* stabilize mayapy ci execution ([6cb4c79](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6cb4c79cbc94dd0ebcfaeafbe1b5ef476302d425))
* support core dispatch in standalone maya ([59e5d69](https://github.com/dcc-mcp/dcc-mcp-maya/commit/59e5d69bb4d65bd3b77ff3e5d4c4d0f0232eb3a8))
* suppress Maya crash reporter when opted in ([e91cbb4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e91cbb47d480d597d7b6385124f3beec8483c3d2))
* surface maya recovery dialogs ([0c38ee6](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0c38ee688386ea7372c5520b5e3bf0a44f89fe31))
* sync release-please manifest to 0.5.0 after manual version bump ([18da4c1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/18da4c1f6c8b0e5950775be4de729f73478f44e4))
* sync release-please manifest to 0.5.0 after manual version bump ([00795ad](https://github.com/dcc-mcp/dcc-mcp-maya/commit/00795ad519a768fda22896ac8f5679ce70c360a2))
* **test:** force ImportError in test_with_maya_import_error via patch.dict ([05d0278](https://github.com/dcc-mcp/dcc-mcp-maya/commit/05d02785b69bb0c9fd7796ce8b330db39d7704b3))
* **tests:** fix Python 3.7 compat and lint in test_skills_round45 ([e88d0f4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e88d0f4a5ae87d842b77b3dbc3cd71095c780b41))
* **tests:** make search_skills mock assertions Python 3.7 compatible ([d197ece](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d197ecede363906a3aa01c4e7e7efaf2029a3688))
* **tests:** relax maya-scene tool assertion for progressive loading ([#71](https://github.com/dcc-mcp/dcc-mcp-maya/issues/71)) ([d044ee8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d044ee8a8eb61a3556fcce066a4dc869a1695eca))
* **tests:** relax tool assertions for progressive skill loading ([#77](https://github.com/dcc-mcp/dcc-mcp-maya/issues/77)) ([0e773ef](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0e773ef5ef5ff444d105f4a8235ca086bdcd34be))
* **tests:** update E2E assertions for bare tool names (dcc-mcp-core 0.14.1+) ([ea5ff30](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ea5ff30a089df50acf406bbd30adc863809fdbb3))
* **tests:** use tuple indexing for mock.call kwargs on Python 3.7 ([4152a20](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4152a204e5ccd3a103385603dfb76e6eca70de3a))
* **test:** update e2e test for progressive skill/group loading ([17f41c8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/17f41c816e4e9bd3aa6a7809e744696950884ef6))
* **test:** update E2E tool name assertions for core 0.13+ naming convention ([dbf54fb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/dbf54fb93b508c333649a3aebb994208f4a84e9b))
* **test:** update test_skills_round34 for ToolAnnotations/SkillGroup SKILL.md format ([04be232](https://github.com/dcc-mcp/dcc-mcp-maya/commit/04be2320bf1f9dc0bddd6e292ab8ceb0479b7423))
* **test:** update tool name assertions for core 0.13+ naming convention ([e4ed560](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e4ed560bb92752f5c5ff64df7ed2805cb9ca7eb0))
* **test:** use correct param name for activate_tool_group ([18c8ddb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/18c8ddb89dc28dd69b07851df131502bfbfad049))
* update justfile to use create_skill_server (renamed in core 0.13+) ([#74](https://github.com/dcc-mcp/dcc-mcp-maya/issues/74)) ([13eb584](https://github.com/dcc-mcp/dcc-mcp-maya/commit/13eb584159f21f168445e4c27b859cee7b59824c))
* update skill schema fields and render survival coverage ([d3ff9a3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d3ff9a3f1fdd5e03699234d71dbf54062d3ed1e5))
* Upgrade upload-artifact to v4 ([43dc989](https://github.com/dcc-mcp/dcc-mcp-maya/commit/43dc98939397321423462c56dec232fc03c3d498))
* use core 0.17.31 skill object api ([511d121](https://github.com/dcc-mcp/dcc-mcp-maya/commit/511d121d5f824ecf19eae04e24558e1e2ce8edcf))
* use core skill load transforms ([61d2cd0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/61d2cd063a6cce823e3b3ecdba7eca490452bda8))
* use core skill object loading for standalone affinity ([fec06db](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fec06dbfbe025cc6fce77362231484a0f6b06300))
* **version-probe:** avoid cmds.about off main thread ([a15839f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a15839f40b8a96537f7313daeadd08a70fe09866))


### Performance Improvements

* **maya-scene:** reduce get_scene_info polling cost ([699738b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/699738b272e2357442f71a124b2139366a9db837))


### Code Refactoring

* align Maya adapter with core contracts ([56e520c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/56e520cbf7d3a82ab3ddb6200cd5c30d1ac8eeac))
* align with dcc-mcp-core 0.13 API ([11b2e54](https://github.com/dcc-mcp/dcc-mcp-maya/commit/11b2e54e641dc45242cffb5ac3afb051419862d8))
* **api:** fix Python 3.7 type annotations; refactor 14 skill scripts to use validate_node_exists/batch_validate_nodes; add test_skills_round26 (61 tests) ([f566c19](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f566c19d1945101bcc32d7144d001ac186fb5ec2))
* **api:** replace hand-written objExists guards with validate_node_exists/batch_validate_nodes in maya-attributes, maya-scene, maya-uv-ops, maya-constraints, maya-materials (34 files, 36 objExists removed); add test_skills_round27 (42 tests) ([6eacdee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6eacdeee65a0ee8012ce3d0230206d833e948805))
* **dispatcher:** adopt core HostUiDispatcherBase for Maya UI thread ([b7e4aa5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b7e4aa5e75a56b8f7578866851f1fa749489e998))
* **dispatcher:** split dispatcher.py into a dispatcher/ directory module ([#131](https://github.com/dcc-mcp/dcc-mcp-maya/issues/131)) ([a2d6c7c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a2d6c7c398011b36f30f7e401b07b60b71c57540))
* narrow typed output exception handling ([6ffdd21](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6ffdd21065a120f27409f36df0558a5a628350b9))
* **packaging:** generate .mod file at install time from module-info.json ([333a665](https://github.com/dcc-mcp/dcc-mcp-maya/commit/333a665297ec61d00530ef29f24d3ad57d828738))
* **packaging:** rewrite install scripts and add portable/pipeline ZIP variants ([c01cda5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c01cda55444ebd59cdcf17bb5e97e9e70b310ab9))
* **plugin:** add maya_useNewAPI(); simplify to direct API 2.0 import ([30204b8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/30204b8b42b650dc2019e847448be3ed170fe280))
* reduce bundled skills from 64 to 12 core pipeline skills ([2c57f0d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2c57f0d212140f6fff23a228d6fd1660e4308763))
* remove legacy gateway toggles and align scripting surface ([4933a04](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4933a041d5e3b208fd402d2200c9eac9285f5f69))
* **safe-session:** remove _safe_session module entirely ([c9bfb5c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c9bfb5c41c53e880e0b3c8ee8f26a173eb6d4a41))
* **server:** migrate to create_skill_manager API + remove dead executor code ([#23](https://github.com/dcc-mcp/dcc-mcp-maya/issues/23)) ([f0e14da](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f0e14da94d021b5fc0ebb110bf9405a39bd07c4f))
* **server:** split MayaMcpServer per SRP into env / executor / loader / probe / transport modules ([#133](https://github.com/dcc-mcp/dcc-mcp-maya/issues/133)) ([58043dc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/58043dc8a4223e08f9fbc35baf02afe0ace26a11))
* **skills:** bulk migrate 136 scripts from cmds.objExists to validate_node_exists; add test_skills_round29 (25 tests) ([c0a4bab](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c0a4babd00bee1ca115b9353aa9c94ce6a709f95))
* **skills:** migrate 18 cmds.objExists guards to validate_node_exists; add test_skills_round31 (70 tests); fix ruff E741 in test_round30 ([0ca9756](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0ca9756a3a5644549dbc4e0067c47e93e55fe539))
* **skills:** migrate 26 list-comp cmds.objExists to batch_validate_nodes; add test_skills_round32 (76 tests) ([951c3bf](https://github.com/dcc-mcp/dcc-mcp-maya/commit/951c3bfdde3bacb628aaaafa114fc512e8c29066))
* **skills:** migrate 44 cmds.objExists guards to validate_node_exists/batch_validate_nodes; add test_skills_round30 (36 tests) ([0b665cd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0b665cdd265ff05fdf0ec83c8689b2634320ab6f))
* **skills:** migrate all 369 skill scripts to dcc_mcp_maya.api ([c4a4552](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c4a4552dd1d55c4a85d9616064b0f90001eaeeb3))
* **skills:** migrate all skills to sibling-file pattern (dcc-mcp-core [#356](https://github.com/dcc-mcp/dcc-mcp-maya/issues/356)) ([#90](https://github.com/dcc-mcp/dcc-mcp-maya/issues/90)) ([2598538](https://github.com/dcc-mcp/dcc-mcp-maya/commit/259853848cfb71aa17261aa01e83b43dfabef6c2))
* **skills:** migrate maya-mash, maya-selection, maya-xgen 15 scripts to skill_entry style; update test_skills_round13 for new API; add test_skills_round28 (49 tests) ([d494184](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d494184e7591622612e0a8d6d569f4526c5049bb))
* split Maya registration into phases ([#208](https://github.com/dcc-mcp/dcc-mcp-maya/issues/208)) ([ac686c0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ac686c09783b3d5066d0946efba60c410f50bf94))
* split standalone e2e scenarios ([fda8c59](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fda8c59495c6428985c1f3fbf0e34237f81b825a))
* **test:** split progressive-loading test into two focused tests ([8483640](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8483640da4d1382c01db2c8c872ac8d736bd3a20))
* use core sidecar dispatchers ([b11a1cc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b11a1ccc79dbfacb9a8cad337fb4c5b5bc5ac7b5))
* use DccServerBase from dcc-mcp-core ([#54](https://github.com/dcc-mcp/dcc-mcp-maya/issues/54)) ([906779d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/906779d84d931755dd7838e236d8f2348e3df6b1))


### Documentation

* add AI-friendly documentation and fix VitePress navigation ([a3c7ac0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a3c7ac0701ee6bbd0097567e1a960563dca43a6c))
* add local docs link check ([0171503](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0171503fd08f667d1278a01956bb4859904f1c54))
* add README status badges ([4deb7b9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4deb7b90aa8e08bae7798f6e1ce5ce1f3ac6c1d9))
* add standalone mayapy guide ([04bbeee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/04bbeee27e04470bc40edf0b702b1d3eb4c1b79c))
* **advanced:** document defer=True long-running script workflow ([#153](https://github.com/dcc-mcp/dcc-mcp-maya/issues/153)) ([927471c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/927471c0819fbe0d866fb8b24d37fc34f70a390e))
* **agents:** link upstream dcc-mcp-core llms.txt as authoritative API reference ([#134](https://github.com/dcc-mcp/dcc-mcp-maya/issues/134)) ([6f285ee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6f285eebc32c3f13bdace24eaf638b3d2b4297a3))
* clarify sidecar as default runtime ([1570be2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1570be27b38c853b324f5dd1022eae8cd468906b))
* clean agent entry docs ([5baf5ea](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5baf5ea2fbb9d7fb4d3dcbe0b555dbcf04bad014))
* document bundled skills, IPC diagnostics, and include_bundled param ([ce01865](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ce018656d5a5950f7e88c1af02a655619bf7138c))
* document rez skill paths ([d28ef58](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d28ef58e32753e3a8104653ce268ea70d36647fc))
* **env:** document DCC_MCP_MAYA_EXCLUDE_STUBS_FROM_TOOLS_LIST ([#238](https://github.com/dcc-mcp/dcc-mcp-maya/issues/238)) ([48af9ea](https://github.com/dcc-mcp/dcc-mcp-maya/commit/48af9ea904b60e082bf0aeb04a8639c32f2ae665))
* fix core dependency version inconsistency ([633a9be](https://github.com/dcc-mcp/dcc-mcp-maya/commit/633a9be7413bc83c6aa993698ebee96a79d7cd84))
* fix core dependency version inconsistency in llms.txt and llms-full.txt ([9f39a09](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9f39a0978dca92760bb7b090544b0ab6c8135c46))
* fix tool/skill count errors and add README_zh.md ([6bcca3f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6bcca3f15a407647cb33b32d2d5cc08652da570a))
* fix tool/skill count errors and add README_zh.md ([33c609c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/33c609cf7294a86299b293243ed15e23d737e645))
* fix VitePress AGENTS links ([09e3021](https://github.com/dcc-mcp/dcc-mcp-maya/commit/09e3021801e0ab10b0b939fd6d6d9650162c3711))
* improve Maya install guide ([75cd78a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/75cd78ad284ddb3d1277101efb8cb420e3d5f13a))
* **maya:** P0-P2 token path, FBX contract, bulk workflow ([be1ca96](https://github.com/dcc-mcp/dcc-mcp-maya/commit/be1ca96d4105c1b6951bc00403a1ccb4afde05f0))
* mention agent setup in quick start ([b468fee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b468fee25494f90d5f7ce67e01ab5bcf3de82e85))
* mirror testing strategy in zh ([20578d5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/20578d5b0c2caeca7b844b5c98dc7b4f87105bc2))
* multi-Maya-instance deployment on a single workstation ([#88](https://github.com/dcc-mcp/dcc-mcp-maya/issues/88)) ([#92](https://github.com/dcc-mcp/dcc-mcp-maya/issues/92)) ([297aa02](https://github.com/dcc-mcp/dcc-mcp-maya/commit/297aa029df57a1ce05ebb8356df1a2aa720f385d))
* point AGENTS to upstream VRS gateway replay traces ([b1c5bba](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b1c5bba6e5712b8129f60809e5a639f2730b5892))
* point AGENTS to upstream VRS gateway replay traces ([944cd70](https://github.com/dcc-mcp/dcc-mcp-maya/commit/944cd701e8143775ddc5d226483e9dc7b15d9888))
* refresh readme architecture ([a3f46ba](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a3f46ba631b5a3d334a0117dff67a7b1c68f3116))
* remove stale skill_executor references; fix plugin path in AGENTS ([48ef104](https://github.com/dcc-mcp/dcc-mcp-maya/commit/48ef10462e54a07d4e9dc70da167c44f280464e5))
* **skills:** warn about rigidBody dynamics crashes in execute_python ([8e3ebf1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8e3ebf1937940722e749a4643c3307992100c8d5))
* update architecture documentation ([d243669](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d243669a11f8677e622ddca306873327d9927852))
* update docs site with adapter/scene/snapshot API pages and additional guides ([c8d58f6](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c8d58f68dd8697dc0f9a9524877088d3ec112a61))
* update skill count from 64 to 12 packages (73 scripts) ([8896a25](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8896a25edd60e80c6d598a951ca74244b88de710))
* update skill count from 64 to 12 packages (73 scripts) ([#141](https://github.com/dcc-mcp/dcc-mcp-maya/issues/141)) ([0b4c749](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0b4c749e8a1a00066dd9d713c509d2171ed70f69))
* update version to 0.2.20 and add Rust-backed dispatcher documentation ([f7416fc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f7416fcae2444ec7b6a581bd1a07b3a5b1851954))
* update version to 0.2.20 and add Rust-backed dispatcher documentation ([fcd2303](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fcd23036cdfad7d260cce4d4311772335d714d45))
* use github links for agent setup ([54d4f13](https://github.com/dcc-mcp/dcc-mcp-maya/commit/54d4f13a676261f6791875088927fbc524d5779e))

## [0.6.0](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.5.0...v0.6.0) (2026-06-06)


### ⚠ BREAKING CHANGES

* Removes dcc-mcp-ipc and fastmcp dependencies. The MCP server now runs directly inside Maya using dcc-mcp-core's McpHttpServer (MCP 2025-03-26 Streamable HTTP spec).

### Features

* add agent setup skill ([8fca6e1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8fca6e1b75e26b355d30982c9c6c6170575f9916))
* add defaults block to all skill tools.yaml files ([3184be5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3184be545b5acfa7ae433e0b2482efe0174e4fa3))
* add maya dev artifacts and node refs ([58662fe](https://github.com/dcc-mcp/dcc-mcp-maya/commit/58662fe6e2cebb1d0ef05e6caf5c638cfb58cf6d))
* add maya dev assistant skill ([b6db806](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b6db806de0ab0b09f29fe1b81152afffd97643f4))
* add maya-link/maya-unlink/maya-dev recipes for local development ([c043af9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c043af9c61461b1a01313fa83c95c7decacacbd2))
* add minimal-mode default tool surface with progressive loading ([#80](https://github.com/dcc-mcp/dcc-mcp-maya/issues/80)) ([a4b8034](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a4b8034bc452184d1d62d71b8a4a0bbd172602a1))
* add skill discovery API, search-hint fields, and test rounds 35-40 ([ec04b4a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ec04b4a290ac001c266d5dcc95aca3174265521a))
* add SKILL.md lint checker, fix merge conflicts, add pyyaml dev dep ([26c20ba](https://github.com/dcc-mcp/dcc-mcp-maya/commit/26c20bad4c491625bd894f035e581b24a261c6d6))
* adopt core host dispatcher for Maya skills ([#177](https://github.com/dcc-mcp/dcc-mcp-maya/issues/177)) ([c826faa](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c826faa1ca3ddbff2f0e6fb4f4b08fa796a5047e)), closes [#136](https://github.com/dcc-mcp/dcc-mcp-maya/issues/136) [#173](https://github.com/dcc-mcp/dcc-mcp-maya/issues/173) [#176](https://github.com/dcc-mcp/dcc-mcp-maya/issues/176)
* **api:** add batch_validate_nodes, require_any_param, get_param_list helpers; refactor skinning-utils to use validate_node_exists ([5510a1b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5510a1b46a12c82e29ad6769f9ff30cbc24243da))
* **api:** add dcc_mcp_maya.api — unified skill authoring helpers ([24ff160](https://github.com/dcc-mcp/dcc-mcp-maya/commit/24ff1602920405f3a119e6c7318a4c7c6398f514))
* **api:** add ensure_valid_name, build_context_dict, cross-DCC model helpers; feat(test): add conftest load_and_call helpers + test_skills_round10 (90 tests) ([ff6e8e2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ff6e8e2e2b1f286b5f8395833be10d41f50f1db1))
* **api:** add require_param, validate_node_exists, validate_node_type helpers; add prompt= to all 172 skill scripts ([eb5387f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/eb5387f2839ae411553fd3bb5d41e6ed28cbcb0d))
* **api:** emit maya_warning on Arnold fallback in create_hdri_dome and create_render_pass; add test_skills_round42 (27 tests) ([6ac6ed4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6ac6ed41dfbdf71eadfaedba47a49f27e3303544))
* **api:** emit maya_warning on Arnold fallback in load_hdri; achieve 100% coverage (test_skills_round41) ([45c4f2e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/45c4f2e980c657379101aed643f4564741bc1348))
* **capabilities:** add DccCapabilities module, server.get_capabilities(), get_frame_range skill; fix test_round41 port conflict; add test_skills_round44 (47 tests) ([7081b96](https://github.com/dcc-mcp/dcc-mcp-maya/commit/7081b96c5b53fe1a364a6b7861eb68dac5bcdad8))
* **capability:** publish unloaded skills in capability manifest ([#178](https://github.com/dcc-mcp/dcc-mcp-maya/issues/178)) ([2b66124](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2b661243ad9870069e0abae0de78a7c931b040cc)), closes [#174](https://github.com/dcc-mcp/dcc-mcp-maya/issues/174)
* **ci:** add Maya .mod module distribution with offline packaging ([ecdf1b5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ecdf1b5218855238fdf3820c2cb5cbbfa1921efa))
* **core-0.14.22:** wire tool_exposure + cursor-safe names, typed output helper ([#172](https://github.com/dcc-mcp/dcc-mcp-maya/issues/172)) ([bf1f617](https://github.com/dcc-mcp/dcc-mcp-maya/commit/bf1f61769fead1c64a1c1af05d149e1b514dea31))
* **dispatcher:** add MayaUiDispatcher + MayaUiPump + MayaStandaloneDispatcher ([2d1c869](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2d1c8695f780cd3f64c5058707e2e54768f0f961)), closes [#66](https://github.com/dcc-mcp/dcc-mcp-maya/issues/66)
* **dispatcher:** add submit_async_callable + gateway integration tests ([#85](https://github.com/dcc-mcp/dcc-mcp-maya/issues/85) [#86](https://github.com/dcc-mcp/dcc-mcp-maya/issues/86) [#88](https://github.com/dcc-mcp/dcc-mcp-maya/issues/88)) ([62cb6dc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/62cb6dc0a65f5e9515ab04b341a241b6c7d3a267))
* **dispatcher:** cooperative cancellation + pump overrun stats ([#85](https://github.com/dcc-mcp/dcc-mcp-maya/issues/85)) ([0be12e1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0be12e1e8bc0fe9bb9623633d24ae101ce37764c))
* **docker:** Add Docker-based multi-version Maya testing support ([39a757b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/39a757bccc7b253d66578ba3d7f7c66ea6cf160e))
* **execute_python:** auto-marshal user code onto Maya's main thread ([e741a3c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e741a3c5678553263136583c2696218bba93e3dc))
* **execute_python:** single-writer queue for concurrent main-thread marshalling ([edcbd49](https://github.com/dcc-mcp/dcc-mcp-maya/commit/edcbd497a24a15f5e18d3553fce22a6d908c94ef))
* **executor:** universal main-thread safety net + affinity field enforcement ([06f6a92](https://github.com/dcc-mcp/dcc-mcp-maya/commit/06f6a923ac06f28ba1f653e960e8c443602ea63a))
* expand maya atomic skills ([85a17fd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/85a17fda370044e18b0439b92eb7bc44b0952747))
* finalize maya-dev tooling ([aaba1f2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/aaba1f2c88fab6de080108430a61565877a0a230))
* **gateway:** compact capability manifest + context snapshot ([#163](https://github.com/dcc-mcp/dcc-mcp-maya/issues/163), [#164](https://github.com/dcc-mcp/dcc-mcp-maya/issues/164), [#165](https://github.com/dcc-mcp/dcc-mcp-maya/issues/165)) ([#166](https://github.com/dcc-mcp/dcc-mcp-maya/issues/166)) ([a04158f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a04158ffff8902c98763f113d4080944fea19437))
* **hotreload:** automatic skill hot-reload without server restart ([39adb42](https://github.com/dcc-mcp/dcc-mcp-maya/commit/39adb4287cc64698c5fde7a4d6b4b9546d1bd9b7))
* label standalone gateway sidecars ([3b1d03e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3b1d03e3b190eb6281bc7c5a92a439fc3573e3f1))
* **maya-render:** add background render_frame tool ([0e47b08](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0e47b0871129d79779a362fa57b0986fe7a45a7a))
* **maya-render:** add debug capture workflows ([91a0a85](https://github.com/dcc-mcp/dcc-mcp-maya/commit/91a0a85cf6050217c4e86bb622f7328d8e28f01d))
* **maya-render:** promote debug capture workflows ([670468a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/670468ae114ced5919f996c1afd58b61f3c46cd6))
* **maya:** add agent compatibility helpers ([4b2dc16](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4b2dc16600c00319e0315bcf26c8053b070e852d))
* migrate to release-please for automated versioning and PyPI publish ([#13](https://github.com/dcc-mcp/dcc-mcp-maya/issues/13)) ([b40acb1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b40acb1af1a1425df0865ce6e746a8899f242001))
* normalize maya node contexts ([1cd033b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1cd033b49d1724436b23d2f80e467b2bd94899de))
* **plugin:** default gateway mode + non-blocking restart + startup banner ([978069b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/978069b42a8caf7dad2a8a30b2052ddf8d69032a))
* **plugin:** replace MCP menu items with OpenAPI docs and Admin panel links ([86c6649](https://github.com/dcc-mcp/dcc-mcp-maya/commit/86c6649ead2edbaf12cb72160c3f497702b5c6d4))
* **project:** wire dcc-mcp-core register_project_tools into MayaMcpServer ([#576](https://github.com/dcc-mcp/dcc-mcp-maya/issues/576)) ([#169](https://github.com/dcc-mcp/dcc-mcp-maya/issues/169)) ([419bfa1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/419bfa109d1200188ea8ccd581d37bba334324fb))
* publish maya-dev run check events ([4c011d8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4c011d8e033ba40901c916797c97cb06aeda3c1a))
* **queue:** wedge detection + drain_pending + io action=drain (auto-unwedge) ([aebb08b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/aebb08b72ea09faf057f25fed389a11053c88987))
* **readiness:** wire three-state ReadinessProbe into MayaMcpServer ([#184](https://github.com/dcc-mcp/dcc-mcp-maya/issues/184)) ([#188](https://github.com/dcc-mcp/dcc-mcp-maya/issues/188)) ([932d8ee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/932d8ee7a26d43c56d74dd8717c09e6ab9acb0cf))
* refactor to new architecture — McpHttpServer embedded in Maya ([#8](https://github.com/dcc-mcp/dcc-mcp-maya/issues/8)) ([dca6180](https://github.com/dcc-mcp/dcc-mcp-maya/commit/dca618054d8dc2a841ea949bbbb75ebf36cb6286))
* **regression:** add strict skill-only Maya performance regression suite ([b8db771](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b8db771d719c277e6d39cf0d24dcd803bc788646))
* **resources:** wire Maya scene + producers into core 0.15.0 ResourceRegistry ([#187](https://github.com/dcc-mcp/dcc-mcp-maya/issues/187)) ([#190](https://github.com/dcc-mcp/dcc-mcp-maya/issues/190)) ([8feca51](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8feca51158dda7c30ed499ceb1e30aa810583541))
* **scripting:** spill long inline execute_python to host temp file ([0cf1b59](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0cf1b5997114d6aa514e5d609f268e7465e5cc78))
* **server:** add gateway support + rename plugin to fix namespace collision ([e4733ca](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e4733ca44f695e6b6069121a9cf3e7a73ded7ab9))
* **server:** add is_skill_loaded, get_skill_info to MayaMcpServer; add test_skills_round45 (48 tests) ([cb28026](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cb28026091db66c1105d7aab4654524c6bc41015))
* **server:** auto-include dcc-mcp-core bundled skills by default ([1318bc7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1318bc7968d8d52c6ceaf6b35f2b0902cc0dfb88))
* **server:** DCC_MCP_MAYA_STRICT_SKILL_SCAN + stale-aware discovery ([#144](https://github.com/dcc-mcp/dcc-mcp-maya/issues/144)) ([4eff2ee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4eff2ee8a5d9878028f37d7f36536c529570b3b3))
* **server:** DCC_MCP_MAYA_STRICT_SKILL_SCAN + stale-aware discovery ([#144](https://github.com/dcc-mcp/dcc-mcp-maya/issues/144)) ([c6e513a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c6e513a4d48eec4265deca99ed4547d6f3269d99))
* **server:** drain attached MayaUiDispatcher on stop() ([#85](https://github.com/dcc-mcp/dcc-mcp-maya/issues/85), [#89](https://github.com/dcc-mcp/dcc-mcp-maya/issues/89)) ([664936f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/664936fd8755fed89416ed1503de2f643859619c))
* **server:** register diagnostic IPC handlers for dcc-diagnostics skill ([a17d038](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a17d038d609b28bb1eaa2ae73328ad97785d2f4e))
* **server:** wire Prometheus metrics, job persistence, and gateway routing ([#86](https://github.com/dcc-mcp/dcc-mcp-maya/issues/86), [#87](https://github.com/dcc-mcp/dcc-mcp-maya/issues/87), [#89](https://github.com/dcc-mcp/dcc-mcp-maya/issues/89)) ([a348d36](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a348d364fcd0a467c6a713e1c2fa757f704b9ac7))
* **server:** wire workflows + job recovery knobs ([#145](https://github.com/dcc-mcp/dcc-mcp-maya/issues/145)) ([355449c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/355449cc7e8f1f07f8151d0295df2b5c46df4b14))
* **server:** wire workflows + job recovery knobs ([#145](https://github.com/dcc-mcp/dcc-mcp-maya/issues/145)) ([f73e4f7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f73e4f7aaf63fefb0227af5d107536fc2b666421))
* **shutdown:** harden plugin for non-cooperative Maya exits ([#186](https://github.com/dcc-mcp/dcc-mcp-maya/issues/186)) ([#189](https://github.com/dcc-mcp/dcc-mcp-maya/issues/189)) ([148e931](https://github.com/dcc-mcp/dcc-mcp-maya/commit/148e93111c7260fa0e54184eb4a7793e35e198bc))
* **sidecar:** Maya-side wire-frame dispatcher — closes the sidecar → DCC loop (RFC [#998](https://github.com/dcc-mcp/dcc-mcp-maya/issues/998) Phase 2) ([#246](https://github.com/dcc-mcp/dcc-mcp-maya/issues/246)) ([4800635](https://github.com/dcc-mcp/dcc-mcp-maya/commit/480063561020da86ced163dfe0b99f9eaecc25a4))
* **sidecar:** opt-in dcc-mcp-server sidecar shim + Maya plug-in (RFC [#998](https://github.com/dcc-mcp/dcc-mcp-maya/issues/998)) ([#244](https://github.com/dcc-mcp/dcc-mcp-maya/issues/244)) ([375fac2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/375fac2a2483235a5ef39f20373367ae7447987e))
* **sidecar:** switch Maya wire to qtserver:// (RFC [#998](https://github.com/dcc-mcp/dcc-mcp-maya/issues/998) Addendum B item 2) ([b92f746](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b92f746ff57b40d730c0d5d513544004878fe70c))
* **sidecar:** use core launch lifecycle contract ([872b7ac](https://github.com/dcc-mcp/dcc-mcp-maya/commit/872b7acc5918c947df1f5b8d4f3282edcaf31ff3))
* Skills-first architecture — inline scripts, remove actions layer, SkillCatalog API ([e8a3aac](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e8a3aac8377dd30b18fe07f45a6259890d368811))
* **skills:** add defaults block to tools.yaml for DRY configuration ([9aae495](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9aae495516f3e5583772dbbcc735f25405eaa5ae))
* **skills:** add inputSchema to high-impact tools ([#149](https://github.com/dcc-mcp/dcc-mcp-maya/issues/149)) ([963cf6d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/963cf6dc313d5c810bac0b245fae5582963f2991))
* **skills:** add Maya introspect provider + OpenMaya per-version index ([#117](https://github.com/dcc-mcp/dcc-mcp-maya/issues/117), [#115](https://github.com/dcc-mcp/dcc-mcp-maya/issues/115)) ([c61ca52](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c61ca52822314c88106fda6d0acac60541216370))
* **skills:** add maya-annotation, maya-audio, maya-cache, maya-color-grading, maya-constraints-advanced skills ([766a058](https://github.com/dcc-mcp/dcc-mcp-maya/commit/766a058aac8472e2cb5d2def0379ab22dcf8f1f4))
* **skills:** add maya-blend-shape-utils, maya-xform-utils, maya-spline-ik, maya-gpu-cache, maya-instancer skills ([9666097](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9666097a1021199bde7729aa236c1dce8f8d5efc))
* **skills:** add maya-expressions scripts, maya-mocap, maya-muscle, maya-scene-assembly, maya-proxy-mesh skills ([48102c5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/48102c534be06535b03876fd866d5e1a7f222614))
* **skills:** add maya-fluid, maya-ocean, maya-cloth-sim, maya-grooming, maya-export-preset skills ([25971e2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/25971e201ffc5d08901b83ee905c5064b93cf19e))
* **skills:** add maya-paint-effects, maya-hdri, maya-camera-sequence, maya-namespaces, maya-texture-bake skills ([4b5bbee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4b5bbee1294a1a46218fb592bbaca7bbb2794ddb))
* **skills:** add maya-scripting, maya-utility, maya-pipeline skills ([1da44ae](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1da44ae1f52dd1f14d9bb4b3406d808f1605f384))
* **skills:** add maya-shot-export, maya-material-library, maya-toon, maya-nparticles, maya-render-farm skills ([5e8920a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5e8920a5e2a8a465faebe5ad3a789571d687550e))
* **skills:** add maya-skinning-utils, maya-rig-utils, maya-render-passes, maya-pose-library, maya-light-rig skills ([afb86a8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/afb86a8fbf645b6cc081459217db15f0cf83e212))
* **skills:** add mtoa plugin availability guards to all 5 maya-arnold-aov scripts; add test_skills_round43 (28 tests) ([c2bc336](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c2bc336b069355accb749031b373ff1aacbba15a))
* **skills:** add ToolAnnotations and SkillGroup to all 64 skills ([e41a1a1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e41a1a175c72a3dff4959f25b6ab82ee2d8fa4bd))
* **skills:** annotate bundled tools.yaml with execution/affinity ([#84](https://github.com/dcc-mcp/dcc-mcp-maya/issues/84)) ([#91](https://github.com/dcc-mcp/dcc-mcp-maya/issues/91)) ([1b63b82](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1b63b82c42d4fd7f0c76fe41dcc563aa5a91123a))
* **skills:** elevate maya-scripting as primary fall-through entry (bitter-lesson) ([c2a5ac2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c2a5ac2e6f25cbe15d2057b819e259505a7dc454)), closes [#114](https://github.com/dcc-mcp/dcc-mcp-maya/issues/114)
* **skills:** implement layered skill architecture with explicit routing ([#100](https://github.com/dcc-mcp/dcc-mcp-maya/issues/100)) ([f24f4c7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f24f4c7e4bc8e4890f8f57e39efc85aeff36663e))
* **skills:** maya-render-farm honours cooperative cancellation ([#85](https://github.com/dcc-mcp/dcc-mcp-maya/issues/85)) ([6d0db98](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6d0db98889e907f46724f51acf581a4f43b09d26))
* **skills:** migrate all 369 skill scripts to dcc_mcp_core.skill API ([fb7a926](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fb7a92600190cf601935f58e0aa07e63a9f8b6e3))
* **skills:** restore 10 bundled skills for mayapy E2E coverage ([#180](https://github.com/dcc-mcp/dcc-mcp-maya/issues/180)) ([253280c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/253280cf46ddde9556e798e70add51fc480e02b1))
* **skills:** Skills SOP — 179+ Maya MCP actions, E2E coverage, multi-instance tests ([f211cbd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f211cbdbe0ada022866d766ead2fa465bd3a7b8d))
* wire maya sidecar remote gateway ([3c377d5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3c377d5ceac189f29338814a4d23b8b9e87695f5))


### Bug Fixes

* Add mayapy availability check and lint fixes for CI ([21089e9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/21089e9bb9d78dd0ceadf2c2704b4a8478e3300c))
* address maya-dev review feedback ([b5d540c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b5d540c730e3d32cd738b4800de40207496814f5))
* align maya CI with core 0.15.9 ([27707ac](https://github.com/dcc-mcp/dcc-mcp-maya/commit/27707ac067f0c5eab8be05ec2a9e079235170be8))
* align maya with core 0.17.9 ([82d8ff2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/82d8ff2141a87bdaed8b692525bd7d089cca6786))
* align MayaMcpServer with DccServerBase 0.15.9 ([783dacc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/783daccc6fa090f77f4c20a24e4e5ae30cf23f72))
* align scripting schema contract tests ([cd72d77](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cd72d779022e8c1c00f579900bf4d354f415a5b0))
* align with dcc-mcp-core 0.14.13 API (find_skills -&gt; search_skills) ([185e164](https://github.com/dcc-mcp/dcc-mcp-maya/commit/185e16412fed9c9b07c7bdde53a9853623ab2135))
* **annotation:** use hasattr check for standalone cmds.annotate detection ([9d6b89a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9d6b89a833d5eb61240df64d66ad108271178d7c))
* Apply ruff format to resolve formatting issues ([2d43a7e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2d43a7e5bcd658a3647d4da67f15aacbf7a9d445))
* auto-install GUI dispatcher for start_server ([744301b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/744301b826caa73a2205b877e6f6a96deb117f09))
* **ci:** apply ruff format to strict skill-only regression files ([a860f36](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a860f363113a80d5a665b3a8380b541bf2bfa73f))
* **ci:** exclude integration tests from standard CI run ([3eb3f20](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3eb3f200548976b94e4633600930e2ff013f9db2))
* **ci:** exclude packaging marker from default test run and fix lint issues ([e08012b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e08012b635849e96ea4cd76e5c74c64acde416a3))
* **ci:** fix e2e PYTHONPATH expansion and narrow test collection ([dec6763](https://github.com/dcc-mcp/dcc-mcp-maya/commit/dec6763fcb1c14d53263aa75db23d52909ec8340))
* **ci:** fix ruff I001 import order and annotator idempotency ([10b97bb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/10b97bb7bd393ea3c9f9c9c8661c026364eada38))
* **ci:** fix SSL certificate failure in assemble step on Maya 2022/2023 ([46fd348](https://github.com/dcc-mcp/dcc-mcp-maya/commit/46fd3482b60e591aa43d43000dfda1d4d2d76b78))
* **ci:** format diagnostics.py and fix test_start_server assertion ([a2e3c54](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a2e3c54b4a3fe9d6f3cee1c39dd3d68272fa4e99))
* **ci:** install pytest deps into mayapy before running e2e tests ([404df33](https://github.com/dcc-mcp/dcc-mcp-maya/commit/404df332ce5ad42bccfe7e663e16508dda595241))
* **ci:** isolate workflow_dispatch from push concurrency in release workflow ([#338](https://github.com/dcc-mcp/dcc-mcp-maya/issues/338)) ([40ab983](https://github.com/dcc-mcp/dcc-mcp-maya/commit/40ab983ed1bfd928e940a6eb3591908b7115cb53))
* **ci:** require Python 3.8+ for dcc-mcp-core 0.17.3 and stub _config in tests ([8fbb44c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8fbb44c8bf3cfa99a2f4452172898be9fa294451))
* **ci:** resolve lint errors, Python 3.7 compat, and missing ZH docs ([1c0b44e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1c0b44ee65f07376277588b70b7abaf4a37d77d4))
* **ci:** update e2e.yml for new assemble output paths ([9567833](https://github.com/dcc-mcp/dcc-mcp-maya/commit/956783310cd0c0c132a0b00783025e022f0ce7e5))
* **ci:** use ubuntu-22.04 for Python 3.7 (ubuntu-latest is 24.04, dropped 3.7) ([#12](https://github.com/dcc-mcp/dcc-mcp-maya/issues/12)) ([ccda505](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ccda505d4fb21a08260cbdc7e36a409fcd70e3b3))
* **deps:** bump dcc-mcp-core to 0.14.19 for three-tier gateway election ([#143](https://github.com/dcc-mcp/dcc-mcp-maya/issues/143)) ([3a78593](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3a78593bedbc31c72702919d4ae105603e43aee6))
* **deps:** bump dcc-mcp-core to 0.14.19 for three-tier gateway election ([#143](https://github.com/dcc-mcp/dcc-mcp-maya/issues/143)) ([23387e0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/23387e09f5b46938c14845fcd409504225f175bb))
* disable in-process gateway for maya sidecar ([59693dd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/59693dd28c1e2bd5ac18799fc00775cce0d11d00))
* **docs:** validate VitePress build on PRs ([#234](https://github.com/dcc-mcp/dcc-mcp-maya/issues/234)) ([8645a56](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8645a5693d2bdf30399de700f39375466bd3fd82))
* document sidecar runtime for module archives ([8e71b0d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8e71b0d9d2c00ba8847c7355c95941290c8c5de5))
* **e2e:** exclude packaging marker from unit test step in e2e workflow ([f558bd3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f558bd35a938c41a7085aecbc61319f916d5147e))
* **e2e:** fix annotation, metadata, script node and Python 3.7 test failures ([ac46ac4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ac46ac447b96488a4ec58068a4d3ee9f69ce2079))
* **e2e:** fix deformer E2E tests and mark HTTP tool-call tests as xfail ([592be22](https://github.com/dcc-mcp/dcc-mcp-maya/commit/592be2284471bf5f8a570d468b293b250210bb23))
* **e2e:** lazy-import requests in GatewayTestClient to fix E2E conftest loading ([d913259](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d91325975b70e42f462f4959bc775f2d17e146e3))
* **e2e:** phantom skill cleanup, Alembic export, MayaOutputCapture opt-in ([bcdebe2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/bcdebe27bc99b7e27b3d0f44ed3066b2fe701836))
* **e2e:** phantom skill cleanup, Alembic export, MayaOutputCapture opt-in ([688bedf](https://github.com/dcc-mcp/dcc-mcp-maya/commit/688bedf024fa9cb6e25a82c1cc0f962683d54cb9))
* **e2e:** resolve all e2e test failures ([eff4f31](https://github.com/dcc-mcp/dcc-mcp-maya/commit/eff4f31d20ea81ae4f1a1e7ac73797ecfc683f7a))
* enforce maya affinity and default sidecar ([4caaac8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4caaac86b7940a6e81d0b2cc8933c78ff6642f75))
* ensure Python 3.7+ compatibility across all source files ([#10](https://github.com/dcc-mcp/dcc-mcp-maya/issues/10)) ([8952145](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8952145390a381ad677250cf84dc5f5350048937))
* exclude __skill__*/__group__* stubs from tools/list (issue [#174](https://github.com/dcc-mcp/dcc-mcp-maya/issues/174)) ([#185](https://github.com/dcc-mcp/dcc-mcp-maya/issues/185)) ([05e1d6a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/05e1d6ae3f4a52b254d19fac155149ac93fb5490))
* **execute_python:** default MayaOutputCapture to no-op; opt-in via env var ([b62a7b1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b62a7b1684fddd9fa4e4b969227953541043964d))
* **executor:** honor tools.yaml affinity: any at runtime ([#168](https://github.com/dcc-mcp/dcc-mcp-maya/issues/168)) ([f17ea96](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f17ea96287d1a10436060f43542fe43747cc3c1c))
* **executor:** replace catalog.set_in_process_executor with register_handler for core 0.14.14 ([a829f74](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a829f748a987bab4227790c519a55bdb04182300)), closes [#122](https://github.com/dcc-mcp/dcc-mcp-maya/issues/122)
* **executor:** wrap dispatcher errors + pass DeferredToolResult through ([#151](https://github.com/dcc-mcp/dcc-mcp-maya/issues/151), [#153](https://github.com/dcc-mcp/dcc-mcp-maya/issues/153)) ([9eef36b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9eef36b61bb8214c57bcadb526ec8266984189a9))
* guard cmds file prompts ([4f1d5d0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4f1d5d0e4d5748cb7f7fe220ff600cd20b43a695))
* guard Maya playblast empty outputs ([ff667b5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ff667b5555d8da49d76b46c18212482d03d2a2d2))
* harden ci compatibility tests ([392d77c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/392d77c97b293b3d7728843ddcc605c112d5f806))
* harden maya file prompt paths ([6f1dc4f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6f1dc4fc399c531cf8036a50f0f1fdcfa38bc9ff))
* harden Maya plugin threading and execute_python ([3ef789a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3ef789a6f4cade4d44ecc5c5221fbcfa276ab671)), closes [#211](https://github.com/dcc-mcp/dcc-mcp-maya/issues/211) [#212](https://github.com/dcc-mcp/dcc-mcp-maya/issues/212) [#213](https://github.com/dcc-mcp/dcc-mcp-maya/issues/213) [#214](https://github.com/dcc-mcp/dcc-mcp-maya/issues/214) [#215](https://github.com/dcc-mcp/dcc-mcp-maya/issues/215) [#216](https://github.com/dcc-mcp/dcc-mcp-maya/issues/216) [#217](https://github.com/dcc-mcp/dcc-mcp-maya/issues/217) [#218](https://github.com/dcc-mcp/dcc-mcp-maya/issues/218)
* harden maya small failure paths ([972a01f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/972a01fdd9a93dfad3241bbe66897cc37ff79920))
* keep standalone skill discovery stdlib-only ([6132003](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6132003409fb7d6829b4c2103d5feb5f98dc2db6))
* **lint:** add missing maya.cmds import in phantom-skip e2e file ([35d24fd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/35d24fd3c56cf93d37fdde3ed7b53cc7dd3b3dff))
* **lint:** remove unused call import and fix import order in test_skills_round46 ([186d4f1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/186d4f12e276b703af3474f091a9585d0b94293d))
* make get_maya_version_string thread-safe with caching ([cac7828](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cac782846dd7c0f428dbd65e23487cc1b1fc1b1e))
* make get_maya_version_string thread-safe without breaking unit tests ([84de7fd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/84de7fd9a039ebf82871a5b326cbf79302fde0aa))
* **maya:** commandPort hygiene and timeout_hint_secs in dispatcher ([#249](https://github.com/dcc-mcp/dcc-mcp-maya/issues/249)) ([c866f8a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c866f8aa6cf6368da06d1d57b98bfcaf88434ccf))
* **maya:** delegate gateway election to sidecar when SIDECAR=1 ([24639e4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/24639e4b295794a25a7b6b153b567752682bbf88))
* optimize maya affinity compatibility ([fc2e574](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fc2e574482c9b65362492d622273363d227f204c))
* **packaging:** add README.txt fallback in assemble_mod when file not in git checkout ([cf61cc0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cf61cc055b2a1e4ccec7050bcc13a488a9c677f1))
* **packaging:** add README.txt to git tracking (was excluded by *.txt in .gitignore) ([a90ac8e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a90ac8e2dd6633703fc80d68e4b16d208cca25f2))
* **packaging:** ensure packaged .mod module works in Maya standalone/batch mode ([b36f689](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b36f689eab0c07750124dce96501d21455e17921))
* **packaging:** replace pip download with PyPI JSON API for cross-platform wheel retrieval ([9331ca3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9331ca3e2d6e5c91c14aeccd46d250a25254914e))
* **packaging:** replace pip download with PyPI JSON API for cross-platform wheel retrieval ([85ca7c8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/85ca7c83e0c358f5b18fd84a93646a915f308a09))
* **plugin:** defer startup via evalDeferred when autoloaded in interactive Maya ([7653020](https://github.com/dcc-mcp/dcc-mcp-maya/commit/765302045e3a97fda83ceb5c103f08df5c033187))
* **plugin:** disable Maya AutoSave for the duration of MCP session ([9d7b836](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9d7b836c6490f90f00585777d679d41074488124))
* **plugin:** export DCC_MCP_PYTHON_EXECUTABLE / init snippet before server start ([2f57c4e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2f57c4ea124a9054f6b071abaebdf826cb5b6d05)), closes [#63](https://github.com/dcc-mcp/dcc-mcp-maya/issues/63)
* **plugin:** guard sidecar spawn when handle still set ([e842703](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e8427031444704d4711f9229ca35ac915429c8f1))
* **plugin:** OpenAPI docs uses instance URL, Admin uses gateway URL ([db93dc3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/db93dc3e5d38703056bb34fb74bdd03444e01a87))
* **plugin:** robust cleanup in uninitializePlugin + stale instance warning ([#130](https://github.com/dcc-mcp/dcc-mcp-maya/issues/130)) ([d993e11](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d993e1126dafbf1b44224858137e1d782de2c507))
* **plugin:** stop sidecar on Restart MCP Server ([7bc41f2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/7bc41f2aa325935d6389486ecce41a8f39786ea2))
* **plugin:** suppress commandPort security warning at startup ([#148](https://github.com/dcc-mcp/dcc-mcp-maya/issues/148)) ([14375aa](https://github.com/dcc-mcp/dcc-mcp-maya/commit/14375aad9dd462d56779e0610815b387b710f022))
* **plugin:** unify sidecar + in-process FileRegistry directory (split-brain gateway election) ([2a916eb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2a916eba67a231566f3b231c80024dc0483b5eeb))
* **plugin:** use gateway URL for OpenAPI docs and Admin panel ([16b1f21](https://github.com/dcc-mcp/dcc-mcp-maya/commit/16b1f21f2090cdc1fd6ec79dd345388cb4ce99aa))
* **plugin:** use maya.api.OpenMaya (API 2.0) to resolve MFnPlugin AttributeError ([4653cd3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4653cd3c7e776ba0d6d4782ab4fe13e4786bcd4e))
* prepare standalone skill metadata overrides ([bbb2144](https://github.com/dcc-mcp/dcc-mcp-maya/commit/bbb21442675873a389bb8a90a0c5b9a1a2d73f0e))
* prune Maya log files on startup ([#207](https://github.com/dcc-mcp/dcc-mcp-maya/issues/207)) ([d8d621b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d8d621b36a64b7cc72b0902ac88bb1d373c5fa60))
* **pyexec:** auto-correct DCC_MCP_PYTHON_EXECUTABLE when set to a GUI binary ([#129](https://github.com/dcc-mcp/dcc-mcp-maya/issues/129)) ([ae1c74f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ae1c74f9625cb92ff98c14ce0e262e0217442b18))
* quiet maya ci metadata warnings ([7ee7b66](https://github.com/dcc-mcp/dcc-mcp-maya/commit/7ee7b663847dc64aa4a3e317e5c08eb549c81303))
* **release:** add workflow_dispatch input for manual build-mod; fix Python 3.14-&gt;3.12 ([69c10d1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/69c10d1befc4b79caf0d868e9331cf43ed7de1f8))
* **release:** use inputs.tag_name as fallback for version/tag in manual workflow dispatch ([60cea92](https://github.com/dcc-mcp/dcc-mcp-maya/commit/60cea920710d50dfd5f0d7fae9e848ebede842a3))
* **release:** use PERSONAL_ACCESS_TOKEN for release-please PR creation ([#16](https://github.com/dcc-mcp/dcc-mcp-maya/issues/16)) ([ed795a8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ed795a8608539111e69c1a0d5c7959eddef8598a))
* Remove unused imports and blank line whitespace ([4b7e6ef](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4b7e6eff83322fff3cf1ad98b543137e7e3688f1))
* **render:** capture_viewport falls back to off-screen render ([#152](https://github.com/dcc-mcp/dcc-mcp-maya/issues/152)) ([a7191c1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a7191c1323f8d9ca5983842b554f69e4266c4ccd))
* require core 0.17.23 safe tool names ([13f3cf8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/13f3cf8d83dd7b4e19f379c5431d01a3967e1ee8))
* resolve CI failures and clean up repo ([eb68c2d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/eb68c2da7fce5ca879cbe5daa6bae4ea807083e0))
* resolve ci failures for core 0.17.6 ([0b1e34f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0b1e34fd23b094b4123d397b53742955a5c38891))
* resolve F401 lint errors in __init__.py and _skill_loader.py ([13fcbf8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/13fcbf8aa44a620f4649bf8966cf1c7987ea338e))
* restore standalone skill affinity overrides ([d58fd09](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d58fd09dc213fce87e5ffd5b6a363ed8f12a6103))
* **safe-session:** remove cmds.* dialog monkey-patch (crashes Maya on file new / Arnold) ([3b88ee7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3b88ee77be0ab2dccf34175110e0b2ab2daa3004))
* **scripting:** cooperative defer cancellation + native stdout capture ([#151](https://github.com/dcc-mcp/dcc-mcp-maya/issues/151), [#153](https://github.com/dcc-mcp/dcc-mcp-maya/issues/153)) ([fb04a8f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fb04a8f44e3aa9d995ff62b5bc00579a75f6e492))
* **scripting:** wire minimal skill handlers after load ([cf94be7](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cf94be7a0a0db1cb888eb543e96caff02ddb5f99))
* serialize mayapy standalone dispatch ([1ebabec](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1ebabec7f51bead3d9814a978a5875f46e07491b))
* serialize standalone maya dispatch globally ([8dd10cd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8dd10cd1b5022f26bb038e8f70eb53b59e65870d))
* **server:** clear job_storage_path when empty string disables persistence ([178df6c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/178df6cce8370ab7436dea1c463e062392cf29d7))
* **server:** correctly call main(**params) in in-process executor ([#108](https://github.com/dcc-mcp/dcc-mcp-maya/issues/108)) ([6f50992](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6f5099211708c57db2e0b30a66f1eccd5e432be1))
* **server:** pass DccServerOptions with options= keyword ([6f6f3a9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6f6f3a9930087d911036268342c3acb5fce871e2))
* **server:** restore module-level _server_instance for plugin compatibility ([3a618dd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/3a618dd58d133f111291a8eabe6f3e250f459b52))
* **server:** use core hotreload API in start_server register_builtins=True branch ([8784a59](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8784a59020a4aa95a4467cc543ad894095a9c2dc))
* **server:** wire in-process executor on dispatcher attach ([#142](https://github.com/dcc-mcp/dcc-mcp-maya/issues/142)) ([597793f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/597793f0304950ac81884976785d5a98ee815d47))
* **server:** wire in-process executor on dispatcher attach ([#142](https://github.com/dcc-mcp/dcc-mcp-maya/issues/142)) ([d66f1b4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d66f1b49e15afffd363abe54b19137b359458583))
* set non-core tool groups to default_active: false for progressive exposure ([82d1c0f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/82d1c0f4c094b3ee5460b21a86d43986cfe68180))
* **sidecar:** route qtserver dispatch through execute_in_process so affinity is respected ([9856983](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9856983a5a1ddc41146fe886afabfaf6e4260aa7))
* simplify maya affinity manifests ([5b7c78f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5b7c78f7043170de1f15c416a2f9aa6ce7dce17f))
* **skills:** deduplicate bundled skill ownership ([#232](https://github.com/dcc-mcp/dcc-mcp-maya/issues/232)) ([dcb4cda](https://github.com/dcc-mcp/dcc-mcp-maya/commit/dcb4cda7e5fa9b3d9fbc8bbdae03d00b9031bee9))
* **skills:** normalize execute_python/execute_mel params + capture stdout ([#150](https://github.com/dcc-mcp/dcc-mcp-maya/issues/150), [#151](https://github.com/dcc-mcp/dcc-mcp-maya/issues/151), [#153](https://github.com/dcc-mcp/dcc-mcp-maya/issues/153)) ([4c0eb7e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4c0eb7e00717e0b3074305ceb11cafb4f1fd62f8))
* Skip get_capabilities tests until method is implemented ([fb4e626](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fb4e6264f3a97a00157d038b902df4434ae9b1dc))
* Skip test_skills_round44 when DccCapabilities unavailable ([c743c6c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c743c6cedacc23d93e5a81c563a80fcc88573cb1))
* skip unsafe mayapy shutdown hook ([40a8a56](https://github.com/dcc-mcp/dcc-mcp-maya/commit/40a8a56745e24698082af37d00bdfd9ee33b163f))
* stabilize ci with core 0.17.6 ([da1a7b6](https://github.com/dcc-mcp/dcc-mcp-maya/commit/da1a7b68a6bd837267925e8f1a94ad98381f7c12))
* stabilize dispatcher CI coverage ([cb76377](https://github.com/dcc-mcp/dcc-mcp-maya/commit/cb763774386df978d379db0856f9213c363ed7e6))
* stabilize Maya CI against dcc-mcp-core 0.15.9 ([9a5b575](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9a5b57564d6ccb6c9fd3adcd02a6a6f4c600cff9))
* stabilize Maya MCP execution and discovery ([2e95e37](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2e95e372539f2e7d54b5ef749ad167b5cb9d62f7))
* stabilize Maya standalone E2E on core 0.15.9 ([9459c6e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9459c6e8e617538ae5300094ef855c7b0b798cb0))
* stabilize mayapy ci execution ([6cb4c79](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6cb4c79cbc94dd0ebcfaeafbe1b5ef476302d425))
* support core dispatch in standalone maya ([59e5d69](https://github.com/dcc-mcp/dcc-mcp-maya/commit/59e5d69bb4d65bd3b77ff3e5d4c4d0f0232eb3a8))
* suppress Maya crash reporter when opted in ([e91cbb4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e91cbb47d480d597d7b6385124f3beec8483c3d2))
* surface maya recovery dialogs ([0c38ee6](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0c38ee688386ea7372c5520b5e3bf0a44f89fe31))
* sync release-please manifest to 0.5.0 after manual version bump ([18da4c1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/18da4c1f6c8b0e5950775be4de729f73478f44e4))
* sync release-please manifest to 0.5.0 after manual version bump ([00795ad](https://github.com/dcc-mcp/dcc-mcp-maya/commit/00795ad519a768fda22896ac8f5679ce70c360a2))
* **test:** force ImportError in test_with_maya_import_error via patch.dict ([05d0278](https://github.com/dcc-mcp/dcc-mcp-maya/commit/05d02785b69bb0c9fd7796ce8b330db39d7704b3))
* **tests:** fix Python 3.7 compat and lint in test_skills_round45 ([e88d0f4](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e88d0f4a5ae87d842b77b3dbc3cd71095c780b41))
* **tests:** make search_skills mock assertions Python 3.7 compatible ([d197ece](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d197ecede363906a3aa01c4e7e7efaf2029a3688))
* **tests:** relax maya-scene tool assertion for progressive loading ([#71](https://github.com/dcc-mcp/dcc-mcp-maya/issues/71)) ([d044ee8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d044ee8a8eb61a3556fcce066a4dc869a1695eca))
* **tests:** relax tool assertions for progressive skill loading ([#77](https://github.com/dcc-mcp/dcc-mcp-maya/issues/77)) ([0e773ef](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0e773ef5ef5ff444d105f4a8235ca086bdcd34be))
* **tests:** update E2E assertions for bare tool names (dcc-mcp-core 0.14.1+) ([ea5ff30](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ea5ff30a089df50acf406bbd30adc863809fdbb3))
* **tests:** use tuple indexing for mock.call kwargs on Python 3.7 ([4152a20](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4152a204e5ccd3a103385603dfb76e6eca70de3a))
* **test:** update e2e test for progressive skill/group loading ([17f41c8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/17f41c816e4e9bd3aa6a7809e744696950884ef6))
* **test:** update E2E tool name assertions for core 0.13+ naming convention ([dbf54fb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/dbf54fb93b508c333649a3aebb994208f4a84e9b))
* **test:** update test_skills_round34 for ToolAnnotations/SkillGroup SKILL.md format ([04be232](https://github.com/dcc-mcp/dcc-mcp-maya/commit/04be2320bf1f9dc0bddd6e292ab8ceb0479b7423))
* **test:** update tool name assertions for core 0.13+ naming convention ([e4ed560](https://github.com/dcc-mcp/dcc-mcp-maya/commit/e4ed560bb92752f5c5ff64df7ed2805cb9ca7eb0))
* **test:** use correct param name for activate_tool_group ([18c8ddb](https://github.com/dcc-mcp/dcc-mcp-maya/commit/18c8ddb89dc28dd69b07851df131502bfbfad049))
* update justfile to use create_skill_server (renamed in core 0.13+) ([#74](https://github.com/dcc-mcp/dcc-mcp-maya/issues/74)) ([13eb584](https://github.com/dcc-mcp/dcc-mcp-maya/commit/13eb584159f21f168445e4c27b859cee7b59824c))
* update skill schema fields and render survival coverage ([d3ff9a3](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d3ff9a3f1fdd5e03699234d71dbf54062d3ed1e5))
* Upgrade upload-artifact to v4 ([43dc989](https://github.com/dcc-mcp/dcc-mcp-maya/commit/43dc98939397321423462c56dec232fc03c3d498))
* use core 0.17.31 skill object api ([511d121](https://github.com/dcc-mcp/dcc-mcp-maya/commit/511d121d5f824ecf19eae04e24558e1e2ce8edcf))
* use core skill load transforms ([61d2cd0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/61d2cd063a6cce823e3b3ecdba7eca490452bda8))
* use core skill object loading for standalone affinity ([fec06db](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fec06dbfbe025cc6fce77362231484a0f6b06300))
* **version-probe:** avoid cmds.about off main thread ([a15839f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a15839f40b8a96537f7313daeadd08a70fe09866))


### Performance Improvements

* **maya-scene:** reduce get_scene_info polling cost ([699738b](https://github.com/dcc-mcp/dcc-mcp-maya/commit/699738b272e2357442f71a124b2139366a9db837))


### Code Refactoring

* align Maya adapter with core contracts ([56e520c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/56e520cbf7d3a82ab3ddb6200cd5c30d1ac8eeac))
* align with dcc-mcp-core 0.13 API ([11b2e54](https://github.com/dcc-mcp/dcc-mcp-maya/commit/11b2e54e641dc45242cffb5ac3afb051419862d8))
* **api:** fix Python 3.7 type annotations; refactor 14 skill scripts to use validate_node_exists/batch_validate_nodes; add test_skills_round26 (61 tests) ([f566c19](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f566c19d1945101bcc32d7144d001ac186fb5ec2))
* **api:** replace hand-written objExists guards with validate_node_exists/batch_validate_nodes in maya-attributes, maya-scene, maya-uv-ops, maya-constraints, maya-materials (34 files, 36 objExists removed); add test_skills_round27 (42 tests) ([6eacdee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6eacdeee65a0ee8012ce3d0230206d833e948805))
* **dispatcher:** adopt core HostUiDispatcherBase for Maya UI thread ([b7e4aa5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b7e4aa5e75a56b8f7578866851f1fa749489e998))
* **dispatcher:** split dispatcher.py into a dispatcher/ directory module ([#131](https://github.com/dcc-mcp/dcc-mcp-maya/issues/131)) ([a2d6c7c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a2d6c7c398011b36f30f7e401b07b60b71c57540))
* narrow typed output exception handling ([6ffdd21](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6ffdd21065a120f27409f36df0558a5a628350b9))
* **packaging:** generate .mod file at install time from module-info.json ([333a665](https://github.com/dcc-mcp/dcc-mcp-maya/commit/333a665297ec61d00530ef29f24d3ad57d828738))
* **packaging:** rewrite install scripts and add portable/pipeline ZIP variants ([c01cda5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c01cda55444ebd59cdcf17bb5e97e9e70b310ab9))
* **plugin:** add maya_useNewAPI(); simplify to direct API 2.0 import ([30204b8](https://github.com/dcc-mcp/dcc-mcp-maya/commit/30204b8b42b650dc2019e847448be3ed170fe280))
* reduce bundled skills from 64 to 12 core pipeline skills ([2c57f0d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/2c57f0d212140f6fff23a228d6fd1660e4308763))
* remove legacy gateway toggles and align scripting surface ([4933a04](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4933a041d5e3b208fd402d2200c9eac9285f5f69))
* **safe-session:** remove _safe_session module entirely ([c9bfb5c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c9bfb5c41c53e880e0b3c8ee8f26a173eb6d4a41))
* **server:** migrate to create_skill_manager API + remove dead executor code ([#23](https://github.com/dcc-mcp/dcc-mcp-maya/issues/23)) ([f0e14da](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f0e14da94d021b5fc0ebb110bf9405a39bd07c4f))
* **server:** split MayaMcpServer per SRP into env / executor / loader / probe / transport modules ([#133](https://github.com/dcc-mcp/dcc-mcp-maya/issues/133)) ([58043dc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/58043dc8a4223e08f9fbc35baf02afe0ace26a11))
* **skills:** bulk migrate 136 scripts from cmds.objExists to validate_node_exists; add test_skills_round29 (25 tests) ([c0a4bab](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c0a4babd00bee1ca115b9353aa9c94ce6a709f95))
* **skills:** migrate 18 cmds.objExists guards to validate_node_exists; add test_skills_round31 (70 tests); fix ruff E741 in test_round30 ([0ca9756](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0ca9756a3a5644549dbc4e0067c47e93e55fe539))
* **skills:** migrate 26 list-comp cmds.objExists to batch_validate_nodes; add test_skills_round32 (76 tests) ([951c3bf](https://github.com/dcc-mcp/dcc-mcp-maya/commit/951c3bfdde3bacb628aaaafa114fc512e8c29066))
* **skills:** migrate 44 cmds.objExists guards to validate_node_exists/batch_validate_nodes; add test_skills_round30 (36 tests) ([0b665cd](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0b665cdd265ff05fdf0ec83c8689b2634320ab6f))
* **skills:** migrate all 369 skill scripts to dcc_mcp_maya.api ([c4a4552](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c4a4552dd1d55c4a85d9616064b0f90001eaeeb3))
* **skills:** migrate all skills to sibling-file pattern (dcc-mcp-core [#356](https://github.com/dcc-mcp/dcc-mcp-maya/issues/356)) ([#90](https://github.com/dcc-mcp/dcc-mcp-maya/issues/90)) ([2598538](https://github.com/dcc-mcp/dcc-mcp-maya/commit/259853848cfb71aa17261aa01e83b43dfabef6c2))
* **skills:** migrate maya-mash, maya-selection, maya-xgen 15 scripts to skill_entry style; update test_skills_round13 for new API; add test_skills_round28 (49 tests) ([d494184](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d494184e7591622612e0a8d6d569f4526c5049bb))
* split Maya registration into phases ([#208](https://github.com/dcc-mcp/dcc-mcp-maya/issues/208)) ([ac686c0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ac686c09783b3d5066d0946efba60c410f50bf94))
* split standalone e2e scenarios ([fda8c59](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fda8c59495c6428985c1f3fbf0e34237f81b825a))
* **test:** split progressive-loading test into two focused tests ([8483640](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8483640da4d1382c01db2c8c872ac8d736bd3a20))
* use core sidecar dispatchers ([b11a1cc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b11a1ccc79dbfacb9a8cad337fb4c5b5bc5ac7b5))
* use DccServerBase from dcc-mcp-core ([#54](https://github.com/dcc-mcp/dcc-mcp-maya/issues/54)) ([906779d](https://github.com/dcc-mcp/dcc-mcp-maya/commit/906779d84d931755dd7838e236d8f2348e3df6b1))


### Documentation

* add AI-friendly documentation and fix VitePress navigation ([a3c7ac0](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a3c7ac0701ee6bbd0097567e1a960563dca43a6c))
* add local docs link check ([0171503](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0171503fd08f667d1278a01956bb4859904f1c54))
* add README status badges ([4deb7b9](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4deb7b90aa8e08bae7798f6e1ce5ce1f3ac6c1d9))
* add standalone mayapy guide ([04bbeee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/04bbeee27e04470bc40edf0b702b1d3eb4c1b79c))
* **advanced:** document defer=True long-running script workflow ([#153](https://github.com/dcc-mcp/dcc-mcp-maya/issues/153)) ([927471c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/927471c0819fbe0d866fb8b24d37fc34f70a390e))
* **agents:** link upstream dcc-mcp-core llms.txt as authoritative API reference ([#134](https://github.com/dcc-mcp/dcc-mcp-maya/issues/134)) ([6f285ee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6f285eebc32c3f13bdace24eaf638b3d2b4297a3))
* clarify sidecar as default runtime ([1570be2](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1570be27b38c853b324f5dd1022eae8cd468906b))
* clean agent entry docs ([5baf5ea](https://github.com/dcc-mcp/dcc-mcp-maya/commit/5baf5ea2fbb9d7fb4d3dcbe0b555dbcf04bad014))
* document bundled skills, IPC diagnostics, and include_bundled param ([ce01865](https://github.com/dcc-mcp/dcc-mcp-maya/commit/ce018656d5a5950f7e88c1af02a655619bf7138c))
* document rez skill paths ([d28ef58](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d28ef58e32753e3a8104653ce268ea70d36647fc))
* **env:** document DCC_MCP_MAYA_EXCLUDE_STUBS_FROM_TOOLS_LIST ([#238](https://github.com/dcc-mcp/dcc-mcp-maya/issues/238)) ([48af9ea](https://github.com/dcc-mcp/dcc-mcp-maya/commit/48af9ea904b60e082bf0aeb04a8639c32f2ae665))
* fix core dependency version inconsistency ([633a9be](https://github.com/dcc-mcp/dcc-mcp-maya/commit/633a9be7413bc83c6aa993698ebee96a79d7cd84))
* fix core dependency version inconsistency in llms.txt and llms-full.txt ([9f39a09](https://github.com/dcc-mcp/dcc-mcp-maya/commit/9f39a0978dca92760bb7b090544b0ab6c8135c46))
* fix tool/skill count errors and add README_zh.md ([6bcca3f](https://github.com/dcc-mcp/dcc-mcp-maya/commit/6bcca3f15a407647cb33b32d2d5cc08652da570a))
* fix tool/skill count errors and add README_zh.md ([33c609c](https://github.com/dcc-mcp/dcc-mcp-maya/commit/33c609cf7294a86299b293243ed15e23d737e645))
* fix VitePress AGENTS links ([09e3021](https://github.com/dcc-mcp/dcc-mcp-maya/commit/09e3021801e0ab10b0b939fd6d6d9650162c3711))
* improve Maya install guide ([75cd78a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/75cd78ad284ddb3d1277101efb8cb420e3d5f13a))
* **maya:** P0-P2 token path, FBX contract, bulk workflow ([be1ca96](https://github.com/dcc-mcp/dcc-mcp-maya/commit/be1ca96d4105c1b6951bc00403a1ccb4afde05f0))
* mention agent setup in quick start ([b468fee](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b468fee25494f90d5f7ce67e01ab5bcf3de82e85))
* mirror testing strategy in zh ([20578d5](https://github.com/dcc-mcp/dcc-mcp-maya/commit/20578d5b0c2caeca7b844b5c98dc7b4f87105bc2))
* multi-Maya-instance deployment on a single workstation ([#88](https://github.com/dcc-mcp/dcc-mcp-maya/issues/88)) ([#92](https://github.com/dcc-mcp/dcc-mcp-maya/issues/92)) ([297aa02](https://github.com/dcc-mcp/dcc-mcp-maya/commit/297aa029df57a1ce05ebb8356df1a2aa720f385d))
* point AGENTS to upstream VRS gateway replay traces ([b1c5bba](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b1c5bba6e5712b8129f60809e5a639f2730b5892))
* point AGENTS to upstream VRS gateway replay traces ([944cd70](https://github.com/dcc-mcp/dcc-mcp-maya/commit/944cd701e8143775ddc5d226483e9dc7b15d9888))
* refresh readme architecture ([a3f46ba](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a3f46ba631b5a3d334a0117dff67a7b1c68f3116))
* remove stale skill_executor references; fix plugin path in AGENTS ([48ef104](https://github.com/dcc-mcp/dcc-mcp-maya/commit/48ef10462e54a07d4e9dc70da167c44f280464e5))
* **skills:** warn about rigidBody dynamics crashes in execute_python ([8e3ebf1](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8e3ebf1937940722e749a4643c3307992100c8d5))
* update architecture documentation ([d243669](https://github.com/dcc-mcp/dcc-mcp-maya/commit/d243669a11f8677e622ddca306873327d9927852))
* update docs site with adapter/scene/snapshot API pages and additional guides ([c8d58f6](https://github.com/dcc-mcp/dcc-mcp-maya/commit/c8d58f68dd8697dc0f9a9524877088d3ec112a61))
* update skill count from 64 to 12 packages (73 scripts) ([8896a25](https://github.com/dcc-mcp/dcc-mcp-maya/commit/8896a25edd60e80c6d598a951ca74244b88de710))
* update skill count from 64 to 12 packages (73 scripts) ([#141](https://github.com/dcc-mcp/dcc-mcp-maya/issues/141)) ([0b4c749](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0b4c749e8a1a00066dd9d713c509d2171ed70f69))
* update version to 0.2.20 and add Rust-backed dispatcher documentation ([f7416fc](https://github.com/dcc-mcp/dcc-mcp-maya/commit/f7416fcae2444ec7b6a581bd1a07b3a5b1851954))
* update version to 0.2.20 and add Rust-backed dispatcher documentation ([fcd2303](https://github.com/dcc-mcp/dcc-mcp-maya/commit/fcd23036cdfad7d260cce4d4311772335d714d45))
* use github links for agent setup ([54d4f13](https://github.com/dcc-mcp/dcc-mcp-maya/commit/54d4f13a676261f6791875088927fbc524d5779e))

## [0.4.3](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.4.2...v0.4.3) (2026-06-05)


### Features

* **maya-render:** add background render_frame tool ([0e47b08](https://github.com/dcc-mcp/dcc-mcp-maya/commit/0e47b0871129d79779a362fa57b0986fe7a45a7a))
* **maya-render:** add debug capture workflows ([91a0a85](https://github.com/dcc-mcp/dcc-mcp-maya/commit/91a0a85cf6050217c4e86bb622f7328d8e28f01d))
* **maya-render:** promote debug capture workflows ([670468a](https://github.com/dcc-mcp/dcc-mcp-maya/commit/670468ae114ced5919f996c1afd58b61f3c46cd6))
* **maya:** add agent compatibility helpers ([4b2dc16](https://github.com/dcc-mcp/dcc-mcp-maya/commit/4b2dc16600c00319e0315bcf26c8053b070e852d))
* **regression:** add strict skill-only Maya performance regression suite ([b8db771](https://github.com/dcc-mcp/dcc-mcp-maya/commit/b8db771d719c277e6d39cf0d24dcd803bc788646))


### Bug Fixes

* **ci:** apply ruff format to strict skill-only regression files ([a860f36](https://github.com/dcc-mcp/dcc-mcp-maya/commit/a860f363113a80d5a665b3a8380b541bf2bfa73f))
* **ci:** resolve lint errors, Python 3.7 compat, and missing ZH docs ([1c0b44e](https://github.com/dcc-mcp/dcc-mcp-maya/commit/1c0b44ee65f07376277588b70b7abaf4a37d77d4))


## [0.4.2](https://github.com/dcc-mcp/dcc-mcp-maya/compare/v0.4.1...v0.4.2) (2026-06-03)


### Features

* **sidecar:** use core launch lifecycle contract ([872b7ac](https://github.com/dcc-mcp/dcc-mcp-maya/commit/872b7acc5918c947df1f5b8d4f3282edcaf31ff3))

## [0.4.1](https://github.com/loonghao/dcc-mcp-maya/compare/v0.4.0...v0.4.1) (2026-06-01)


### Bug Fixes

* **e2e:** phantom skill cleanup, Alembic export, MayaOutputCapture opt-in ([bcdebe2](https://github.com/loonghao/dcc-mcp-maya/commit/bcdebe27bc99b7e27b3d0f44ed3066b2fe701836))
* **e2e:** phantom skill cleanup, Alembic export, MayaOutputCapture opt-in ([688bedf](https://github.com/loonghao/dcc-mcp-maya/commit/688bedf024fa9cb6e25a82c1cc0f962683d54cb9))
* **lint:** add missing maya.cmds import in phantom-skip e2e file ([35d24fd](https://github.com/loonghao/dcc-mcp-maya/commit/35d24fd3c56cf93d37fdde3ed7b53cc7dd3b3dff))


### Performance Improvements

* **maya-scene:** reduce get_scene_info polling cost ([699738b](https://github.com/loonghao/dcc-mcp-maya/commit/699738b272e2357442f71a124b2139366a9db837))


### Documentation

* clean agent entry docs ([5baf5ea](https://github.com/loonghao/dcc-mcp-maya/commit/5baf5ea2fbb9d7fb4d3dcbe0b555dbcf04bad014))

## [0.4.0](https://github.com/loonghao/dcc-mcp-maya/compare/v0.3.9...v0.4.0) (2026-05-30)


### ⚠ BREAKING CHANGES

* Removes dcc-mcp-ipc and fastmcp dependencies. The MCP server now runs directly inside Maya using dcc-mcp-core's McpHttpServer (MCP 2025-03-26 Streamable HTTP spec).

### Features

* add agent setup skill ([8fca6e1](https://github.com/loonghao/dcc-mcp-maya/commit/8fca6e1b75e26b355d30982c9c6c6170575f9916))
* add defaults block to all skill tools.yaml files ([3184be5](https://github.com/loonghao/dcc-mcp-maya/commit/3184be545b5acfa7ae433e0b2482efe0174e4fa3))
* add maya dev artifacts and node refs ([58662fe](https://github.com/loonghao/dcc-mcp-maya/commit/58662fe6e2cebb1d0ef05e6caf5c638cfb58cf6d))
* add maya dev assistant skill ([b6db806](https://github.com/loonghao/dcc-mcp-maya/commit/b6db806de0ab0b09f29fe1b81152afffd97643f4))
* add maya-link/maya-unlink/maya-dev recipes for local development ([c043af9](https://github.com/loonghao/dcc-mcp-maya/commit/c043af9c61461b1a01313fa83c95c7decacacbd2))
* add minimal-mode default tool surface with progressive loading ([#80](https://github.com/loonghao/dcc-mcp-maya/issues/80)) ([a4b8034](https://github.com/loonghao/dcc-mcp-maya/commit/a4b8034bc452184d1d62d71b8a4a0bbd172602a1))
* add skill discovery API, search-hint fields, and test rounds 35-40 ([ec04b4a](https://github.com/loonghao/dcc-mcp-maya/commit/ec04b4a290ac001c266d5dcc95aca3174265521a))
* add SKILL.md lint checker, fix merge conflicts, add pyyaml dev dep ([26c20ba](https://github.com/loonghao/dcc-mcp-maya/commit/26c20bad4c491625bd894f035e581b24a261c6d6))
* adopt core host dispatcher for Maya skills ([#177](https://github.com/loonghao/dcc-mcp-maya/issues/177)) ([c826faa](https://github.com/loonghao/dcc-mcp-maya/commit/c826faa1ca3ddbff2f0e6fb4f4b08fa796a5047e)), closes [#136](https://github.com/loonghao/dcc-mcp-maya/issues/136) [#173](https://github.com/loonghao/dcc-mcp-maya/issues/173) [#176](https://github.com/loonghao/dcc-mcp-maya/issues/176)
* **api:** add batch_validate_nodes, require_any_param, get_param_list helpers; refactor skinning-utils to use validate_node_exists ([5510a1b](https://github.com/loonghao/dcc-mcp-maya/commit/5510a1b46a12c82e29ad6769f9ff30cbc24243da))
* **api:** add dcc_mcp_maya.api — unified skill authoring helpers ([24ff160](https://github.com/loonghao/dcc-mcp-maya/commit/24ff1602920405f3a119e6c7318a4c7c6398f514))
* **api:** add ensure_valid_name, build_context_dict, cross-DCC model helpers; feat(test): add conftest load_and_call helpers + test_skills_round10 (90 tests) ([ff6e8e2](https://github.com/loonghao/dcc-mcp-maya/commit/ff6e8e2e2b1f286b5f8395833be10d41f50f1db1))
* **api:** add require_param, validate_node_exists, validate_node_type helpers; add prompt= to all 172 skill scripts ([eb5387f](https://github.com/loonghao/dcc-mcp-maya/commit/eb5387f2839ae411553fd3bb5d41e6ed28cbcb0d))
* **api:** emit maya_warning on Arnold fallback in create_hdri_dome and create_render_pass; add test_skills_round42 (27 tests) ([6ac6ed4](https://github.com/loonghao/dcc-mcp-maya/commit/6ac6ed41dfbdf71eadfaedba47a49f27e3303544))
* **api:** emit maya_warning on Arnold fallback in load_hdri; achieve 100% coverage (test_skills_round41) ([45c4f2e](https://github.com/loonghao/dcc-mcp-maya/commit/45c4f2e980c657379101aed643f4564741bc1348))
* **capabilities:** add DccCapabilities module, server.get_capabilities(), get_frame_range skill; fix test_round41 port conflict; add test_skills_round44 (47 tests) ([7081b96](https://github.com/loonghao/dcc-mcp-maya/commit/7081b96c5b53fe1a364a6b7861eb68dac5bcdad8))
* **capability:** publish unloaded skills in capability manifest ([#178](https://github.com/loonghao/dcc-mcp-maya/issues/178)) ([2b66124](https://github.com/loonghao/dcc-mcp-maya/commit/2b661243ad9870069e0abae0de78a7c931b040cc)), closes [#174](https://github.com/loonghao/dcc-mcp-maya/issues/174)
* **ci:** add Maya .mod module distribution with offline packaging ([ecdf1b5](https://github.com/loonghao/dcc-mcp-maya/commit/ecdf1b5218855238fdf3820c2cb5cbbfa1921efa))
* **core-0.14.22:** wire tool_exposure + cursor-safe names, typed output helper ([#172](https://github.com/loonghao/dcc-mcp-maya/issues/172)) ([bf1f617](https://github.com/loonghao/dcc-mcp-maya/commit/bf1f61769fead1c64a1c1af05d149e1b514dea31))
* **dispatcher:** add MayaUiDispatcher + MayaUiPump + MayaStandaloneDispatcher ([2d1c869](https://github.com/loonghao/dcc-mcp-maya/commit/2d1c8695f780cd3f64c5058707e2e54768f0f961)), closes [#66](https://github.com/loonghao/dcc-mcp-maya/issues/66)
* **dispatcher:** add submit_async_callable + gateway integration tests ([#85](https://github.com/loonghao/dcc-mcp-maya/issues/85) [#86](https://github.com/loonghao/dcc-mcp-maya/issues/86) [#88](https://github.com/loonghao/dcc-mcp-maya/issues/88)) ([62cb6dc](https://github.com/loonghao/dcc-mcp-maya/commit/62cb6dc0a65f5e9515ab04b341a241b6c7d3a267))
* **dispatcher:** cooperative cancellation + pump overrun stats ([#85](https://github.com/loonghao/dcc-mcp-maya/issues/85)) ([0be12e1](https://github.com/loonghao/dcc-mcp-maya/commit/0be12e1e8bc0fe9bb9623633d24ae101ce37764c))
* **docker:** Add Docker-based multi-version Maya testing support ([39a757b](https://github.com/loonghao/dcc-mcp-maya/commit/39a757bccc7b253d66578ba3d7f7c66ea6cf160e))
* **execute_python:** auto-marshal user code onto Maya's main thread ([e741a3c](https://github.com/loonghao/dcc-mcp-maya/commit/e741a3c5678553263136583c2696218bba93e3dc))
* **execute_python:** single-writer queue for concurrent main-thread marshalling ([edcbd49](https://github.com/loonghao/dcc-mcp-maya/commit/edcbd497a24a15f5e18d3553fce22a6d908c94ef))
* **executor:** universal main-thread safety net + affinity field enforcement ([06f6a92](https://github.com/loonghao/dcc-mcp-maya/commit/06f6a923ac06f28ba1f653e960e8c443602ea63a))
* expand maya atomic skills ([85a17fd](https://github.com/loonghao/dcc-mcp-maya/commit/85a17fda370044e18b0439b92eb7bc44b0952747))
* finalize maya-dev tooling ([aaba1f2](https://github.com/loonghao/dcc-mcp-maya/commit/aaba1f2c88fab6de080108430a61565877a0a230))
* **gateway:** compact capability manifest + context snapshot ([#163](https://github.com/loonghao/dcc-mcp-maya/issues/163), [#164](https://github.com/loonghao/dcc-mcp-maya/issues/164), [#165](https://github.com/loonghao/dcc-mcp-maya/issues/165)) ([#166](https://github.com/loonghao/dcc-mcp-maya/issues/166)) ([a04158f](https://github.com/loonghao/dcc-mcp-maya/commit/a04158ffff8902c98763f113d4080944fea19437))
* **hotreload:** automatic skill hot-reload without server restart ([39adb42](https://github.com/loonghao/dcc-mcp-maya/commit/39adb4287cc64698c5fde7a4d6b4b9546d1bd9b7))
* label standalone gateway sidecars ([3b1d03e](https://github.com/loonghao/dcc-mcp-maya/commit/3b1d03e3b190eb6281bc7c5a92a439fc3573e3f1))
* migrate to release-please for automated versioning and PyPI publish ([#13](https://github.com/loonghao/dcc-mcp-maya/issues/13)) ([b40acb1](https://github.com/loonghao/dcc-mcp-maya/commit/b40acb1af1a1425df0865ce6e746a8899f242001))
* normalize maya node contexts ([1cd033b](https://github.com/loonghao/dcc-mcp-maya/commit/1cd033b49d1724436b23d2f80e467b2bd94899de))
* **plugin:** default gateway mode + non-blocking restart + startup banner ([978069b](https://github.com/loonghao/dcc-mcp-maya/commit/978069b42a8caf7dad2a8a30b2052ddf8d69032a))
* **plugin:** replace MCP menu items with OpenAPI docs and Admin panel links ([86c6649](https://github.com/loonghao/dcc-mcp-maya/commit/86c6649ead2edbaf12cb72160c3f497702b5c6d4))
* **project:** wire dcc-mcp-core register_project_tools into MayaMcpServer ([#576](https://github.com/loonghao/dcc-mcp-maya/issues/576)) ([#169](https://github.com/loonghao/dcc-mcp-maya/issues/169)) ([419bfa1](https://github.com/loonghao/dcc-mcp-maya/commit/419bfa109d1200188ea8ccd581d37bba334324fb))
* publish maya-dev run check events ([4c011d8](https://github.com/loonghao/dcc-mcp-maya/commit/4c011d8e033ba40901c916797c97cb06aeda3c1a))
* **queue:** wedge detection + drain_pending + io action=drain (auto-unwedge) ([aebb08b](https://github.com/loonghao/dcc-mcp-maya/commit/aebb08b72ea09faf057f25fed389a11053c88987))
* **readiness:** wire three-state ReadinessProbe into MayaMcpServer ([#184](https://github.com/loonghao/dcc-mcp-maya/issues/184)) ([#188](https://github.com/loonghao/dcc-mcp-maya/issues/188)) ([932d8ee](https://github.com/loonghao/dcc-mcp-maya/commit/932d8ee7a26d43c56d74dd8717c09e6ab9acb0cf))
* refactor to new architecture — McpHttpServer embedded in Maya ([#8](https://github.com/loonghao/dcc-mcp-maya/issues/8)) ([dca6180](https://github.com/loonghao/dcc-mcp-maya/commit/dca618054d8dc2a841ea949bbbb75ebf36cb6286))
* **resources:** wire Maya scene + producers into core 0.15.0 ResourceRegistry ([#187](https://github.com/loonghao/dcc-mcp-maya/issues/187)) ([#190](https://github.com/loonghao/dcc-mcp-maya/issues/190)) ([8feca51](https://github.com/loonghao/dcc-mcp-maya/commit/8feca51158dda7c30ed499ceb1e30aa810583541))
* **scripting:** spill long inline execute_python to host temp file ([0cf1b59](https://github.com/loonghao/dcc-mcp-maya/commit/0cf1b5997114d6aa514e5d609f268e7465e5cc78))
* **server:** add gateway support + rename plugin to fix namespace collision ([e4733ca](https://github.com/loonghao/dcc-mcp-maya/commit/e4733ca44f695e6b6069121a9cf3e7a73ded7ab9))
* **server:** add is_skill_loaded, get_skill_info to MayaMcpServer; add test_skills_round45 (48 tests) ([cb28026](https://github.com/loonghao/dcc-mcp-maya/commit/cb28026091db66c1105d7aab4654524c6bc41015))
* **server:** auto-include dcc-mcp-core bundled skills by default ([1318bc7](https://github.com/loonghao/dcc-mcp-maya/commit/1318bc7968d8d52c6ceaf6b35f2b0902cc0dfb88))
* **server:** DCC_MCP_MAYA_STRICT_SKILL_SCAN + stale-aware discovery ([#144](https://github.com/loonghao/dcc-mcp-maya/issues/144)) ([4eff2ee](https://github.com/loonghao/dcc-mcp-maya/commit/4eff2ee8a5d9878028f37d7f36536c529570b3b3))
* **server:** DCC_MCP_MAYA_STRICT_SKILL_SCAN + stale-aware discovery ([#144](https://github.com/loonghao/dcc-mcp-maya/issues/144)) ([c6e513a](https://github.com/loonghao/dcc-mcp-maya/commit/c6e513a4d48eec4265deca99ed4547d6f3269d99))
* **server:** drain attached MayaUiDispatcher on stop() ([#85](https://github.com/loonghao/dcc-mcp-maya/issues/85), [#89](https://github.com/loonghao/dcc-mcp-maya/issues/89)) ([664936f](https://github.com/loonghao/dcc-mcp-maya/commit/664936fd8755fed89416ed1503de2f643859619c))
* **server:** register diagnostic IPC handlers for dcc-diagnostics skill ([a17d038](https://github.com/loonghao/dcc-mcp-maya/commit/a17d038d609b28bb1eaa2ae73328ad97785d2f4e))
* **server:** wire Prometheus metrics, job persistence, and gateway routing ([#86](https://github.com/loonghao/dcc-mcp-maya/issues/86), [#87](https://github.com/loonghao/dcc-mcp-maya/issues/87), [#89](https://github.com/loonghao/dcc-mcp-maya/issues/89)) ([a348d36](https://github.com/loonghao/dcc-mcp-maya/commit/a348d364fcd0a467c6a713e1c2fa757f704b9ac7))
* **server:** wire workflows + job recovery knobs ([#145](https://github.com/loonghao/dcc-mcp-maya/issues/145)) ([355449c](https://github.com/loonghao/dcc-mcp-maya/commit/355449cc7e8f1f07f8151d0295df2b5c46df4b14))
* **server:** wire workflows + job recovery knobs ([#145](https://github.com/loonghao/dcc-mcp-maya/issues/145)) ([f73e4f7](https://github.com/loonghao/dcc-mcp-maya/commit/f73e4f7aaf63fefb0227af5d107536fc2b666421))
* **shutdown:** harden plugin for non-cooperative Maya exits ([#186](https://github.com/loonghao/dcc-mcp-maya/issues/186)) ([#189](https://github.com/loonghao/dcc-mcp-maya/issues/189)) ([148e931](https://github.com/loonghao/dcc-mcp-maya/commit/148e93111c7260fa0e54184eb4a7793e35e198bc))
* **sidecar:** Maya-side wire-frame dispatcher — closes the sidecar → DCC loop (RFC [#998](https://github.com/loonghao/dcc-mcp-maya/issues/998) Phase 2) ([#246](https://github.com/loonghao/dcc-mcp-maya/issues/246)) ([4800635](https://github.com/loonghao/dcc-mcp-maya/commit/480063561020da86ced163dfe0b99f9eaecc25a4))
* **sidecar:** opt-in dcc-mcp-server sidecar shim + Maya plug-in (RFC [#998](https://github.com/loonghao/dcc-mcp-maya/issues/998)) ([#244](https://github.com/loonghao/dcc-mcp-maya/issues/244)) ([375fac2](https://github.com/loonghao/dcc-mcp-maya/commit/375fac2a2483235a5ef39f20373367ae7447987e))
* **sidecar:** switch Maya wire to qtserver:// (RFC [#998](https://github.com/loonghao/dcc-mcp-maya/issues/998) Addendum B item 2) ([b92f746](https://github.com/loonghao/dcc-mcp-maya/commit/b92f746ff57b40d730c0d5d513544004878fe70c))
* Skills-first architecture — inline scripts, remove actions layer, SkillCatalog API ([e8a3aac](https://github.com/loonghao/dcc-mcp-maya/commit/e8a3aac8377dd30b18fe07f45a6259890d368811))
* **skills:** add defaults block to tools.yaml for DRY configuration ([9aae495](https://github.com/loonghao/dcc-mcp-maya/commit/9aae495516f3e5583772dbbcc735f25405eaa5ae))
* **skills:** add inputSchema to high-impact tools ([#149](https://github.com/loonghao/dcc-mcp-maya/issues/149)) ([963cf6d](https://github.com/loonghao/dcc-mcp-maya/commit/963cf6dc313d5c810bac0b245fae5582963f2991))
* **skills:** add Maya introspect provider + OpenMaya per-version index ([#117](https://github.com/loonghao/dcc-mcp-maya/issues/117), [#115](https://github.com/loonghao/dcc-mcp-maya/issues/115)) ([c61ca52](https://github.com/loonghao/dcc-mcp-maya/commit/c61ca52822314c88106fda6d0acac60541216370))
* **skills:** add maya-annotation, maya-audio, maya-cache, maya-color-grading, maya-constraints-advanced skills ([766a058](https://github.com/loonghao/dcc-mcp-maya/commit/766a058aac8472e2cb5d2def0379ab22dcf8f1f4))
* **skills:** add maya-blend-shape-utils, maya-xform-utils, maya-spline-ik, maya-gpu-cache, maya-instancer skills ([9666097](https://github.com/loonghao/dcc-mcp-maya/commit/9666097a1021199bde7729aa236c1dce8f8d5efc))
* **skills:** add maya-expressions scripts, maya-mocap, maya-muscle, maya-scene-assembly, maya-proxy-mesh skills ([48102c5](https://github.com/loonghao/dcc-mcp-maya/commit/48102c534be06535b03876fd866d5e1a7f222614))
* **skills:** add maya-fluid, maya-ocean, maya-cloth-sim, maya-grooming, maya-export-preset skills ([25971e2](https://github.com/loonghao/dcc-mcp-maya/commit/25971e201ffc5d08901b83ee905c5064b93cf19e))
* **skills:** add maya-paint-effects, maya-hdri, maya-camera-sequence, maya-namespaces, maya-texture-bake skills ([4b5bbee](https://github.com/loonghao/dcc-mcp-maya/commit/4b5bbee1294a1a46218fb592bbaca7bbb2794ddb))
* **skills:** add maya-scripting, maya-utility, maya-pipeline skills ([1da44ae](https://github.com/loonghao/dcc-mcp-maya/commit/1da44ae1f52dd1f14d9bb4b3406d808f1605f384))
* **skills:** add maya-shot-export, maya-material-library, maya-toon, maya-nparticles, maya-render-farm skills ([5e8920a](https://github.com/loonghao/dcc-mcp-maya/commit/5e8920a5e2a8a465faebe5ad3a789571d687550e))
* **skills:** add maya-skinning-utils, maya-rig-utils, maya-render-passes, maya-pose-library, maya-light-rig skills ([afb86a8](https://github.com/loonghao/dcc-mcp-maya/commit/afb86a8fbf645b6cc081459217db15f0cf83e212))
* **skills:** add mtoa plugin availability guards to all 5 maya-arnold-aov scripts; add test_skills_round43 (28 tests) ([c2bc336](https://github.com/loonghao/dcc-mcp-maya/commit/c2bc336b069355accb749031b373ff1aacbba15a))
* **skills:** add ToolAnnotations and SkillGroup to all 64 skills ([e41a1a1](https://github.com/loonghao/dcc-mcp-maya/commit/e41a1a175c72a3dff4959f25b6ab82ee2d8fa4bd))
* **skills:** annotate bundled tools.yaml with execution/affinity ([#84](https://github.com/loonghao/dcc-mcp-maya/issues/84)) ([#91](https://github.com/loonghao/dcc-mcp-maya/issues/91)) ([1b63b82](https://github.com/loonghao/dcc-mcp-maya/commit/1b63b82c42d4fd7f0c76fe41dcc563aa5a91123a))
* **skills:** elevate maya-scripting as primary fall-through entry (bitter-lesson) ([c2a5ac2](https://github.com/loonghao/dcc-mcp-maya/commit/c2a5ac2e6f25cbe15d2057b819e259505a7dc454)), closes [#114](https://github.com/loonghao/dcc-mcp-maya/issues/114)
* **skills:** implement layered skill architecture with explicit routing ([#100](https://github.com/loonghao/dcc-mcp-maya/issues/100)) ([f24f4c7](https://github.com/loonghao/dcc-mcp-maya/commit/f24f4c7e4bc8e4890f8f57e39efc85aeff36663e))
* **skills:** maya-render-farm honours cooperative cancellation ([#85](https://github.com/loonghao/dcc-mcp-maya/issues/85)) ([6d0db98](https://github.com/loonghao/dcc-mcp-maya/commit/6d0db98889e907f46724f51acf581a4f43b09d26))
* **skills:** migrate all 369 skill scripts to dcc_mcp_core.skill API ([fb7a926](https://github.com/loonghao/dcc-mcp-maya/commit/fb7a92600190cf601935f58e0aa07e63a9f8b6e3))
* **skills:** restore 10 bundled skills for mayapy E2E coverage ([#180](https://github.com/loonghao/dcc-mcp-maya/issues/180)) ([253280c](https://github.com/loonghao/dcc-mcp-maya/commit/253280cf46ddde9556e798e70add51fc480e02b1))
* **skills:** Skills SOP — 179+ Maya MCP actions, E2E coverage, multi-instance tests ([f211cbd](https://github.com/loonghao/dcc-mcp-maya/commit/f211cbdbe0ada022866d766ead2fa465bd3a7b8d))
* wire maya sidecar remote gateway ([3c377d5](https://github.com/loonghao/dcc-mcp-maya/commit/3c377d5ceac189f29338814a4d23b8b9e87695f5))


### Bug Fixes

* Add mayapy availability check and lint fixes for CI ([21089e9](https://github.com/loonghao/dcc-mcp-maya/commit/21089e9bb9d78dd0ceadf2c2704b4a8478e3300c))
* address maya-dev review feedback ([b5d540c](https://github.com/loonghao/dcc-mcp-maya/commit/b5d540c730e3d32cd738b4800de40207496814f5))
* align maya CI with core 0.15.9 ([27707ac](https://github.com/loonghao/dcc-mcp-maya/commit/27707ac067f0c5eab8be05ec2a9e079235170be8))
* align maya with core 0.17.9 ([82d8ff2](https://github.com/loonghao/dcc-mcp-maya/commit/82d8ff2141a87bdaed8b692525bd7d089cca6786))
* align MayaMcpServer with DccServerBase 0.15.9 ([783dacc](https://github.com/loonghao/dcc-mcp-maya/commit/783daccc6fa090f77f4c20a24e4e5ae30cf23f72))
* align scripting schema contract tests ([cd72d77](https://github.com/loonghao/dcc-mcp-maya/commit/cd72d779022e8c1c00f579900bf4d354f415a5b0))
* align with dcc-mcp-core 0.14.13 API (find_skills -&gt; search_skills) ([185e164](https://github.com/loonghao/dcc-mcp-maya/commit/185e16412fed9c9b07c7bdde53a9853623ab2135))
* **annotation:** use hasattr check for standalone cmds.annotate detection ([9d6b89a](https://github.com/loonghao/dcc-mcp-maya/commit/9d6b89a833d5eb61240df64d66ad108271178d7c))
* Apply ruff format to resolve formatting issues ([2d43a7e](https://github.com/loonghao/dcc-mcp-maya/commit/2d43a7e5bcd658a3647d4da67f15aacbf7a9d445))
* auto-install GUI dispatcher for start_server ([744301b](https://github.com/loonghao/dcc-mcp-maya/commit/744301b826caa73a2205b877e6f6a96deb117f09))
* **ci:** exclude integration tests from standard CI run ([3eb3f20](https://github.com/loonghao/dcc-mcp-maya/commit/3eb3f200548976b94e4633600930e2ff013f9db2))
* **ci:** exclude packaging marker from default test run and fix lint issues ([e08012b](https://github.com/loonghao/dcc-mcp-maya/commit/e08012b635849e96ea4cd76e5c74c64acde416a3))
* **ci:** fix e2e PYTHONPATH expansion and narrow test collection ([dec6763](https://github.com/loonghao/dcc-mcp-maya/commit/dec6763fcb1c14d53263aa75db23d52909ec8340))
* **ci:** fix ruff I001 import order and annotator idempotency ([10b97bb](https://github.com/loonghao/dcc-mcp-maya/commit/10b97bb7bd393ea3c9f9c9c8661c026364eada38))
* **ci:** fix SSL certificate failure in assemble step on Maya 2022/2023 ([46fd348](https://github.com/loonghao/dcc-mcp-maya/commit/46fd3482b60e591aa43d43000dfda1d4d2d76b78))
* **ci:** format diagnostics.py and fix test_start_server assertion ([a2e3c54](https://github.com/loonghao/dcc-mcp-maya/commit/a2e3c54b4a3fe9d6f3cee1c39dd3d68272fa4e99))
* **ci:** install pytest deps into mayapy before running e2e tests ([404df33](https://github.com/loonghao/dcc-mcp-maya/commit/404df332ce5ad42bccfe7e663e16508dda595241))
* **ci:** require Python 3.8+ for dcc-mcp-core 0.17.3 and stub _config in tests ([8fbb44c](https://github.com/loonghao/dcc-mcp-maya/commit/8fbb44c8bf3cfa99a2f4452172898be9fa294451))
* **ci:** update e2e.yml for new assemble output paths ([9567833](https://github.com/loonghao/dcc-mcp-maya/commit/956783310cd0c0c132a0b00783025e022f0ce7e5))
* **ci:** use ubuntu-22.04 for Python 3.7 (ubuntu-latest is 24.04, dropped 3.7) ([#12](https://github.com/loonghao/dcc-mcp-maya/issues/12)) ([ccda505](https://github.com/loonghao/dcc-mcp-maya/commit/ccda505d4fb21a08260cbdc7e36a409fcd70e3b3))
* **deps:** bump dcc-mcp-core to 0.14.19 for three-tier gateway election ([#143](https://github.com/loonghao/dcc-mcp-maya/issues/143)) ([3a78593](https://github.com/loonghao/dcc-mcp-maya/commit/3a78593bedbc31c72702919d4ae105603e43aee6))
* **deps:** bump dcc-mcp-core to 0.14.19 for three-tier gateway election ([#143](https://github.com/loonghao/dcc-mcp-maya/issues/143)) ([23387e0](https://github.com/loonghao/dcc-mcp-maya/commit/23387e09f5b46938c14845fcd409504225f175bb))
* disable in-process gateway for maya sidecar ([59693dd](https://github.com/loonghao/dcc-mcp-maya/commit/59693dd28c1e2bd5ac18799fc00775cce0d11d00))
* **docs:** validate VitePress build on PRs ([#234](https://github.com/loonghao/dcc-mcp-maya/issues/234)) ([8645a56](https://github.com/loonghao/dcc-mcp-maya/commit/8645a5693d2bdf30399de700f39375466bd3fd82))
* document sidecar runtime for module archives ([8e71b0d](https://github.com/loonghao/dcc-mcp-maya/commit/8e71b0d9d2c00ba8847c7355c95941290c8c5de5))
* **e2e:** exclude packaging marker from unit test step in e2e workflow ([f558bd3](https://github.com/loonghao/dcc-mcp-maya/commit/f558bd35a938c41a7085aecbc61319f916d5147e))
* **e2e:** fix annotation, metadata, script node and Python 3.7 test failures ([ac46ac4](https://github.com/loonghao/dcc-mcp-maya/commit/ac46ac447b96488a4ec58068a4d3ee9f69ce2079))
* **e2e:** fix deformer E2E tests and mark HTTP tool-call tests as xfail ([592be22](https://github.com/loonghao/dcc-mcp-maya/commit/592be2284471bf5f8a570d468b293b250210bb23))
* **e2e:** lazy-import requests in GatewayTestClient to fix E2E conftest loading ([d913259](https://github.com/loonghao/dcc-mcp-maya/commit/d91325975b70e42f462f4959bc775f2d17e146e3))
* **e2e:** resolve all e2e test failures ([eff4f31](https://github.com/loonghao/dcc-mcp-maya/commit/eff4f31d20ea81ae4f1a1e7ac73797ecfc683f7a))
* enforce maya affinity and default sidecar ([4caaac8](https://github.com/loonghao/dcc-mcp-maya/commit/4caaac86b7940a6e81d0b2cc8933c78ff6642f75))
* ensure Python 3.7+ compatibility across all source files ([#10](https://github.com/loonghao/dcc-mcp-maya/issues/10)) ([8952145](https://github.com/loonghao/dcc-mcp-maya/commit/8952145390a381ad677250cf84dc5f5350048937))
* exclude __skill__*/__group__* stubs from tools/list (issue [#174](https://github.com/loonghao/dcc-mcp-maya/issues/174)) ([#185](https://github.com/loonghao/dcc-mcp-maya/issues/185)) ([05e1d6a](https://github.com/loonghao/dcc-mcp-maya/commit/05e1d6ae3f4a52b254d19fac155149ac93fb5490))
* **execute_python:** default MayaOutputCapture to no-op; opt-in via env var ([b62a7b1](https://github.com/loonghao/dcc-mcp-maya/commit/b62a7b1684fddd9fa4e4b969227953541043964d))
* **executor:** honor tools.yaml affinity: any at runtime ([#168](https://github.com/loonghao/dcc-mcp-maya/issues/168)) ([f17ea96](https://github.com/loonghao/dcc-mcp-maya/commit/f17ea96287d1a10436060f43542fe43747cc3c1c))
* **executor:** replace catalog.set_in_process_executor with register_handler for core 0.14.14 ([a829f74](https://github.com/loonghao/dcc-mcp-maya/commit/a829f748a987bab4227790c519a55bdb04182300)), closes [#122](https://github.com/loonghao/dcc-mcp-maya/issues/122)
* **executor:** wrap dispatcher errors + pass DeferredToolResult through ([#151](https://github.com/loonghao/dcc-mcp-maya/issues/151), [#153](https://github.com/loonghao/dcc-mcp-maya/issues/153)) ([9eef36b](https://github.com/loonghao/dcc-mcp-maya/commit/9eef36b61bb8214c57bcadb526ec8266984189a9))
* guard cmds file prompts ([4f1d5d0](https://github.com/loonghao/dcc-mcp-maya/commit/4f1d5d0e4d5748cb7f7fe220ff600cd20b43a695))
* guard Maya playblast empty outputs ([ff667b5](https://github.com/loonghao/dcc-mcp-maya/commit/ff667b5555d8da49d76b46c18212482d03d2a2d2))
* harden ci compatibility tests ([392d77c](https://github.com/loonghao/dcc-mcp-maya/commit/392d77c97b293b3d7728843ddcc605c112d5f806))
* harden maya file prompt paths ([6f1dc4f](https://github.com/loonghao/dcc-mcp-maya/commit/6f1dc4fc399c531cf8036a50f0f1fdcfa38bc9ff))
* harden Maya plugin threading and execute_python ([3ef789a](https://github.com/loonghao/dcc-mcp-maya/commit/3ef789a6f4cade4d44ecc5c5221fbcfa276ab671)), closes [#211](https://github.com/loonghao/dcc-mcp-maya/issues/211) [#212](https://github.com/loonghao/dcc-mcp-maya/issues/212) [#213](https://github.com/loonghao/dcc-mcp-maya/issues/213) [#214](https://github.com/loonghao/dcc-mcp-maya/issues/214) [#215](https://github.com/loonghao/dcc-mcp-maya/issues/215) [#216](https://github.com/loonghao/dcc-mcp-maya/issues/216) [#217](https://github.com/loonghao/dcc-mcp-maya/issues/217) [#218](https://github.com/loonghao/dcc-mcp-maya/issues/218)
* harden maya small failure paths ([972a01f](https://github.com/loonghao/dcc-mcp-maya/commit/972a01fdd9a93dfad3241bbe66897cc37ff79920))
* keep standalone skill discovery stdlib-only ([6132003](https://github.com/loonghao/dcc-mcp-maya/commit/6132003409fb7d6829b4c2103d5feb5f98dc2db6))
* **lint:** remove unused call import and fix import order in test_skills_round46 ([186d4f1](https://github.com/loonghao/dcc-mcp-maya/commit/186d4f12e276b703af3474f091a9585d0b94293d))
* make get_maya_version_string thread-safe with caching ([cac7828](https://github.com/loonghao/dcc-mcp-maya/commit/cac782846dd7c0f428dbd65e23487cc1b1fc1b1e))
* make get_maya_version_string thread-safe without breaking unit tests ([84de7fd](https://github.com/loonghao/dcc-mcp-maya/commit/84de7fd9a039ebf82871a5b326cbf79302fde0aa))
* **maya:** commandPort hygiene and timeout_hint_secs in dispatcher ([#249](https://github.com/loonghao/dcc-mcp-maya/issues/249)) ([c866f8a](https://github.com/loonghao/dcc-mcp-maya/commit/c866f8aa6cf6368da06d1d57b98bfcaf88434ccf))
* **maya:** delegate gateway election to sidecar when SIDECAR=1 ([24639e4](https://github.com/loonghao/dcc-mcp-maya/commit/24639e4b295794a25a7b6b153b567752682bbf88))
* optimize maya affinity compatibility ([fc2e574](https://github.com/loonghao/dcc-mcp-maya/commit/fc2e574482c9b65362492d622273363d227f204c))
* **packaging:** add README.txt fallback in assemble_mod when file not in git checkout ([cf61cc0](https://github.com/loonghao/dcc-mcp-maya/commit/cf61cc055b2a1e4ccec7050bcc13a488a9c677f1))
* **packaging:** add README.txt to git tracking (was excluded by *.txt in .gitignore) ([a90ac8e](https://github.com/loonghao/dcc-mcp-maya/commit/a90ac8e2dd6633703fc80d68e4b16d208cca25f2))
* **packaging:** ensure packaged .mod module works in Maya standalone/batch mode ([b36f689](https://github.com/loonghao/dcc-mcp-maya/commit/b36f689eab0c07750124dce96501d21455e17921))
* **packaging:** replace pip download with PyPI JSON API for cross-platform wheel retrieval ([9331ca3](https://github.com/loonghao/dcc-mcp-maya/commit/9331ca3e2d6e5c91c14aeccd46d250a25254914e))
* **packaging:** replace pip download with PyPI JSON API for cross-platform wheel retrieval ([85ca7c8](https://github.com/loonghao/dcc-mcp-maya/commit/85ca7c83e0c358f5b18fd84a93646a915f308a09))
* **plugin:** defer startup via evalDeferred when autoloaded in interactive Maya ([7653020](https://github.com/loonghao/dcc-mcp-maya/commit/765302045e3a97fda83ceb5c103f08df5c033187))
* **plugin:** disable Maya AutoSave for the duration of MCP session ([9d7b836](https://github.com/loonghao/dcc-mcp-maya/commit/9d7b836c6490f90f00585777d679d41074488124))
* **plugin:** export DCC_MCP_PYTHON_EXECUTABLE / init snippet before server start ([2f57c4e](https://github.com/loonghao/dcc-mcp-maya/commit/2f57c4ea124a9054f6b071abaebdf826cb5b6d05)), closes [#63](https://github.com/loonghao/dcc-mcp-maya/issues/63)
* **plugin:** guard sidecar spawn when handle still set ([e842703](https://github.com/loonghao/dcc-mcp-maya/commit/e8427031444704d4711f9229ca35ac915429c8f1))
* **plugin:** OpenAPI docs uses instance URL, Admin uses gateway URL ([db93dc3](https://github.com/loonghao/dcc-mcp-maya/commit/db93dc3e5d38703056bb34fb74bdd03444e01a87))
* **plugin:** robust cleanup in uninitializePlugin + stale instance warning ([#130](https://github.com/loonghao/dcc-mcp-maya/issues/130)) ([d993e11](https://github.com/loonghao/dcc-mcp-maya/commit/d993e1126dafbf1b44224858137e1d782de2c507))
* **plugin:** stop sidecar on Restart MCP Server ([7bc41f2](https://github.com/loonghao/dcc-mcp-maya/commit/7bc41f2aa325935d6389486ecce41a8f39786ea2))
* **plugin:** suppress commandPort security warning at startup ([#148](https://github.com/loonghao/dcc-mcp-maya/issues/148)) ([14375aa](https://github.com/loonghao/dcc-mcp-maya/commit/14375aad9dd462d56779e0610815b387b710f022))
* **plugin:** unify sidecar + in-process FileRegistry directory (split-brain gateway election) ([2a916eb](https://github.com/loonghao/dcc-mcp-maya/commit/2a916eba67a231566f3b231c80024dc0483b5eeb))
* **plugin:** use gateway URL for OpenAPI docs and Admin panel ([16b1f21](https://github.com/loonghao/dcc-mcp-maya/commit/16b1f21f2090cdc1fd6ec79dd345388cb4ce99aa))
* **plugin:** use maya.api.OpenMaya (API 2.0) to resolve MFnPlugin AttributeError ([4653cd3](https://github.com/loonghao/dcc-mcp-maya/commit/4653cd3c7e776ba0d6d4782ab4fe13e4786bcd4e))
* prepare standalone skill metadata overrides ([bbb2144](https://github.com/loonghao/dcc-mcp-maya/commit/bbb21442675873a389bb8a90a0c5b9a1a2d73f0e))
* prune Maya log files on startup ([#207](https://github.com/loonghao/dcc-mcp-maya/issues/207)) ([d8d621b](https://github.com/loonghao/dcc-mcp-maya/commit/d8d621b36a64b7cc72b0902ac88bb1d373c5fa60))
* **pyexec:** auto-correct DCC_MCP_PYTHON_EXECUTABLE when set to a GUI binary ([#129](https://github.com/loonghao/dcc-mcp-maya/issues/129)) ([ae1c74f](https://github.com/loonghao/dcc-mcp-maya/commit/ae1c74f9625cb92ff98c14ce0e262e0217442b18))
* quiet maya ci metadata warnings ([7ee7b66](https://github.com/loonghao/dcc-mcp-maya/commit/7ee7b663847dc64aa4a3e317e5c08eb549c81303))
* **release:** add workflow_dispatch input for manual build-mod; fix Python 3.14-&gt;3.12 ([69c10d1](https://github.com/loonghao/dcc-mcp-maya/commit/69c10d1befc4b79caf0d868e9331cf43ed7de1f8))
* **release:** use inputs.tag_name as fallback for version/tag in manual workflow dispatch ([60cea92](https://github.com/loonghao/dcc-mcp-maya/commit/60cea920710d50dfd5f0d7fae9e848ebede842a3))
* **release:** use PERSONAL_ACCESS_TOKEN for release-please PR creation ([#16](https://github.com/loonghao/dcc-mcp-maya/issues/16)) ([ed795a8](https://github.com/loonghao/dcc-mcp-maya/commit/ed795a8608539111e69c1a0d5c7959eddef8598a))
* Remove unused imports and blank line whitespace ([4b7e6ef](https://github.com/loonghao/dcc-mcp-maya/commit/4b7e6eff83322fff3cf1ad98b543137e7e3688f1))
* **render:** capture_viewport falls back to off-screen render ([#152](https://github.com/loonghao/dcc-mcp-maya/issues/152)) ([a7191c1](https://github.com/loonghao/dcc-mcp-maya/commit/a7191c1323f8d9ca5983842b554f69e4266c4ccd))
* require core 0.17.23 safe tool names ([13f3cf8](https://github.com/loonghao/dcc-mcp-maya/commit/13f3cf8d83dd7b4e19f379c5431d01a3967e1ee8))
* resolve CI failures and clean up repo ([eb68c2d](https://github.com/loonghao/dcc-mcp-maya/commit/eb68c2da7fce5ca879cbe5daa6bae4ea807083e0))
* resolve ci failures for core 0.17.6 ([0b1e34f](https://github.com/loonghao/dcc-mcp-maya/commit/0b1e34fd23b094b4123d397b53742955a5c38891))
* resolve F401 lint errors in __init__.py and _skill_loader.py ([13fcbf8](https://github.com/loonghao/dcc-mcp-maya/commit/13fcbf8aa44a620f4649bf8966cf1c7987ea338e))
* restore standalone skill affinity overrides ([d58fd09](https://github.com/loonghao/dcc-mcp-maya/commit/d58fd09dc213fce87e5ffd5b6a363ed8f12a6103))
* **safe-session:** remove cmds.* dialog monkey-patch (crashes Maya on file new / Arnold) ([3b88ee7](https://github.com/loonghao/dcc-mcp-maya/commit/3b88ee77be0ab2dccf34175110e0b2ab2daa3004))
* **scripting:** cooperative defer cancellation + native stdout capture ([#151](https://github.com/loonghao/dcc-mcp-maya/issues/151), [#153](https://github.com/loonghao/dcc-mcp-maya/issues/153)) ([fb04a8f](https://github.com/loonghao/dcc-mcp-maya/commit/fb04a8f44e3aa9d995ff62b5bc00579a75f6e492))
* **scripting:** wire minimal skill handlers after load ([cf94be7](https://github.com/loonghao/dcc-mcp-maya/commit/cf94be7a0a0db1cb888eb543e96caff02ddb5f99))
* serialize mayapy standalone dispatch ([1ebabec](https://github.com/loonghao/dcc-mcp-maya/commit/1ebabec7f51bead3d9814a978a5875f46e07491b))
* serialize standalone maya dispatch globally ([8dd10cd](https://github.com/loonghao/dcc-mcp-maya/commit/8dd10cd1b5022f26bb038e8f70eb53b59e65870d))
* **server:** clear job_storage_path when empty string disables persistence ([178df6c](https://github.com/loonghao/dcc-mcp-maya/commit/178df6cce8370ab7436dea1c463e062392cf29d7))
* **server:** correctly call main(**params) in in-process executor ([#108](https://github.com/loonghao/dcc-mcp-maya/issues/108)) ([6f50992](https://github.com/loonghao/dcc-mcp-maya/commit/6f5099211708c57db2e0b30a66f1eccd5e432be1))
* **server:** pass DccServerOptions with options= keyword ([6f6f3a9](https://github.com/loonghao/dcc-mcp-maya/commit/6f6f3a9930087d911036268342c3acb5fce871e2))
* **server:** restore module-level _server_instance for plugin compatibility ([3a618dd](https://github.com/loonghao/dcc-mcp-maya/commit/3a618dd58d133f111291a8eabe6f3e250f459b52))
* **server:** use core hotreload API in start_server register_builtins=True branch ([8784a59](https://github.com/loonghao/dcc-mcp-maya/commit/8784a59020a4aa95a4467cc543ad894095a9c2dc))
* **server:** wire in-process executor on dispatcher attach ([#142](https://github.com/loonghao/dcc-mcp-maya/issues/142)) ([597793f](https://github.com/loonghao/dcc-mcp-maya/commit/597793f0304950ac81884976785d5a98ee815d47))
* **server:** wire in-process executor on dispatcher attach ([#142](https://github.com/loonghao/dcc-mcp-maya/issues/142)) ([d66f1b4](https://github.com/loonghao/dcc-mcp-maya/commit/d66f1b49e15afffd363abe54b19137b359458583))
* set non-core tool groups to default_active: false for progressive exposure ([82d1c0f](https://github.com/loonghao/dcc-mcp-maya/commit/82d1c0f4c094b3ee5460b21a86d43986cfe68180))
* **sidecar:** route qtserver dispatch through execute_in_process so affinity is respected ([9856983](https://github.com/loonghao/dcc-mcp-maya/commit/9856983a5a1ddc41146fe886afabfaf6e4260aa7))
* simplify maya affinity manifests ([5b7c78f](https://github.com/loonghao/dcc-mcp-maya/commit/5b7c78f7043170de1f15c416a2f9aa6ce7dce17f))
* **skills:** deduplicate bundled skill ownership ([#232](https://github.com/loonghao/dcc-mcp-maya/issues/232)) ([dcb4cda](https://github.com/loonghao/dcc-mcp-maya/commit/dcb4cda7e5fa9b3d9fbc8bbdae03d00b9031bee9))
* **skills:** normalize execute_python/execute_mel params + capture stdout ([#150](https://github.com/loonghao/dcc-mcp-maya/issues/150), [#151](https://github.com/loonghao/dcc-mcp-maya/issues/151), [#153](https://github.com/loonghao/dcc-mcp-maya/issues/153)) ([4c0eb7e](https://github.com/loonghao/dcc-mcp-maya/commit/4c0eb7e00717e0b3074305ceb11cafb4f1fd62f8))
* Skip get_capabilities tests until method is implemented ([fb4e626](https://github.com/loonghao/dcc-mcp-maya/commit/fb4e6264f3a97a00157d038b902df4434ae9b1dc))
* Skip test_skills_round44 when DccCapabilities unavailable ([c743c6c](https://github.com/loonghao/dcc-mcp-maya/commit/c743c6cedacc23d93e5a81c563a80fcc88573cb1))
* skip unsafe mayapy shutdown hook ([40a8a56](https://github.com/loonghao/dcc-mcp-maya/commit/40a8a56745e24698082af37d00bdfd9ee33b163f))
* stabilize ci with core 0.17.6 ([da1a7b6](https://github.com/loonghao/dcc-mcp-maya/commit/da1a7b68a6bd837267925e8f1a94ad98381f7c12))
* stabilize dispatcher CI coverage ([cb76377](https://github.com/loonghao/dcc-mcp-maya/commit/cb763774386df978d379db0856f9213c363ed7e6))
* stabilize Maya CI against dcc-mcp-core 0.15.9 ([9a5b575](https://github.com/loonghao/dcc-mcp-maya/commit/9a5b57564d6ccb6c9fd3adcd02a6a6f4c600cff9))
* stabilize Maya MCP execution and discovery ([2e95e37](https://github.com/loonghao/dcc-mcp-maya/commit/2e95e372539f2e7d54b5ef749ad167b5cb9d62f7))
* stabilize Maya standalone E2E on core 0.15.9 ([9459c6e](https://github.com/loonghao/dcc-mcp-maya/commit/9459c6e8e617538ae5300094ef855c7b0b798cb0))
* stabilize mayapy ci execution ([6cb4c79](https://github.com/loonghao/dcc-mcp-maya/commit/6cb4c79cbc94dd0ebcfaeafbe1b5ef476302d425))
* support core dispatch in standalone maya ([59e5d69](https://github.com/loonghao/dcc-mcp-maya/commit/59e5d69bb4d65bd3b77ff3e5d4c4d0f0232eb3a8))
* suppress Maya crash reporter when opted in ([e91cbb4](https://github.com/loonghao/dcc-mcp-maya/commit/e91cbb47d480d597d7b6385124f3beec8483c3d2))
* surface maya recovery dialogs ([0c38ee6](https://github.com/loonghao/dcc-mcp-maya/commit/0c38ee688386ea7372c5520b5e3bf0a44f89fe31))
* **test:** force ImportError in test_with_maya_import_error via patch.dict ([05d0278](https://github.com/loonghao/dcc-mcp-maya/commit/05d02785b69bb0c9fd7796ce8b330db39d7704b3))
* **tests:** fix Python 3.7 compat and lint in test_skills_round45 ([e88d0f4](https://github.com/loonghao/dcc-mcp-maya/commit/e88d0f4a5ae87d842b77b3dbc3cd71095c780b41))
* **tests:** make search_skills mock assertions Python 3.7 compatible ([d197ece](https://github.com/loonghao/dcc-mcp-maya/commit/d197ecede363906a3aa01c4e7e7efaf2029a3688))
* **tests:** relax maya-scene tool assertion for progressive loading ([#71](https://github.com/loonghao/dcc-mcp-maya/issues/71)) ([d044ee8](https://github.com/loonghao/dcc-mcp-maya/commit/d044ee8a8eb61a3556fcce066a4dc869a1695eca))
* **tests:** relax tool assertions for progressive skill loading ([#77](https://github.com/loonghao/dcc-mcp-maya/issues/77)) ([0e773ef](https://github.com/loonghao/dcc-mcp-maya/commit/0e773ef5ef5ff444d105f4a8235ca086bdcd34be))
* **tests:** update E2E assertions for bare tool names (dcc-mcp-core 0.14.1+) ([ea5ff30](https://github.com/loonghao/dcc-mcp-maya/commit/ea5ff30a089df50acf406bbd30adc863809fdbb3))
* **tests:** use tuple indexing for mock.call kwargs on Python 3.7 ([4152a20](https://github.com/loonghao/dcc-mcp-maya/commit/4152a204e5ccd3a103385603dfb76e6eca70de3a))
* **test:** update e2e test for progressive skill/group loading ([17f41c8](https://github.com/loonghao/dcc-mcp-maya/commit/17f41c816e4e9bd3aa6a7809e744696950884ef6))
* **test:** update E2E tool name assertions for core 0.13+ naming convention ([dbf54fb](https://github.com/loonghao/dcc-mcp-maya/commit/dbf54fb93b508c333649a3aebb994208f4a84e9b))
* **test:** update test_skills_round34 for ToolAnnotations/SkillGroup SKILL.md format ([04be232](https://github.com/loonghao/dcc-mcp-maya/commit/04be2320bf1f9dc0bddd6e292ab8ceb0479b7423))
* **test:** update tool name assertions for core 0.13+ naming convention ([e4ed560](https://github.com/loonghao/dcc-mcp-maya/commit/e4ed560bb92752f5c5ff64df7ed2805cb9ca7eb0))
* **test:** use correct param name for activate_tool_group ([18c8ddb](https://github.com/loonghao/dcc-mcp-maya/commit/18c8ddb89dc28dd69b07851df131502bfbfad049))
* update justfile to use create_skill_server (renamed in core 0.13+) ([#74](https://github.com/loonghao/dcc-mcp-maya/issues/74)) ([13eb584](https://github.com/loonghao/dcc-mcp-maya/commit/13eb584159f21f168445e4c27b859cee7b59824c))
* update skill schema fields and render survival coverage ([d3ff9a3](https://github.com/loonghao/dcc-mcp-maya/commit/d3ff9a3f1fdd5e03699234d71dbf54062d3ed1e5))
* Upgrade upload-artifact to v4 ([43dc989](https://github.com/loonghao/dcc-mcp-maya/commit/43dc98939397321423462c56dec232fc03c3d498))
* use core 0.17.31 skill object api ([511d121](https://github.com/loonghao/dcc-mcp-maya/commit/511d121d5f824ecf19eae04e24558e1e2ce8edcf))
* use core skill load transforms ([61d2cd0](https://github.com/loonghao/dcc-mcp-maya/commit/61d2cd063a6cce823e3b3ecdba7eca490452bda8))
* use core skill object loading for standalone affinity ([fec06db](https://github.com/loonghao/dcc-mcp-maya/commit/fec06dbfbe025cc6fce77362231484a0f6b06300))
* **version-probe:** avoid cmds.about off main thread ([a15839f](https://github.com/loonghao/dcc-mcp-maya/commit/a15839f40b8a96537f7313daeadd08a70fe09866))


### Code Refactoring

* align Maya adapter with core contracts ([56e520c](https://github.com/loonghao/dcc-mcp-maya/commit/56e520cbf7d3a82ab3ddb6200cd5c30d1ac8eeac))
* align with dcc-mcp-core 0.13 API ([11b2e54](https://github.com/loonghao/dcc-mcp-maya/commit/11b2e54e641dc45242cffb5ac3afb051419862d8))
* **api:** fix Python 3.7 type annotations; refactor 14 skill scripts to use validate_node_exists/batch_validate_nodes; add test_skills_round26 (61 tests) ([f566c19](https://github.com/loonghao/dcc-mcp-maya/commit/f566c19d1945101bcc32d7144d001ac186fb5ec2))
* **api:** replace hand-written objExists guards with validate_node_exists/batch_validate_nodes in maya-attributes, maya-scene, maya-uv-ops, maya-constraints, maya-materials (34 files, 36 objExists removed); add test_skills_round27 (42 tests) ([6eacdee](https://github.com/loonghao/dcc-mcp-maya/commit/6eacdeee65a0ee8012ce3d0230206d833e948805))
* **dispatcher:** adopt core HostUiDispatcherBase for Maya UI thread ([b7e4aa5](https://github.com/loonghao/dcc-mcp-maya/commit/b7e4aa5e75a56b8f7578866851f1fa749489e998))
* **dispatcher:** split dispatcher.py into a dispatcher/ directory module ([#131](https://github.com/loonghao/dcc-mcp-maya/issues/131)) ([a2d6c7c](https://github.com/loonghao/dcc-mcp-maya/commit/a2d6c7c398011b36f30f7e401b07b60b71c57540))
* narrow typed output exception handling ([6ffdd21](https://github.com/loonghao/dcc-mcp-maya/commit/6ffdd21065a120f27409f36df0558a5a628350b9))
* **packaging:** generate .mod file at install time from module-info.json ([333a665](https://github.com/loonghao/dcc-mcp-maya/commit/333a665297ec61d00530ef29f24d3ad57d828738))
* **packaging:** rewrite install scripts and add portable/pipeline ZIP variants ([c01cda5](https://github.com/loonghao/dcc-mcp-maya/commit/c01cda55444ebd59cdcf17bb5e97e9e70b310ab9))
* **plugin:** add maya_useNewAPI(); simplify to direct API 2.0 import ([30204b8](https://github.com/loonghao/dcc-mcp-maya/commit/30204b8b42b650dc2019e847448be3ed170fe280))
* reduce bundled skills from 64 to 12 core pipeline skills ([2c57f0d](https://github.com/loonghao/dcc-mcp-maya/commit/2c57f0d212140f6fff23a228d6fd1660e4308763))
* remove legacy gateway toggles and align scripting surface ([4933a04](https://github.com/loonghao/dcc-mcp-maya/commit/4933a041d5e3b208fd402d2200c9eac9285f5f69))
* **safe-session:** remove _safe_session module entirely ([c9bfb5c](https://github.com/loonghao/dcc-mcp-maya/commit/c9bfb5c41c53e880e0b3c8ee8f26a173eb6d4a41))
* **server:** migrate to create_skill_manager API + remove dead executor code ([#23](https://github.com/loonghao/dcc-mcp-maya/issues/23)) ([f0e14da](https://github.com/loonghao/dcc-mcp-maya/commit/f0e14da94d021b5fc0ebb110bf9405a39bd07c4f))
* **server:** split MayaMcpServer per SRP into env / executor / loader / probe / transport modules ([#133](https://github.com/loonghao/dcc-mcp-maya/issues/133)) ([58043dc](https://github.com/loonghao/dcc-mcp-maya/commit/58043dc8a4223e08f9fbc35baf02afe0ace26a11))
* **skills:** bulk migrate 136 scripts from cmds.objExists to validate_node_exists; add test_skills_round29 (25 tests) ([c0a4bab](https://github.com/loonghao/dcc-mcp-maya/commit/c0a4babd00bee1ca115b9353aa9c94ce6a709f95))
* **skills:** migrate 18 cmds.objExists guards to validate_node_exists; add test_skills_round31 (70 tests); fix ruff E741 in test_round30 ([0ca9756](https://github.com/loonghao/dcc-mcp-maya/commit/0ca9756a3a5644549dbc4e0067c47e93e55fe539))
* **skills:** migrate 26 list-comp cmds.objExists to batch_validate_nodes; add test_skills_round32 (76 tests) ([951c3bf](https://github.com/loonghao/dcc-mcp-maya/commit/951c3bfdde3bacb628aaaafa114fc512e8c29066))
* **skills:** migrate 44 cmds.objExists guards to validate_node_exists/batch_validate_nodes; add test_skills_round30 (36 tests) ([0b665cd](https://github.com/loonghao/dcc-mcp-maya/commit/0b665cdd265ff05fdf0ec83c8689b2634320ab6f))
* **skills:** migrate all 369 skill scripts to dcc_mcp_maya.api ([c4a4552](https://github.com/loonghao/dcc-mcp-maya/commit/c4a4552dd1d55c4a85d9616064b0f90001eaeeb3))
* **skills:** migrate all skills to sibling-file pattern (dcc-mcp-core [#356](https://github.com/loonghao/dcc-mcp-maya/issues/356)) ([#90](https://github.com/loonghao/dcc-mcp-maya/issues/90)) ([2598538](https://github.com/loonghao/dcc-mcp-maya/commit/259853848cfb71aa17261aa01e83b43dfabef6c2))
* **skills:** migrate maya-mash, maya-selection, maya-xgen 15 scripts to skill_entry style; update test_skills_round13 for new API; add test_skills_round28 (49 tests) ([d494184](https://github.com/loonghao/dcc-mcp-maya/commit/d494184e7591622612e0a8d6d569f4526c5049bb))
* split Maya registration into phases ([#208](https://github.com/loonghao/dcc-mcp-maya/issues/208)) ([ac686c0](https://github.com/loonghao/dcc-mcp-maya/commit/ac686c09783b3d5066d0946efba60c410f50bf94))
* split standalone e2e scenarios ([fda8c59](https://github.com/loonghao/dcc-mcp-maya/commit/fda8c59495c6428985c1f3fbf0e34237f81b825a))
* **test:** split progressive-loading test into two focused tests ([8483640](https://github.com/loonghao/dcc-mcp-maya/commit/8483640da4d1382c01db2c8c872ac8d736bd3a20))
* use core sidecar dispatchers ([b11a1cc](https://github.com/loonghao/dcc-mcp-maya/commit/b11a1ccc79dbfacb9a8cad337fb4c5b5bc5ac7b5))
* use DccServerBase from dcc-mcp-core ([#54](https://github.com/loonghao/dcc-mcp-maya/issues/54)) ([906779d](https://github.com/loonghao/dcc-mcp-maya/commit/906779d84d931755dd7838e236d8f2348e3df6b1))


### Documentation

* add AI-friendly documentation and fix VitePress navigation ([a3c7ac0](https://github.com/loonghao/dcc-mcp-maya/commit/a3c7ac0701ee6bbd0097567e1a960563dca43a6c))
* add local docs link check ([0171503](https://github.com/loonghao/dcc-mcp-maya/commit/0171503fd08f667d1278a01956bb4859904f1c54))
* add README status badges ([4deb7b9](https://github.com/loonghao/dcc-mcp-maya/commit/4deb7b90aa8e08bae7798f6e1ce5ce1f3ac6c1d9))
* add standalone mayapy guide ([04bbeee](https://github.com/loonghao/dcc-mcp-maya/commit/04bbeee27e04470bc40edf0b702b1d3eb4c1b79c))
* **advanced:** document defer=True long-running script workflow ([#153](https://github.com/loonghao/dcc-mcp-maya/issues/153)) ([927471c](https://github.com/loonghao/dcc-mcp-maya/commit/927471c0819fbe0d866fb8b24d37fc34f70a390e))
* **agents:** link upstream dcc-mcp-core llms.txt as authoritative API reference ([#134](https://github.com/loonghao/dcc-mcp-maya/issues/134)) ([6f285ee](https://github.com/loonghao/dcc-mcp-maya/commit/6f285eebc32c3f13bdace24eaf638b3d2b4297a3))
* clarify sidecar as default runtime ([1570be2](https://github.com/loonghao/dcc-mcp-maya/commit/1570be27b38c853b324f5dd1022eae8cd468906b))
* document bundled skills, IPC diagnostics, and include_bundled param ([ce01865](https://github.com/loonghao/dcc-mcp-maya/commit/ce018656d5a5950f7e88c1af02a655619bf7138c))
* document rez skill paths ([d28ef58](https://github.com/loonghao/dcc-mcp-maya/commit/d28ef58e32753e3a8104653ce268ea70d36647fc))
* **env:** document DCC_MCP_MAYA_EXCLUDE_STUBS_FROM_TOOLS_LIST ([#238](https://github.com/loonghao/dcc-mcp-maya/issues/238)) ([48af9ea](https://github.com/loonghao/dcc-mcp-maya/commit/48af9ea904b60e082bf0aeb04a8639c32f2ae665))
* fix core dependency version inconsistency ([633a9be](https://github.com/loonghao/dcc-mcp-maya/commit/633a9be7413bc83c6aa993698ebee96a79d7cd84))
* fix core dependency version inconsistency in llms.txt and llms-full.txt ([9f39a09](https://github.com/loonghao/dcc-mcp-maya/commit/9f39a0978dca92760bb7b090544b0ab6c8135c46))
* fix tool/skill count errors and add README_zh.md ([6bcca3f](https://github.com/loonghao/dcc-mcp-maya/commit/6bcca3f15a407647cb33b32d2d5cc08652da570a))
* fix tool/skill count errors and add README_zh.md ([33c609c](https://github.com/loonghao/dcc-mcp-maya/commit/33c609cf7294a86299b293243ed15e23d737e645))
* fix VitePress AGENTS links ([09e3021](https://github.com/loonghao/dcc-mcp-maya/commit/09e3021801e0ab10b0b939fd6d6d9650162c3711))
* improve Maya install guide ([75cd78a](https://github.com/loonghao/dcc-mcp-maya/commit/75cd78ad284ddb3d1277101efb8cb420e3d5f13a))
* **maya:** P0-P2 token path, FBX contract, bulk workflow ([be1ca96](https://github.com/loonghao/dcc-mcp-maya/commit/be1ca96d4105c1b6951bc00403a1ccb4afde05f0))
* mention agent setup in quick start ([b468fee](https://github.com/loonghao/dcc-mcp-maya/commit/b468fee25494f90d5f7ce67e01ab5bcf3de82e85))
* mirror testing strategy in zh ([20578d5](https://github.com/loonghao/dcc-mcp-maya/commit/20578d5b0c2caeca7b844b5c98dc7b4f87105bc2))
* multi-Maya-instance deployment on a single workstation ([#88](https://github.com/loonghao/dcc-mcp-maya/issues/88)) ([#92](https://github.com/loonghao/dcc-mcp-maya/issues/92)) ([297aa02](https://github.com/loonghao/dcc-mcp-maya/commit/297aa029df57a1ce05ebb8356df1a2aa720f385d))
* point AGENTS to upstream VRS gateway replay traces ([b1c5bba](https://github.com/loonghao/dcc-mcp-maya/commit/b1c5bba6e5712b8129f60809e5a639f2730b5892))
* point AGENTS to upstream VRS gateway replay traces ([944cd70](https://github.com/loonghao/dcc-mcp-maya/commit/944cd701e8143775ddc5d226483e9dc7b15d9888))
* refresh readme architecture ([a3f46ba](https://github.com/loonghao/dcc-mcp-maya/commit/a3f46ba631b5a3d334a0117dff67a7b1c68f3116))
* remove stale skill_executor references; fix plugin path in AGENTS ([48ef104](https://github.com/loonghao/dcc-mcp-maya/commit/48ef10462e54a07d4e9dc70da167c44f280464e5))
* **skills:** warn about rigidBody dynamics crashes in execute_python ([8e3ebf1](https://github.com/loonghao/dcc-mcp-maya/commit/8e3ebf1937940722e749a4643c3307992100c8d5))
* update architecture documentation ([d243669](https://github.com/loonghao/dcc-mcp-maya/commit/d243669a11f8677e622ddca306873327d9927852))
* update docs site with adapter/scene/snapshot API pages and additional guides ([c8d58f6](https://github.com/loonghao/dcc-mcp-maya/commit/c8d58f68dd8697dc0f9a9524877088d3ec112a61))
* update skill count from 64 to 12 packages (73 scripts) ([8896a25](https://github.com/loonghao/dcc-mcp-maya/commit/8896a25edd60e80c6d598a951ca74244b88de710))
* update skill count from 64 to 12 packages (73 scripts) ([#141](https://github.com/loonghao/dcc-mcp-maya/issues/141)) ([0b4c749](https://github.com/loonghao/dcc-mcp-maya/commit/0b4c749e8a1a00066dd9d713c509d2171ed70f69))
* update version to 0.2.20 and add Rust-backed dispatcher documentation ([f7416fc](https://github.com/loonghao/dcc-mcp-maya/commit/f7416fcae2444ec7b6a581bd1a07b3a5b1851954))
* update version to 0.2.20 and add Rust-backed dispatcher documentation ([fcd2303](https://github.com/loonghao/dcc-mcp-maya/commit/fcd23036cdfad7d260cce4d4311772335d714d45))
* use github links for agent setup ([54d4f13](https://github.com/loonghao/dcc-mcp-maya/commit/54d4f13a676261f6791875088927fbc524d5779e))

## [0.3.9](https://github.com/loonghao/dcc-mcp-maya/compare/v0.3.8...v0.3.9) (2026-05-26)


### Features

* expand maya atomic skills ([85a17fd](https://github.com/loonghao/dcc-mcp-maya/commit/85a17fda370044e18b0439b92eb7bc44b0952747))


### Bug Fixes

* document sidecar runtime for module archives ([8e71b0d](https://github.com/loonghao/dcc-mcp-maya/commit/8e71b0d9d2c00ba8847c7355c95941290c8c5de5))
* keep standalone skill discovery stdlib-only ([6132003](https://github.com/loonghao/dcc-mcp-maya/commit/6132003409fb7d6829b4c2103d5feb5f98dc2db6))
* prepare standalone skill metadata overrides ([bbb2144](https://github.com/loonghao/dcc-mcp-maya/commit/bbb21442675873a389bb8a90a0c5b9a1a2d73f0e))
* restore standalone skill affinity overrides ([d58fd09](https://github.com/loonghao/dcc-mcp-maya/commit/d58fd09dc213fce87e5ffd5b6a363ed8f12a6103))
* use core 0.17.31 skill object api ([511d121](https://github.com/loonghao/dcc-mcp-maya/commit/511d121d5f824ecf19eae04e24558e1e2ce8edcf))
* use core skill load transforms ([61d2cd0](https://github.com/loonghao/dcc-mcp-maya/commit/61d2cd063a6cce823e3b3ecdba7eca490452bda8))
* use core skill object loading for standalone affinity ([fec06db](https://github.com/loonghao/dcc-mcp-maya/commit/fec06dbfbe025cc6fce77362231484a0f6b06300))


### Code Refactoring

* use core sidecar dispatchers ([b11a1cc](https://github.com/loonghao/dcc-mcp-maya/commit/b11a1ccc79dbfacb9a8cad337fb4c5b5bc5ac7b5))

## [0.3.8](https://github.com/loonghao/dcc-mcp-maya/compare/v0.3.7...v0.3.8) (2026-05-23)


### Features

* publish maya-dev run check events ([4c011d8](https://github.com/loonghao/dcc-mcp-maya/commit/4c011d8e033ba40901c916797c97cb06aeda3c1a))


### Bug Fixes

* align scripting schema contract tests ([cd72d77](https://github.com/loonghao/dcc-mcp-maya/commit/cd72d779022e8c1c00f579900bf4d354f415a5b0))
* require core 0.17.23 safe tool names ([13f3cf8](https://github.com/loonghao/dcc-mcp-maya/commit/13f3cf8d83dd7b4e19f379c5431d01a3967e1ee8))
* update skill schema fields and render survival coverage ([d3ff9a3](https://github.com/loonghao/dcc-mcp-maya/commit/d3ff9a3f1fdd5e03699234d71dbf54062d3ed1e5))


### Documentation

* document rez skill paths ([d28ef58](https://github.com/loonghao/dcc-mcp-maya/commit/d28ef58e32753e3a8104653ce268ea70d36647fc))

## [0.3.7](https://github.com/loonghao/dcc-mcp-maya/compare/v0.3.6...v0.3.7) (2026-05-21)


### Features

* add maya dev artifacts and node refs ([58662fe](https://github.com/loonghao/dcc-mcp-maya/commit/58662fe6e2cebb1d0ef05e6caf5c638cfb58cf6d))
* add maya dev assistant skill ([b6db806](https://github.com/loonghao/dcc-mcp-maya/commit/b6db806de0ab0b09f29fe1b81152afffd97643f4))
* finalize maya-dev tooling ([aaba1f2](https://github.com/loonghao/dcc-mcp-maya/commit/aaba1f2c88fab6de080108430a61565877a0a230))


### Bug Fixes

* address maya-dev review feedback ([b5d540c](https://github.com/loonghao/dcc-mcp-maya/commit/b5d540c730e3d32cd738b4800de40207496814f5))
* auto-install GUI dispatcher for start_server ([744301b](https://github.com/loonghao/dcc-mcp-maya/commit/744301b826caa73a2205b877e6f6a96deb117f09))
* stabilize dispatcher CI coverage ([cb76377](https://github.com/loonghao/dcc-mcp-maya/commit/cb763774386df978d379db0856f9213c363ed7e6))
* surface maya recovery dialogs ([0c38ee6](https://github.com/loonghao/dcc-mcp-maya/commit/0c38ee688386ea7372c5520b5e3bf0a44f89fe31))


### Documentation

* add local docs link check ([0171503](https://github.com/loonghao/dcc-mcp-maya/commit/0171503fd08f667d1278a01956bb4859904f1c54))
* add standalone mayapy guide ([04bbeee](https://github.com/loonghao/dcc-mcp-maya/commit/04bbeee27e04470bc40edf0b702b1d3eb4c1b79c))
* clarify sidecar as default runtime ([1570be2](https://github.com/loonghao/dcc-mcp-maya/commit/1570be27b38c853b324f5dd1022eae8cd468906b))
* improve Maya install guide ([75cd78a](https://github.com/loonghao/dcc-mcp-maya/commit/75cd78ad284ddb3d1277101efb8cb420e3d5f13a))

## [0.3.6](https://github.com/loonghao/dcc-mcp-maya/compare/v0.3.5...v0.3.6) (2026-05-19)


### Features

* add agent setup skill ([8fca6e1](https://github.com/loonghao/dcc-mcp-maya/commit/8fca6e1b75e26b355d30982c9c6c6170575f9916))


### Documentation

* mention agent setup in quick start ([b468fee](https://github.com/loonghao/dcc-mcp-maya/commit/b468fee25494f90d5f7ce67e01ab5bcf3de82e85))
* use github links for agent setup ([54d4f13](https://github.com/loonghao/dcc-mcp-maya/commit/54d4f13a676261f6791875088927fbc524d5779e))

## [0.3.5](https://github.com/loonghao/dcc-mcp-maya/compare/v0.3.4...v0.3.5) (2026-05-19)


### Features

* label standalone gateway sidecars ([3b1d03e](https://github.com/loonghao/dcc-mcp-maya/commit/3b1d03e3b190eb6281bc7c5a92a439fc3573e3f1))

## [0.3.4](https://github.com/loonghao/dcc-mcp-maya/compare/v0.3.3...v0.3.4) (2026-05-19)


### Features

* normalize maya node contexts ([1cd033b](https://github.com/loonghao/dcc-mcp-maya/commit/1cd033b49d1724436b23d2f80e467b2bd94899de))


### Bug Fixes

* align maya with core 0.17.9 ([82d8ff2](https://github.com/loonghao/dcc-mcp-maya/commit/82d8ff2141a87bdaed8b692525bd7d089cca6786))
* guard cmds file prompts ([4f1d5d0](https://github.com/loonghao/dcc-mcp-maya/commit/4f1d5d0e4d5748cb7f7fe220ff600cd20b43a695))


### Documentation

* mirror testing strategy in zh ([20578d5](https://github.com/loonghao/dcc-mcp-maya/commit/20578d5b0c2caeca7b844b5c98dc7b4f87105bc2))
* refresh readme architecture ([a3f46ba](https://github.com/loonghao/dcc-mcp-maya/commit/a3f46ba631b5a3d334a0117dff67a7b1c68f3116))

## [0.3.3](https://github.com/loonghao/dcc-mcp-maya/compare/v0.3.2...v0.3.3) (2026-05-18)


### Features

* wire maya sidecar remote gateway ([3c377d5](https://github.com/loonghao/dcc-mcp-maya/commit/3c377d5ceac189f29338814a4d23b8b9e87695f5))


### Bug Fixes

* disable in-process gateway for maya sidecar ([59693dd](https://github.com/loonghao/dcc-mcp-maya/commit/59693dd28c1e2bd5ac18799fc00775cce0d11d00))
* harden maya file prompt paths ([6f1dc4f](https://github.com/loonghao/dcc-mcp-maya/commit/6f1dc4fc399c531cf8036a50f0f1fdcfa38bc9ff))

## [0.3.2](https://github.com/loonghao/dcc-mcp-maya/compare/v0.3.1...v0.3.2) (2026-05-18)


### Bug Fixes

* enforce maya affinity and default sidecar ([4caaac8](https://github.com/loonghao/dcc-mcp-maya/commit/4caaac86b7940a6e81d0b2cc8933c78ff6642f75))
* optimize maya affinity compatibility ([fc2e574](https://github.com/loonghao/dcc-mcp-maya/commit/fc2e574482c9b65362492d622273363d227f204c))
* simplify maya affinity manifests ([5b7c78f](https://github.com/loonghao/dcc-mcp-maya/commit/5b7c78f7043170de1f15c416a2f9aa6ce7dce17f))
* suppress Maya crash reporter when opted in ([e91cbb4](https://github.com/loonghao/dcc-mcp-maya/commit/e91cbb47d480d597d7b6385124f3beec8483c3d2))

## [0.3.1](https://github.com/loonghao/dcc-mcp-maya/compare/v0.3.0...v0.3.1) (2026-05-18)


### Bug Fixes

* harden maya small failure paths ([972a01f](https://github.com/loonghao/dcc-mcp-maya/commit/972a01fdd9a93dfad3241bbe66897cc37ff79920))
* quiet maya ci metadata warnings ([7ee7b66](https://github.com/loonghao/dcc-mcp-maya/commit/7ee7b663847dc64aa4a3e317e5c08eb549c81303))


### Documentation

* add README status badges ([4deb7b9](https://github.com/loonghao/dcc-mcp-maya/commit/4deb7b90aa8e08bae7798f6e1ce5ce1f3ac6c1d9))
* update architecture documentation ([d243669](https://github.com/loonghao/dcc-mcp-maya/commit/d243669a11f8677e622ddca306873327d9927852))

## [0.3.0](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.29...v0.3.0) (2026-05-17)


### ⚠ BREAKING CHANGES

* Removes dcc-mcp-ipc and fastmcp dependencies. The MCP server now runs directly inside Maya using dcc-mcp-core's McpHttpServer (MCP 2025-03-26 Streamable HTTP spec).

### Features

* add defaults block to all skill tools.yaml files ([3184be5](https://github.com/loonghao/dcc-mcp-maya/commit/3184be545b5acfa7ae433e0b2482efe0174e4fa3))
* add maya-link/maya-unlink/maya-dev recipes for local development ([c043af9](https://github.com/loonghao/dcc-mcp-maya/commit/c043af9c61461b1a01313fa83c95c7decacacbd2))
* add minimal-mode default tool surface with progressive loading ([#80](https://github.com/loonghao/dcc-mcp-maya/issues/80)) ([a4b8034](https://github.com/loonghao/dcc-mcp-maya/commit/a4b8034bc452184d1d62d71b8a4a0bbd172602a1))
* add skill discovery API, search-hint fields, and test rounds 35-40 ([ec04b4a](https://github.com/loonghao/dcc-mcp-maya/commit/ec04b4a290ac001c266d5dcc95aca3174265521a))
* add SKILL.md lint checker, fix merge conflicts, add pyyaml dev dep ([26c20ba](https://github.com/loonghao/dcc-mcp-maya/commit/26c20bad4c491625bd894f035e581b24a261c6d6))
* adopt core host dispatcher for Maya skills ([#177](https://github.com/loonghao/dcc-mcp-maya/issues/177)) ([c826faa](https://github.com/loonghao/dcc-mcp-maya/commit/c826faa1ca3ddbff2f0e6fb4f4b08fa796a5047e)), closes [#136](https://github.com/loonghao/dcc-mcp-maya/issues/136) [#173](https://github.com/loonghao/dcc-mcp-maya/issues/173) [#176](https://github.com/loonghao/dcc-mcp-maya/issues/176)
* **api:** add batch_validate_nodes, require_any_param, get_param_list helpers; refactor skinning-utils to use validate_node_exists ([5510a1b](https://github.com/loonghao/dcc-mcp-maya/commit/5510a1b46a12c82e29ad6769f9ff30cbc24243da))
* **api:** add dcc_mcp_maya.api — unified skill authoring helpers ([24ff160](https://github.com/loonghao/dcc-mcp-maya/commit/24ff1602920405f3a119e6c7318a4c7c6398f514))
* **api:** add ensure_valid_name, build_context_dict, cross-DCC model helpers; feat(test): add conftest load_and_call helpers + test_skills_round10 (90 tests) ([ff6e8e2](https://github.com/loonghao/dcc-mcp-maya/commit/ff6e8e2e2b1f286b5f8395833be10d41f50f1db1))
* **api:** add require_param, validate_node_exists, validate_node_type helpers; add prompt= to all 172 skill scripts ([eb5387f](https://github.com/loonghao/dcc-mcp-maya/commit/eb5387f2839ae411553fd3bb5d41e6ed28cbcb0d))
* **api:** emit maya_warning on Arnold fallback in create_hdri_dome and create_render_pass; add test_skills_round42 (27 tests) ([6ac6ed4](https://github.com/loonghao/dcc-mcp-maya/commit/6ac6ed41dfbdf71eadfaedba47a49f27e3303544))
* **api:** emit maya_warning on Arnold fallback in load_hdri; achieve 100% coverage (test_skills_round41) ([45c4f2e](https://github.com/loonghao/dcc-mcp-maya/commit/45c4f2e980c657379101aed643f4564741bc1348))
* **capabilities:** add DccCapabilities module, server.get_capabilities(), get_frame_range skill; fix test_round41 port conflict; add test_skills_round44 (47 tests) ([7081b96](https://github.com/loonghao/dcc-mcp-maya/commit/7081b96c5b53fe1a364a6b7861eb68dac5bcdad8))
* **capability:** publish unloaded skills in capability manifest ([#178](https://github.com/loonghao/dcc-mcp-maya/issues/178)) ([2b66124](https://github.com/loonghao/dcc-mcp-maya/commit/2b661243ad9870069e0abae0de78a7c931b040cc)), closes [#174](https://github.com/loonghao/dcc-mcp-maya/issues/174)
* **ci:** add Maya .mod module distribution with offline packaging ([ecdf1b5](https://github.com/loonghao/dcc-mcp-maya/commit/ecdf1b5218855238fdf3820c2cb5cbbfa1921efa))
* **core-0.14.22:** wire tool_exposure + cursor-safe names, typed output helper ([#172](https://github.com/loonghao/dcc-mcp-maya/issues/172)) ([bf1f617](https://github.com/loonghao/dcc-mcp-maya/commit/bf1f61769fead1c64a1c1af05d149e1b514dea31))
* **dispatcher:** add MayaUiDispatcher + MayaUiPump + MayaStandaloneDispatcher ([2d1c869](https://github.com/loonghao/dcc-mcp-maya/commit/2d1c8695f780cd3f64c5058707e2e54768f0f961)), closes [#66](https://github.com/loonghao/dcc-mcp-maya/issues/66)
* **dispatcher:** add submit_async_callable + gateway integration tests ([#85](https://github.com/loonghao/dcc-mcp-maya/issues/85) [#86](https://github.com/loonghao/dcc-mcp-maya/issues/86) [#88](https://github.com/loonghao/dcc-mcp-maya/issues/88)) ([62cb6dc](https://github.com/loonghao/dcc-mcp-maya/commit/62cb6dc0a65f5e9515ab04b341a241b6c7d3a267))
* **dispatcher:** cooperative cancellation + pump overrun stats ([#85](https://github.com/loonghao/dcc-mcp-maya/issues/85)) ([0be12e1](https://github.com/loonghao/dcc-mcp-maya/commit/0be12e1e8bc0fe9bb9623633d24ae101ce37764c))
* **docker:** Add Docker-based multi-version Maya testing support ([39a757b](https://github.com/loonghao/dcc-mcp-maya/commit/39a757bccc7b253d66578ba3d7f7c66ea6cf160e))
* **execute_python:** auto-marshal user code onto Maya's main thread ([e741a3c](https://github.com/loonghao/dcc-mcp-maya/commit/e741a3c5678553263136583c2696218bba93e3dc))
* **execute_python:** single-writer queue for concurrent main-thread marshalling ([edcbd49](https://github.com/loonghao/dcc-mcp-maya/commit/edcbd497a24a15f5e18d3553fce22a6d908c94ef))
* **executor:** universal main-thread safety net + affinity field enforcement ([06f6a92](https://github.com/loonghao/dcc-mcp-maya/commit/06f6a923ac06f28ba1f653e960e8c443602ea63a))
* **gateway:** compact capability manifest + context snapshot ([#163](https://github.com/loonghao/dcc-mcp-maya/issues/163), [#164](https://github.com/loonghao/dcc-mcp-maya/issues/164), [#165](https://github.com/loonghao/dcc-mcp-maya/issues/165)) ([#166](https://github.com/loonghao/dcc-mcp-maya/issues/166)) ([a04158f](https://github.com/loonghao/dcc-mcp-maya/commit/a04158ffff8902c98763f113d4080944fea19437))
* **hotreload:** automatic skill hot-reload without server restart ([39adb42](https://github.com/loonghao/dcc-mcp-maya/commit/39adb4287cc64698c5fde7a4d6b4b9546d1bd9b7))
* migrate to release-please for automated versioning and PyPI publish ([#13](https://github.com/loonghao/dcc-mcp-maya/issues/13)) ([b40acb1](https://github.com/loonghao/dcc-mcp-maya/commit/b40acb1af1a1425df0865ce6e746a8899f242001))
* **plugin:** default gateway mode + non-blocking restart + startup banner ([978069b](https://github.com/loonghao/dcc-mcp-maya/commit/978069b42a8caf7dad2a8a30b2052ddf8d69032a))
* **plugin:** replace MCP menu items with OpenAPI docs and Admin panel links ([86c6649](https://github.com/loonghao/dcc-mcp-maya/commit/86c6649ead2edbaf12cb72160c3f497702b5c6d4))
* **project:** wire dcc-mcp-core register_project_tools into MayaMcpServer ([#576](https://github.com/loonghao/dcc-mcp-maya/issues/576)) ([#169](https://github.com/loonghao/dcc-mcp-maya/issues/169)) ([419bfa1](https://github.com/loonghao/dcc-mcp-maya/commit/419bfa109d1200188ea8ccd581d37bba334324fb))
* **queue:** wedge detection + drain_pending + io action=drain (auto-unwedge) ([aebb08b](https://github.com/loonghao/dcc-mcp-maya/commit/aebb08b72ea09faf057f25fed389a11053c88987))
* **readiness:** wire three-state ReadinessProbe into MayaMcpServer ([#184](https://github.com/loonghao/dcc-mcp-maya/issues/184)) ([#188](https://github.com/loonghao/dcc-mcp-maya/issues/188)) ([932d8ee](https://github.com/loonghao/dcc-mcp-maya/commit/932d8ee7a26d43c56d74dd8717c09e6ab9acb0cf))
* refactor to new architecture — McpHttpServer embedded in Maya ([#8](https://github.com/loonghao/dcc-mcp-maya/issues/8)) ([dca6180](https://github.com/loonghao/dcc-mcp-maya/commit/dca618054d8dc2a841ea949bbbb75ebf36cb6286))
* **resources:** wire Maya scene + producers into core 0.15.0 ResourceRegistry ([#187](https://github.com/loonghao/dcc-mcp-maya/issues/187)) ([#190](https://github.com/loonghao/dcc-mcp-maya/issues/190)) ([8feca51](https://github.com/loonghao/dcc-mcp-maya/commit/8feca51158dda7c30ed499ceb1e30aa810583541))
* **scripting:** spill long inline execute_python to host temp file ([0cf1b59](https://github.com/loonghao/dcc-mcp-maya/commit/0cf1b5997114d6aa514e5d609f268e7465e5cc78))
* **server:** add gateway support + rename plugin to fix namespace collision ([e4733ca](https://github.com/loonghao/dcc-mcp-maya/commit/e4733ca44f695e6b6069121a9cf3e7a73ded7ab9))
* **server:** add is_skill_loaded, get_skill_info to MayaMcpServer; add test_skills_round45 (48 tests) ([cb28026](https://github.com/loonghao/dcc-mcp-maya/commit/cb28026091db66c1105d7aab4654524c6bc41015))
* **server:** auto-include dcc-mcp-core bundled skills by default ([1318bc7](https://github.com/loonghao/dcc-mcp-maya/commit/1318bc7968d8d52c6ceaf6b35f2b0902cc0dfb88))
* **server:** DCC_MCP_MAYA_STRICT_SKILL_SCAN + stale-aware discovery ([#144](https://github.com/loonghao/dcc-mcp-maya/issues/144)) ([4eff2ee](https://github.com/loonghao/dcc-mcp-maya/commit/4eff2ee8a5d9878028f37d7f36536c529570b3b3))
* **server:** DCC_MCP_MAYA_STRICT_SKILL_SCAN + stale-aware discovery ([#144](https://github.com/loonghao/dcc-mcp-maya/issues/144)) ([c6e513a](https://github.com/loonghao/dcc-mcp-maya/commit/c6e513a4d48eec4265deca99ed4547d6f3269d99))
* **server:** drain attached MayaUiDispatcher on stop() ([#85](https://github.com/loonghao/dcc-mcp-maya/issues/85), [#89](https://github.com/loonghao/dcc-mcp-maya/issues/89)) ([664936f](https://github.com/loonghao/dcc-mcp-maya/commit/664936fd8755fed89416ed1503de2f643859619c))
* **server:** register diagnostic IPC handlers for dcc-diagnostics skill ([a17d038](https://github.com/loonghao/dcc-mcp-maya/commit/a17d038d609b28bb1eaa2ae73328ad97785d2f4e))
* **server:** wire Prometheus metrics, job persistence, and gateway routing ([#86](https://github.com/loonghao/dcc-mcp-maya/issues/86), [#87](https://github.com/loonghao/dcc-mcp-maya/issues/87), [#89](https://github.com/loonghao/dcc-mcp-maya/issues/89)) ([a348d36](https://github.com/loonghao/dcc-mcp-maya/commit/a348d364fcd0a467c6a713e1c2fa757f704b9ac7))
* **server:** wire workflows + job recovery knobs ([#145](https://github.com/loonghao/dcc-mcp-maya/issues/145)) ([355449c](https://github.com/loonghao/dcc-mcp-maya/commit/355449cc7e8f1f07f8151d0295df2b5c46df4b14))
* **server:** wire workflows + job recovery knobs ([#145](https://github.com/loonghao/dcc-mcp-maya/issues/145)) ([f73e4f7](https://github.com/loonghao/dcc-mcp-maya/commit/f73e4f7aaf63fefb0227af5d107536fc2b666421))
* **shutdown:** harden plugin for non-cooperative Maya exits ([#186](https://github.com/loonghao/dcc-mcp-maya/issues/186)) ([#189](https://github.com/loonghao/dcc-mcp-maya/issues/189)) ([148e931](https://github.com/loonghao/dcc-mcp-maya/commit/148e93111c7260fa0e54184eb4a7793e35e198bc))
* **sidecar:** Maya-side wire-frame dispatcher — closes the sidecar → DCC loop (RFC [#998](https://github.com/loonghao/dcc-mcp-maya/issues/998) Phase 2) ([#246](https://github.com/loonghao/dcc-mcp-maya/issues/246)) ([4800635](https://github.com/loonghao/dcc-mcp-maya/commit/480063561020da86ced163dfe0b99f9eaecc25a4))
* **sidecar:** opt-in dcc-mcp-server sidecar shim + Maya plug-in (RFC [#998](https://github.com/loonghao/dcc-mcp-maya/issues/998)) ([#244](https://github.com/loonghao/dcc-mcp-maya/issues/244)) ([375fac2](https://github.com/loonghao/dcc-mcp-maya/commit/375fac2a2483235a5ef39f20373367ae7447987e))
* **sidecar:** switch Maya wire to qtserver:// (RFC [#998](https://github.com/loonghao/dcc-mcp-maya/issues/998) Addendum B item 2) ([b92f746](https://github.com/loonghao/dcc-mcp-maya/commit/b92f746ff57b40d730c0d5d513544004878fe70c))
* Skills-first architecture — inline scripts, remove actions layer, SkillCatalog API ([e8a3aac](https://github.com/loonghao/dcc-mcp-maya/commit/e8a3aac8377dd30b18fe07f45a6259890d368811))
* **skills:** add defaults block to tools.yaml for DRY configuration ([9aae495](https://github.com/loonghao/dcc-mcp-maya/commit/9aae495516f3e5583772dbbcc735f25405eaa5ae))
* **skills:** add inputSchema to high-impact tools ([#149](https://github.com/loonghao/dcc-mcp-maya/issues/149)) ([963cf6d](https://github.com/loonghao/dcc-mcp-maya/commit/963cf6dc313d5c810bac0b245fae5582963f2991))
* **skills:** add Maya introspect provider + OpenMaya per-version index ([#117](https://github.com/loonghao/dcc-mcp-maya/issues/117), [#115](https://github.com/loonghao/dcc-mcp-maya/issues/115)) ([c61ca52](https://github.com/loonghao/dcc-mcp-maya/commit/c61ca52822314c88106fda6d0acac60541216370))
* **skills:** add maya-annotation, maya-audio, maya-cache, maya-color-grading, maya-constraints-advanced skills ([766a058](https://github.com/loonghao/dcc-mcp-maya/commit/766a058aac8472e2cb5d2def0379ab22dcf8f1f4))
* **skills:** add maya-blend-shape-utils, maya-xform-utils, maya-spline-ik, maya-gpu-cache, maya-instancer skills ([9666097](https://github.com/loonghao/dcc-mcp-maya/commit/9666097a1021199bde7729aa236c1dce8f8d5efc))
* **skills:** add maya-expressions scripts, maya-mocap, maya-muscle, maya-scene-assembly, maya-proxy-mesh skills ([48102c5](https://github.com/loonghao/dcc-mcp-maya/commit/48102c534be06535b03876fd866d5e1a7f222614))
* **skills:** add maya-fluid, maya-ocean, maya-cloth-sim, maya-grooming, maya-export-preset skills ([25971e2](https://github.com/loonghao/dcc-mcp-maya/commit/25971e201ffc5d08901b83ee905c5064b93cf19e))
* **skills:** add maya-paint-effects, maya-hdri, maya-camera-sequence, maya-namespaces, maya-texture-bake skills ([4b5bbee](https://github.com/loonghao/dcc-mcp-maya/commit/4b5bbee1294a1a46218fb592bbaca7bbb2794ddb))
* **skills:** add maya-scripting, maya-utility, maya-pipeline skills ([1da44ae](https://github.com/loonghao/dcc-mcp-maya/commit/1da44ae1f52dd1f14d9bb4b3406d808f1605f384))
* **skills:** add maya-shot-export, maya-material-library, maya-toon, maya-nparticles, maya-render-farm skills ([5e8920a](https://github.com/loonghao/dcc-mcp-maya/commit/5e8920a5e2a8a465faebe5ad3a789571d687550e))
* **skills:** add maya-skinning-utils, maya-rig-utils, maya-render-passes, maya-pose-library, maya-light-rig skills ([afb86a8](https://github.com/loonghao/dcc-mcp-maya/commit/afb86a8fbf645b6cc081459217db15f0cf83e212))
* **skills:** add mtoa plugin availability guards to all 5 maya-arnold-aov scripts; add test_skills_round43 (28 tests) ([c2bc336](https://github.com/loonghao/dcc-mcp-maya/commit/c2bc336b069355accb749031b373ff1aacbba15a))
* **skills:** add ToolAnnotations and SkillGroup to all 64 skills ([e41a1a1](https://github.com/loonghao/dcc-mcp-maya/commit/e41a1a175c72a3dff4959f25b6ab82ee2d8fa4bd))
* **skills:** annotate bundled tools.yaml with execution/affinity ([#84](https://github.com/loonghao/dcc-mcp-maya/issues/84)) ([#91](https://github.com/loonghao/dcc-mcp-maya/issues/91)) ([1b63b82](https://github.com/loonghao/dcc-mcp-maya/commit/1b63b82c42d4fd7f0c76fe41dcc563aa5a91123a))
* **skills:** elevate maya-scripting as primary fall-through entry (bitter-lesson) ([c2a5ac2](https://github.com/loonghao/dcc-mcp-maya/commit/c2a5ac2e6f25cbe15d2057b819e259505a7dc454)), closes [#114](https://github.com/loonghao/dcc-mcp-maya/issues/114)
* **skills:** implement layered skill architecture with explicit routing ([#100](https://github.com/loonghao/dcc-mcp-maya/issues/100)) ([f24f4c7](https://github.com/loonghao/dcc-mcp-maya/commit/f24f4c7e4bc8e4890f8f57e39efc85aeff36663e))
* **skills:** maya-render-farm honours cooperative cancellation ([#85](https://github.com/loonghao/dcc-mcp-maya/issues/85)) ([6d0db98](https://github.com/loonghao/dcc-mcp-maya/commit/6d0db98889e907f46724f51acf581a4f43b09d26))
* **skills:** migrate all 369 skill scripts to dcc_mcp_core.skill API ([fb7a926](https://github.com/loonghao/dcc-mcp-maya/commit/fb7a92600190cf601935f58e0aa07e63a9f8b6e3))
* **skills:** restore 10 bundled skills for mayapy E2E coverage ([#180](https://github.com/loonghao/dcc-mcp-maya/issues/180)) ([253280c](https://github.com/loonghao/dcc-mcp-maya/commit/253280cf46ddde9556e798e70add51fc480e02b1))
* **skills:** Skills SOP — 179+ Maya MCP actions, E2E coverage, multi-instance tests ([f211cbd](https://github.com/loonghao/dcc-mcp-maya/commit/f211cbdbe0ada022866d766ead2fa465bd3a7b8d))


### Bug Fixes

* Add mayapy availability check and lint fixes for CI ([21089e9](https://github.com/loonghao/dcc-mcp-maya/commit/21089e9bb9d78dd0ceadf2c2704b4a8478e3300c))
* align maya CI with core 0.15.9 ([27707ac](https://github.com/loonghao/dcc-mcp-maya/commit/27707ac067f0c5eab8be05ec2a9e079235170be8))
* align MayaMcpServer with DccServerBase 0.15.9 ([783dacc](https://github.com/loonghao/dcc-mcp-maya/commit/783daccc6fa090f77f4c20a24e4e5ae30cf23f72))
* align with dcc-mcp-core 0.14.13 API (find_skills -&gt; search_skills) ([185e164](https://github.com/loonghao/dcc-mcp-maya/commit/185e16412fed9c9b07c7bdde53a9853623ab2135))
* **annotation:** use hasattr check for standalone cmds.annotate detection ([9d6b89a](https://github.com/loonghao/dcc-mcp-maya/commit/9d6b89a833d5eb61240df64d66ad108271178d7c))
* Apply ruff format to resolve formatting issues ([2d43a7e](https://github.com/loonghao/dcc-mcp-maya/commit/2d43a7e5bcd658a3647d4da67f15aacbf7a9d445))
* **ci:** exclude integration tests from standard CI run ([3eb3f20](https://github.com/loonghao/dcc-mcp-maya/commit/3eb3f200548976b94e4633600930e2ff013f9db2))
* **ci:** exclude packaging marker from default test run and fix lint issues ([e08012b](https://github.com/loonghao/dcc-mcp-maya/commit/e08012b635849e96ea4cd76e5c74c64acde416a3))
* **ci:** fix e2e PYTHONPATH expansion and narrow test collection ([dec6763](https://github.com/loonghao/dcc-mcp-maya/commit/dec6763fcb1c14d53263aa75db23d52909ec8340))
* **ci:** fix ruff I001 import order and annotator idempotency ([10b97bb](https://github.com/loonghao/dcc-mcp-maya/commit/10b97bb7bd393ea3c9f9c9c8661c026364eada38))
* **ci:** fix SSL certificate failure in assemble step on Maya 2022/2023 ([46fd348](https://github.com/loonghao/dcc-mcp-maya/commit/46fd3482b60e591aa43d43000dfda1d4d2d76b78))
* **ci:** format diagnostics.py and fix test_start_server assertion ([a2e3c54](https://github.com/loonghao/dcc-mcp-maya/commit/a2e3c54b4a3fe9d6f3cee1c39dd3d68272fa4e99))
* **ci:** install pytest deps into mayapy before running e2e tests ([404df33](https://github.com/loonghao/dcc-mcp-maya/commit/404df332ce5ad42bccfe7e663e16508dda595241))
* **ci:** require Python 3.8+ for dcc-mcp-core 0.17.3 and stub _config in tests ([8fbb44c](https://github.com/loonghao/dcc-mcp-maya/commit/8fbb44c8bf3cfa99a2f4452172898be9fa294451))
* **ci:** update e2e.yml for new assemble output paths ([9567833](https://github.com/loonghao/dcc-mcp-maya/commit/956783310cd0c0c132a0b00783025e022f0ce7e5))
* **ci:** use ubuntu-22.04 for Python 3.7 (ubuntu-latest is 24.04, dropped 3.7) ([#12](https://github.com/loonghao/dcc-mcp-maya/issues/12)) ([ccda505](https://github.com/loonghao/dcc-mcp-maya/commit/ccda505d4fb21a08260cbdc7e36a409fcd70e3b3))
* **deps:** bump dcc-mcp-core to 0.14.19 for three-tier gateway election ([#143](https://github.com/loonghao/dcc-mcp-maya/issues/143)) ([3a78593](https://github.com/loonghao/dcc-mcp-maya/commit/3a78593bedbc31c72702919d4ae105603e43aee6))
* **deps:** bump dcc-mcp-core to 0.14.19 for three-tier gateway election ([#143](https://github.com/loonghao/dcc-mcp-maya/issues/143)) ([23387e0](https://github.com/loonghao/dcc-mcp-maya/commit/23387e09f5b46938c14845fcd409504225f175bb))
* **docs:** validate VitePress build on PRs ([#234](https://github.com/loonghao/dcc-mcp-maya/issues/234)) ([8645a56](https://github.com/loonghao/dcc-mcp-maya/commit/8645a5693d2bdf30399de700f39375466bd3fd82))
* **e2e:** exclude packaging marker from unit test step in e2e workflow ([f558bd3](https://github.com/loonghao/dcc-mcp-maya/commit/f558bd35a938c41a7085aecbc61319f916d5147e))
* **e2e:** fix annotation, metadata, script node and Python 3.7 test failures ([ac46ac4](https://github.com/loonghao/dcc-mcp-maya/commit/ac46ac447b96488a4ec58068a4d3ee9f69ce2079))
* **e2e:** fix deformer E2E tests and mark HTTP tool-call tests as xfail ([592be22](https://github.com/loonghao/dcc-mcp-maya/commit/592be2284471bf5f8a570d468b293b250210bb23))
* **e2e:** lazy-import requests in GatewayTestClient to fix E2E conftest loading ([d913259](https://github.com/loonghao/dcc-mcp-maya/commit/d91325975b70e42f462f4959bc775f2d17e146e3))
* **e2e:** resolve all e2e test failures ([eff4f31](https://github.com/loonghao/dcc-mcp-maya/commit/eff4f31d20ea81ae4f1a1e7ac73797ecfc683f7a))
* ensure Python 3.7+ compatibility across all source files ([#10](https://github.com/loonghao/dcc-mcp-maya/issues/10)) ([8952145](https://github.com/loonghao/dcc-mcp-maya/commit/8952145390a381ad677250cf84dc5f5350048937))
* exclude __skill__*/__group__* stubs from tools/list (issue [#174](https://github.com/loonghao/dcc-mcp-maya/issues/174)) ([#185](https://github.com/loonghao/dcc-mcp-maya/issues/185)) ([05e1d6a](https://github.com/loonghao/dcc-mcp-maya/commit/05e1d6ae3f4a52b254d19fac155149ac93fb5490))
* **execute_python:** default MayaOutputCapture to no-op; opt-in via env var ([b62a7b1](https://github.com/loonghao/dcc-mcp-maya/commit/b62a7b1684fddd9fa4e4b969227953541043964d))
* **executor:** honor tools.yaml affinity: any at runtime ([#168](https://github.com/loonghao/dcc-mcp-maya/issues/168)) ([f17ea96](https://github.com/loonghao/dcc-mcp-maya/commit/f17ea96287d1a10436060f43542fe43747cc3c1c))
* **executor:** replace catalog.set_in_process_executor with register_handler for core 0.14.14 ([a829f74](https://github.com/loonghao/dcc-mcp-maya/commit/a829f748a987bab4227790c519a55bdb04182300)), closes [#122](https://github.com/loonghao/dcc-mcp-maya/issues/122)
* **executor:** wrap dispatcher errors + pass DeferredToolResult through ([#151](https://github.com/loonghao/dcc-mcp-maya/issues/151), [#153](https://github.com/loonghao/dcc-mcp-maya/issues/153)) ([9eef36b](https://github.com/loonghao/dcc-mcp-maya/commit/9eef36b61bb8214c57bcadb526ec8266984189a9))
* harden ci compatibility tests ([392d77c](https://github.com/loonghao/dcc-mcp-maya/commit/392d77c97b293b3d7728843ddcc605c112d5f806))
* harden Maya plugin threading and execute_python ([3ef789a](https://github.com/loonghao/dcc-mcp-maya/commit/3ef789a6f4cade4d44ecc5c5221fbcfa276ab671)), closes [#211](https://github.com/loonghao/dcc-mcp-maya/issues/211) [#212](https://github.com/loonghao/dcc-mcp-maya/issues/212) [#213](https://github.com/loonghao/dcc-mcp-maya/issues/213) [#214](https://github.com/loonghao/dcc-mcp-maya/issues/214) [#215](https://github.com/loonghao/dcc-mcp-maya/issues/215) [#216](https://github.com/loonghao/dcc-mcp-maya/issues/216) [#217](https://github.com/loonghao/dcc-mcp-maya/issues/217) [#218](https://github.com/loonghao/dcc-mcp-maya/issues/218)
* **lint:** remove unused call import and fix import order in test_skills_round46 ([186d4f1](https://github.com/loonghao/dcc-mcp-maya/commit/186d4f12e276b703af3474f091a9585d0b94293d))
* make get_maya_version_string thread-safe with caching ([cac7828](https://github.com/loonghao/dcc-mcp-maya/commit/cac782846dd7c0f428dbd65e23487cc1b1fc1b1e))
* make get_maya_version_string thread-safe without breaking unit tests ([84de7fd](https://github.com/loonghao/dcc-mcp-maya/commit/84de7fd9a039ebf82871a5b326cbf79302fde0aa))
* **maya:** commandPort hygiene and timeout_hint_secs in dispatcher ([#249](https://github.com/loonghao/dcc-mcp-maya/issues/249)) ([c866f8a](https://github.com/loonghao/dcc-mcp-maya/commit/c866f8aa6cf6368da06d1d57b98bfcaf88434ccf))
* **maya:** delegate gateway election to sidecar when SIDECAR=1 ([24639e4](https://github.com/loonghao/dcc-mcp-maya/commit/24639e4b295794a25a7b6b153b567752682bbf88))
* **packaging:** add README.txt fallback in assemble_mod when file not in git checkout ([cf61cc0](https://github.com/loonghao/dcc-mcp-maya/commit/cf61cc055b2a1e4ccec7050bcc13a488a9c677f1))
* **packaging:** add README.txt to git tracking (was excluded by *.txt in .gitignore) ([a90ac8e](https://github.com/loonghao/dcc-mcp-maya/commit/a90ac8e2dd6633703fc80d68e4b16d208cca25f2))
* **packaging:** ensure packaged .mod module works in Maya standalone/batch mode ([b36f689](https://github.com/loonghao/dcc-mcp-maya/commit/b36f689eab0c07750124dce96501d21455e17921))
* **packaging:** replace pip download with PyPI JSON API for cross-platform wheel retrieval ([9331ca3](https://github.com/loonghao/dcc-mcp-maya/commit/9331ca3e2d6e5c91c14aeccd46d250a25254914e))
* **packaging:** replace pip download with PyPI JSON API for cross-platform wheel retrieval ([85ca7c8](https://github.com/loonghao/dcc-mcp-maya/commit/85ca7c83e0c358f5b18fd84a93646a915f308a09))
* **plugin:** defer startup via evalDeferred when autoloaded in interactive Maya ([7653020](https://github.com/loonghao/dcc-mcp-maya/commit/765302045e3a97fda83ceb5c103f08df5c033187))
* **plugin:** disable Maya AutoSave for the duration of MCP session ([9d7b836](https://github.com/loonghao/dcc-mcp-maya/commit/9d7b836c6490f90f00585777d679d41074488124))
* **plugin:** export DCC_MCP_PYTHON_EXECUTABLE / init snippet before server start ([2f57c4e](https://github.com/loonghao/dcc-mcp-maya/commit/2f57c4ea124a9054f6b071abaebdf826cb5b6d05)), closes [#63](https://github.com/loonghao/dcc-mcp-maya/issues/63)
* **plugin:** guard sidecar spawn when handle still set ([e842703](https://github.com/loonghao/dcc-mcp-maya/commit/e8427031444704d4711f9229ca35ac915429c8f1))
* **plugin:** OpenAPI docs uses instance URL, Admin uses gateway URL ([db93dc3](https://github.com/loonghao/dcc-mcp-maya/commit/db93dc3e5d38703056bb34fb74bdd03444e01a87))
* **plugin:** robust cleanup in uninitializePlugin + stale instance warning ([#130](https://github.com/loonghao/dcc-mcp-maya/issues/130)) ([d993e11](https://github.com/loonghao/dcc-mcp-maya/commit/d993e1126dafbf1b44224858137e1d782de2c507))
* **plugin:** stop sidecar on Restart MCP Server ([7bc41f2](https://github.com/loonghao/dcc-mcp-maya/commit/7bc41f2aa325935d6389486ecce41a8f39786ea2))
* **plugin:** suppress commandPort security warning at startup ([#148](https://github.com/loonghao/dcc-mcp-maya/issues/148)) ([14375aa](https://github.com/loonghao/dcc-mcp-maya/commit/14375aad9dd462d56779e0610815b387b710f022))
* **plugin:** unify sidecar + in-process FileRegistry directory (split-brain gateway election) ([2a916eb](https://github.com/loonghao/dcc-mcp-maya/commit/2a916eba67a231566f3b231c80024dc0483b5eeb))
* **plugin:** use gateway URL for OpenAPI docs and Admin panel ([16b1f21](https://github.com/loonghao/dcc-mcp-maya/commit/16b1f21f2090cdc1fd6ec79dd345388cb4ce99aa))
* **plugin:** use maya.api.OpenMaya (API 2.0) to resolve MFnPlugin AttributeError ([4653cd3](https://github.com/loonghao/dcc-mcp-maya/commit/4653cd3c7e776ba0d6d4782ab4fe13e4786bcd4e))
* prune Maya log files on startup ([#207](https://github.com/loonghao/dcc-mcp-maya/issues/207)) ([d8d621b](https://github.com/loonghao/dcc-mcp-maya/commit/d8d621b36a64b7cc72b0902ac88bb1d373c5fa60))
* **pyexec:** auto-correct DCC_MCP_PYTHON_EXECUTABLE when set to a GUI binary ([#129](https://github.com/loonghao/dcc-mcp-maya/issues/129)) ([ae1c74f](https://github.com/loonghao/dcc-mcp-maya/commit/ae1c74f9625cb92ff98c14ce0e262e0217442b18))
* **release:** add workflow_dispatch input for manual build-mod; fix Python 3.14-&gt;3.12 ([69c10d1](https://github.com/loonghao/dcc-mcp-maya/commit/69c10d1befc4b79caf0d868e9331cf43ed7de1f8))
* **release:** use inputs.tag_name as fallback for version/tag in manual workflow dispatch ([60cea92](https://github.com/loonghao/dcc-mcp-maya/commit/60cea920710d50dfd5f0d7fae9e848ebede842a3))
* **release:** use PERSONAL_ACCESS_TOKEN for release-please PR creation ([#16](https://github.com/loonghao/dcc-mcp-maya/issues/16)) ([ed795a8](https://github.com/loonghao/dcc-mcp-maya/commit/ed795a8608539111e69c1a0d5c7959eddef8598a))
* Remove unused imports and blank line whitespace ([4b7e6ef](https://github.com/loonghao/dcc-mcp-maya/commit/4b7e6eff83322fff3cf1ad98b543137e7e3688f1))
* **render:** capture_viewport falls back to off-screen render ([#152](https://github.com/loonghao/dcc-mcp-maya/issues/152)) ([a7191c1](https://github.com/loonghao/dcc-mcp-maya/commit/a7191c1323f8d9ca5983842b554f69e4266c4ccd))
* resolve CI failures and clean up repo ([eb68c2d](https://github.com/loonghao/dcc-mcp-maya/commit/eb68c2da7fce5ca879cbe5daa6bae4ea807083e0))
* resolve ci failures for core 0.17.6 ([0b1e34f](https://github.com/loonghao/dcc-mcp-maya/commit/0b1e34fd23b094b4123d397b53742955a5c38891))
* resolve F401 lint errors in __init__.py and _skill_loader.py ([13fcbf8](https://github.com/loonghao/dcc-mcp-maya/commit/13fcbf8aa44a620f4649bf8966cf1c7987ea338e))
* **safe-session:** remove cmds.* dialog monkey-patch (crashes Maya on file new / Arnold) ([3b88ee7](https://github.com/loonghao/dcc-mcp-maya/commit/3b88ee77be0ab2dccf34175110e0b2ab2daa3004))
* **scripting:** cooperative defer cancellation + native stdout capture ([#151](https://github.com/loonghao/dcc-mcp-maya/issues/151), [#153](https://github.com/loonghao/dcc-mcp-maya/issues/153)) ([fb04a8f](https://github.com/loonghao/dcc-mcp-maya/commit/fb04a8f44e3aa9d995ff62b5bc00579a75f6e492))
* **scripting:** wire minimal skill handlers after load ([cf94be7](https://github.com/loonghao/dcc-mcp-maya/commit/cf94be7a0a0db1cb888eb543e96caff02ddb5f99))
* serialize mayapy standalone dispatch ([1ebabec](https://github.com/loonghao/dcc-mcp-maya/commit/1ebabec7f51bead3d9814a978a5875f46e07491b))
* serialize standalone maya dispatch globally ([8dd10cd](https://github.com/loonghao/dcc-mcp-maya/commit/8dd10cd1b5022f26bb038e8f70eb53b59e65870d))
* **server:** clear job_storage_path when empty string disables persistence ([178df6c](https://github.com/loonghao/dcc-mcp-maya/commit/178df6cce8370ab7436dea1c463e062392cf29d7))
* **server:** correctly call main(**params) in in-process executor ([#108](https://github.com/loonghao/dcc-mcp-maya/issues/108)) ([6f50992](https://github.com/loonghao/dcc-mcp-maya/commit/6f5099211708c57db2e0b30a66f1eccd5e432be1))
* **server:** pass DccServerOptions with options= keyword ([6f6f3a9](https://github.com/loonghao/dcc-mcp-maya/commit/6f6f3a9930087d911036268342c3acb5fce871e2))
* **server:** restore module-level _server_instance for plugin compatibility ([3a618dd](https://github.com/loonghao/dcc-mcp-maya/commit/3a618dd58d133f111291a8eabe6f3e250f459b52))
* **server:** wire in-process executor on dispatcher attach ([#142](https://github.com/loonghao/dcc-mcp-maya/issues/142)) ([597793f](https://github.com/loonghao/dcc-mcp-maya/commit/597793f0304950ac81884976785d5a98ee815d47))
* **server:** wire in-process executor on dispatcher attach ([#142](https://github.com/loonghao/dcc-mcp-maya/issues/142)) ([d66f1b4](https://github.com/loonghao/dcc-mcp-maya/commit/d66f1b49e15afffd363abe54b19137b359458583))
* set non-core tool groups to default_active: false for progressive exposure ([82d1c0f](https://github.com/loonghao/dcc-mcp-maya/commit/82d1c0f4c094b3ee5460b21a86d43986cfe68180))
* **sidecar:** route qtserver dispatch through execute_in_process so affinity is respected ([9856983](https://github.com/loonghao/dcc-mcp-maya/commit/9856983a5a1ddc41146fe886afabfaf6e4260aa7))
* **skills:** deduplicate bundled skill ownership ([#232](https://github.com/loonghao/dcc-mcp-maya/issues/232)) ([dcb4cda](https://github.com/loonghao/dcc-mcp-maya/commit/dcb4cda7e5fa9b3d9fbc8bbdae03d00b9031bee9))
* **skills:** normalize execute_python/execute_mel params + capture stdout ([#150](https://github.com/loonghao/dcc-mcp-maya/issues/150), [#151](https://github.com/loonghao/dcc-mcp-maya/issues/151), [#153](https://github.com/loonghao/dcc-mcp-maya/issues/153)) ([4c0eb7e](https://github.com/loonghao/dcc-mcp-maya/commit/4c0eb7e00717e0b3074305ceb11cafb4f1fd62f8))
* Skip get_capabilities tests until method is implemented ([fb4e626](https://github.com/loonghao/dcc-mcp-maya/commit/fb4e6264f3a97a00157d038b902df4434ae9b1dc))
* Skip test_skills_round44 when DccCapabilities unavailable ([c743c6c](https://github.com/loonghao/dcc-mcp-maya/commit/c743c6cedacc23d93e5a81c563a80fcc88573cb1))
* skip unsafe mayapy shutdown hook ([40a8a56](https://github.com/loonghao/dcc-mcp-maya/commit/40a8a56745e24698082af37d00bdfd9ee33b163f))
* stabilize ci with core 0.17.6 ([da1a7b6](https://github.com/loonghao/dcc-mcp-maya/commit/da1a7b68a6bd837267925e8f1a94ad98381f7c12))
* stabilize Maya CI against dcc-mcp-core 0.15.9 ([9a5b575](https://github.com/loonghao/dcc-mcp-maya/commit/9a5b57564d6ccb6c9fd3adcd02a6a6f4c600cff9))
* stabilize Maya MCP execution and discovery ([2e95e37](https://github.com/loonghao/dcc-mcp-maya/commit/2e95e372539f2e7d54b5ef749ad167b5cb9d62f7))
* stabilize Maya standalone E2E on core 0.15.9 ([9459c6e](https://github.com/loonghao/dcc-mcp-maya/commit/9459c6e8e617538ae5300094ef855c7b0b798cb0))
* stabilize mayapy ci execution ([6cb4c79](https://github.com/loonghao/dcc-mcp-maya/commit/6cb4c79cbc94dd0ebcfaeafbe1b5ef476302d425))
* support core dispatch in standalone maya ([59e5d69](https://github.com/loonghao/dcc-mcp-maya/commit/59e5d69bb4d65bd3b77ff3e5d4c4d0f0232eb3a8))
* **test:** force ImportError in test_with_maya_import_error via patch.dict ([05d0278](https://github.com/loonghao/dcc-mcp-maya/commit/05d02785b69bb0c9fd7796ce8b330db39d7704b3))
* **tests:** fix Python 3.7 compat and lint in test_skills_round45 ([e88d0f4](https://github.com/loonghao/dcc-mcp-maya/commit/e88d0f4a5ae87d842b77b3dbc3cd71095c780b41))
* **tests:** make search_skills mock assertions Python 3.7 compatible ([d197ece](https://github.com/loonghao/dcc-mcp-maya/commit/d197ecede363906a3aa01c4e7e7efaf2029a3688))
* **tests:** relax maya-scene tool assertion for progressive loading ([#71](https://github.com/loonghao/dcc-mcp-maya/issues/71)) ([d044ee8](https://github.com/loonghao/dcc-mcp-maya/commit/d044ee8a8eb61a3556fcce066a4dc869a1695eca))
* **tests:** relax tool assertions for progressive skill loading ([#77](https://github.com/loonghao/dcc-mcp-maya/issues/77)) ([0e773ef](https://github.com/loonghao/dcc-mcp-maya/commit/0e773ef5ef5ff444d105f4a8235ca086bdcd34be))
* **tests:** update E2E assertions for bare tool names (dcc-mcp-core 0.14.1+) ([ea5ff30](https://github.com/loonghao/dcc-mcp-maya/commit/ea5ff30a089df50acf406bbd30adc863809fdbb3))
* **tests:** use tuple indexing for mock.call kwargs on Python 3.7 ([4152a20](https://github.com/loonghao/dcc-mcp-maya/commit/4152a204e5ccd3a103385603dfb76e6eca70de3a))
* **test:** update e2e test for progressive skill/group loading ([17f41c8](https://github.com/loonghao/dcc-mcp-maya/commit/17f41c816e4e9bd3aa6a7809e744696950884ef6))
* **test:** update E2E tool name assertions for core 0.13+ naming convention ([dbf54fb](https://github.com/loonghao/dcc-mcp-maya/commit/dbf54fb93b508c333649a3aebb994208f4a84e9b))
* **test:** update test_skills_round34 for ToolAnnotations/SkillGroup SKILL.md format ([04be232](https://github.com/loonghao/dcc-mcp-maya/commit/04be2320bf1f9dc0bddd6e292ab8ceb0479b7423))
* **test:** update tool name assertions for core 0.13+ naming convention ([e4ed560](https://github.com/loonghao/dcc-mcp-maya/commit/e4ed560bb92752f5c5ff64df7ed2805cb9ca7eb0))
* **test:** use correct param name for activate_tool_group ([18c8ddb](https://github.com/loonghao/dcc-mcp-maya/commit/18c8ddb89dc28dd69b07851df131502bfbfad049))
* update justfile to use create_skill_server (renamed in core 0.13+) ([#74](https://github.com/loonghao/dcc-mcp-maya/issues/74)) ([13eb584](https://github.com/loonghao/dcc-mcp-maya/commit/13eb584159f21f168445e4c27b859cee7b59824c))
* Upgrade upload-artifact to v4 ([43dc989](https://github.com/loonghao/dcc-mcp-maya/commit/43dc98939397321423462c56dec232fc03c3d498))
* **version-probe:** avoid cmds.about off main thread ([a15839f](https://github.com/loonghao/dcc-mcp-maya/commit/a15839f40b8a96537f7313daeadd08a70fe09866))


### Code Refactoring

* align Maya adapter with core contracts ([56e520c](https://github.com/loonghao/dcc-mcp-maya/commit/56e520cbf7d3a82ab3ddb6200cd5c30d1ac8eeac))
* align with dcc-mcp-core 0.13 API ([11b2e54](https://github.com/loonghao/dcc-mcp-maya/commit/11b2e54e641dc45242cffb5ac3afb051419862d8))
* **api:** fix Python 3.7 type annotations; refactor 14 skill scripts to use validate_node_exists/batch_validate_nodes; add test_skills_round26 (61 tests) ([f566c19](https://github.com/loonghao/dcc-mcp-maya/commit/f566c19d1945101bcc32d7144d001ac186fb5ec2))
* **api:** replace hand-written objExists guards with validate_node_exists/batch_validate_nodes in maya-attributes, maya-scene, maya-uv-ops, maya-constraints, maya-materials (34 files, 36 objExists removed); add test_skills_round27 (42 tests) ([6eacdee](https://github.com/loonghao/dcc-mcp-maya/commit/6eacdeee65a0ee8012ce3d0230206d833e948805))
* **dispatcher:** adopt core HostUiDispatcherBase for Maya UI thread ([b7e4aa5](https://github.com/loonghao/dcc-mcp-maya/commit/b7e4aa5e75a56b8f7578866851f1fa749489e998))
* **dispatcher:** split dispatcher.py into a dispatcher/ directory module ([#131](https://github.com/loonghao/dcc-mcp-maya/issues/131)) ([a2d6c7c](https://github.com/loonghao/dcc-mcp-maya/commit/a2d6c7c398011b36f30f7e401b07b60b71c57540))
* narrow typed output exception handling ([6ffdd21](https://github.com/loonghao/dcc-mcp-maya/commit/6ffdd21065a120f27409f36df0558a5a628350b9))
* **packaging:** generate .mod file at install time from module-info.json ([333a665](https://github.com/loonghao/dcc-mcp-maya/commit/333a665297ec61d00530ef29f24d3ad57d828738))
* **packaging:** rewrite install scripts and add portable/pipeline ZIP variants ([c01cda5](https://github.com/loonghao/dcc-mcp-maya/commit/c01cda55444ebd59cdcf17bb5e97e9e70b310ab9))
* **plugin:** add maya_useNewAPI(); simplify to direct API 2.0 import ([30204b8](https://github.com/loonghao/dcc-mcp-maya/commit/30204b8b42b650dc2019e847448be3ed170fe280))
* reduce bundled skills from 64 to 12 core pipeline skills ([2c57f0d](https://github.com/loonghao/dcc-mcp-maya/commit/2c57f0d212140f6fff23a228d6fd1660e4308763))
* remove legacy gateway toggles and align scripting surface ([4933a04](https://github.com/loonghao/dcc-mcp-maya/commit/4933a041d5e3b208fd402d2200c9eac9285f5f69))
* **safe-session:** remove _safe_session module entirely ([c9bfb5c](https://github.com/loonghao/dcc-mcp-maya/commit/c9bfb5c41c53e880e0b3c8ee8f26a173eb6d4a41))
* **server:** migrate to create_skill_manager API + remove dead executor code ([#23](https://github.com/loonghao/dcc-mcp-maya/issues/23)) ([f0e14da](https://github.com/loonghao/dcc-mcp-maya/commit/f0e14da94d021b5fc0ebb110bf9405a39bd07c4f))
* **server:** split MayaMcpServer per SRP into env / executor / loader / probe / transport modules ([#133](https://github.com/loonghao/dcc-mcp-maya/issues/133)) ([58043dc](https://github.com/loonghao/dcc-mcp-maya/commit/58043dc8a4223e08f9fbc35baf02afe0ace26a11))
* **skills:** bulk migrate 136 scripts from cmds.objExists to validate_node_exists; add test_skills_round29 (25 tests) ([c0a4bab](https://github.com/loonghao/dcc-mcp-maya/commit/c0a4babd00bee1ca115b9353aa9c94ce6a709f95))
* **skills:** migrate 18 cmds.objExists guards to validate_node_exists; add test_skills_round31 (70 tests); fix ruff E741 in test_round30 ([0ca9756](https://github.com/loonghao/dcc-mcp-maya/commit/0ca9756a3a5644549dbc4e0067c47e93e55fe539))
* **skills:** migrate 26 list-comp cmds.objExists to batch_validate_nodes; add test_skills_round32 (76 tests) ([951c3bf](https://github.com/loonghao/dcc-mcp-maya/commit/951c3bfdde3bacb628aaaafa114fc512e8c29066))
* **skills:** migrate 44 cmds.objExists guards to validate_node_exists/batch_validate_nodes; add test_skills_round30 (36 tests) ([0b665cd](https://github.com/loonghao/dcc-mcp-maya/commit/0b665cdd265ff05fdf0ec83c8689b2634320ab6f))
* **skills:** migrate all 369 skill scripts to dcc_mcp_maya.api ([c4a4552](https://github.com/loonghao/dcc-mcp-maya/commit/c4a4552dd1d55c4a85d9616064b0f90001eaeeb3))
* **skills:** migrate all skills to sibling-file pattern (dcc-mcp-core [#356](https://github.com/loonghao/dcc-mcp-maya/issues/356)) ([#90](https://github.com/loonghao/dcc-mcp-maya/issues/90)) ([2598538](https://github.com/loonghao/dcc-mcp-maya/commit/259853848cfb71aa17261aa01e83b43dfabef6c2))
* **skills:** migrate maya-mash, maya-selection, maya-xgen 15 scripts to skill_entry style; update test_skills_round13 for new API; add test_skills_round28 (49 tests) ([d494184](https://github.com/loonghao/dcc-mcp-maya/commit/d494184e7591622612e0a8d6d569f4526c5049bb))
* split Maya registration into phases ([#208](https://github.com/loonghao/dcc-mcp-maya/issues/208)) ([ac686c0](https://github.com/loonghao/dcc-mcp-maya/commit/ac686c09783b3d5066d0946efba60c410f50bf94))
* split standalone e2e scenarios ([fda8c59](https://github.com/loonghao/dcc-mcp-maya/commit/fda8c59495c6428985c1f3fbf0e34237f81b825a))
* **test:** split progressive-loading test into two focused tests ([8483640](https://github.com/loonghao/dcc-mcp-maya/commit/8483640da4d1382c01db2c8c872ac8d736bd3a20))
* use DccServerBase from dcc-mcp-core ([#54](https://github.com/loonghao/dcc-mcp-maya/issues/54)) ([906779d](https://github.com/loonghao/dcc-mcp-maya/commit/906779d84d931755dd7838e236d8f2348e3df6b1))


### Documentation

* add AI-friendly documentation and fix VitePress navigation ([a3c7ac0](https://github.com/loonghao/dcc-mcp-maya/commit/a3c7ac0701ee6bbd0097567e1a960563dca43a6c))
* **advanced:** document defer=True long-running script workflow ([#153](https://github.com/loonghao/dcc-mcp-maya/issues/153)) ([927471c](https://github.com/loonghao/dcc-mcp-maya/commit/927471c0819fbe0d866fb8b24d37fc34f70a390e))
* **agents:** link upstream dcc-mcp-core llms.txt as authoritative API reference ([#134](https://github.com/loonghao/dcc-mcp-maya/issues/134)) ([6f285ee](https://github.com/loonghao/dcc-mcp-maya/commit/6f285eebc32c3f13bdace24eaf638b3d2b4297a3))
* document bundled skills, IPC diagnostics, and include_bundled param ([ce01865](https://github.com/loonghao/dcc-mcp-maya/commit/ce018656d5a5950f7e88c1af02a655619bf7138c))
* **env:** document DCC_MCP_MAYA_EXCLUDE_STUBS_FROM_TOOLS_LIST ([#238](https://github.com/loonghao/dcc-mcp-maya/issues/238)) ([48af9ea](https://github.com/loonghao/dcc-mcp-maya/commit/48af9ea904b60e082bf0aeb04a8639c32f2ae665))
* fix core dependency version inconsistency ([633a9be](https://github.com/loonghao/dcc-mcp-maya/commit/633a9be7413bc83c6aa993698ebee96a79d7cd84))
* fix core dependency version inconsistency in llms.txt and llms-full.txt ([9f39a09](https://github.com/loonghao/dcc-mcp-maya/commit/9f39a0978dca92760bb7b090544b0ab6c8135c46))
* fix tool/skill count errors and add README_zh.md ([6bcca3f](https://github.com/loonghao/dcc-mcp-maya/commit/6bcca3f15a407647cb33b32d2d5cc08652da570a))
* fix tool/skill count errors and add README_zh.md ([33c609c](https://github.com/loonghao/dcc-mcp-maya/commit/33c609cf7294a86299b293243ed15e23d737e645))
* fix VitePress AGENTS links ([09e3021](https://github.com/loonghao/dcc-mcp-maya/commit/09e3021801e0ab10b0b939fd6d6d9650162c3711))
* **maya:** P0-P2 token path, FBX contract, bulk workflow ([be1ca96](https://github.com/loonghao/dcc-mcp-maya/commit/be1ca96d4105c1b6951bc00403a1ccb4afde05f0))
* multi-Maya-instance deployment on a single workstation ([#88](https://github.com/loonghao/dcc-mcp-maya/issues/88)) ([#92](https://github.com/loonghao/dcc-mcp-maya/issues/92)) ([297aa02](https://github.com/loonghao/dcc-mcp-maya/commit/297aa029df57a1ce05ebb8356df1a2aa720f385d))
* point AGENTS to upstream VRS gateway replay traces ([b1c5bba](https://github.com/loonghao/dcc-mcp-maya/commit/b1c5bba6e5712b8129f60809e5a639f2730b5892))
* point AGENTS to upstream VRS gateway replay traces ([944cd70](https://github.com/loonghao/dcc-mcp-maya/commit/944cd701e8143775ddc5d226483e9dc7b15d9888))
* remove stale skill_executor references; fix plugin path in AGENTS ([48ef104](https://github.com/loonghao/dcc-mcp-maya/commit/48ef10462e54a07d4e9dc70da167c44f280464e5))
* **skills:** warn about rigidBody dynamics crashes in execute_python ([8e3ebf1](https://github.com/loonghao/dcc-mcp-maya/commit/8e3ebf1937940722e749a4643c3307992100c8d5))
* update docs site with adapter/scene/snapshot API pages and additional guides ([c8d58f6](https://github.com/loonghao/dcc-mcp-maya/commit/c8d58f68dd8697dc0f9a9524877088d3ec112a61))
* update skill count from 64 to 12 packages (73 scripts) ([8896a25](https://github.com/loonghao/dcc-mcp-maya/commit/8896a25edd60e80c6d598a951ca74244b88de710))
* update skill count from 64 to 12 packages (73 scripts) ([#141](https://github.com/loonghao/dcc-mcp-maya/issues/141)) ([0b4c749](https://github.com/loonghao/dcc-mcp-maya/commit/0b4c749e8a1a00066dd9d713c509d2171ed70f69))
* update version to 0.2.20 and add Rust-backed dispatcher documentation ([f7416fc](https://github.com/loonghao/dcc-mcp-maya/commit/f7416fcae2444ec7b6a581bd1a07b3a5b1851954))
* update version to 0.2.20 and add Rust-backed dispatcher documentation ([fcd2303](https://github.com/loonghao/dcc-mcp-maya/commit/fcd23036cdfad7d260cce4d4311772335d714d45))

## [0.2.29](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.28...v0.2.29) (2026-05-14)


### Features

* **plugin:** replace MCP menu items with OpenAPI docs and Admin panel links ([2eafe7a](https://github.com/loonghao/dcc-mcp-maya/commit/2eafe7a7a8eb812ba7173e7d5da01117c93001c0))
* **scripting:** spill long inline execute_python to host temp file ([09645b0](https://github.com/loonghao/dcc-mcp-maya/commit/09645b04f23bd0272999689302adb808a40a5006))


### Bug Fixes

* align maya CI with core 0.15.9 ([06dd328](https://github.com/loonghao/dcc-mcp-maya/commit/06dd3283e55b6e41aa669ae3009f4eba96f4e355))
* align MayaMcpServer with DccServerBase 0.15.9 ([6007ce8](https://github.com/loonghao/dcc-mcp-maya/commit/6007ce89955244c3fe7dbbdf6cff5a6d71495c8d))
* harden Maya plugin threading and execute_python ([6c39aea](https://github.com/loonghao/dcc-mcp-maya/commit/6c39aea1a11cc6c108f142465ac4a4ea26cf46d8)), closes [#211](https://github.com/loonghao/dcc-mcp-maya/issues/211) [#212](https://github.com/loonghao/dcc-mcp-maya/issues/212) [#213](https://github.com/loonghao/dcc-mcp-maya/issues/213) [#214](https://github.com/loonghao/dcc-mcp-maya/issues/214) [#215](https://github.com/loonghao/dcc-mcp-maya/issues/215) [#216](https://github.com/loonghao/dcc-mcp-maya/issues/216) [#217](https://github.com/loonghao/dcc-mcp-maya/issues/217) [#218](https://github.com/loonghao/dcc-mcp-maya/issues/218)
* make get_maya_version_string thread-safe with caching ([1797164](https://github.com/loonghao/dcc-mcp-maya/commit/17971641ec2d992f5b9761e99919b5923c1ec34b))
* make get_maya_version_string thread-safe without breaking unit tests ([3365597](https://github.com/loonghao/dcc-mcp-maya/commit/3365597a79c036788de7adfe68d27e7fd9da9ed6))
* **plugin:** OpenAPI docs uses instance URL, Admin uses gateway URL ([b20d17e](https://github.com/loonghao/dcc-mcp-maya/commit/b20d17e730857557cbb9612fc6a4f38b55041057))
* **plugin:** use gateway URL for OpenAPI docs and Admin panel ([69e08f5](https://github.com/loonghao/dcc-mcp-maya/commit/69e08f56d470fe12f014a2404f3f760f5b5467a8))
* resolve F401 lint errors in __init__.py and _skill_loader.py ([0c0e335](https://github.com/loonghao/dcc-mcp-maya/commit/0c0e335fb5270e760dd414ef46bccbfc05e66041))
* **server:** pass DccServerOptions with options= keyword ([b27bbd4](https://github.com/loonghao/dcc-mcp-maya/commit/b27bbd4a811b3dc1a6b780bf703869a37e4075c3))
* **skills:** deduplicate bundled skill ownership ([#232](https://github.com/loonghao/dcc-mcp-maya/issues/232)) ([1ad8a1a](https://github.com/loonghao/dcc-mcp-maya/commit/1ad8a1a08ac3fc30480a3ceca6c3b3980d94e114))
* stabilize Maya CI against dcc-mcp-core 0.15.9 ([fd0d974](https://github.com/loonghao/dcc-mcp-maya/commit/fd0d9741f0db9a679e4e0d3f426881fcedcf98c9))
* stabilize Maya standalone E2E on core 0.15.9 ([db1908d](https://github.com/loonghao/dcc-mcp-maya/commit/db1908dee4fd8c86abc40af1a4a0eb116b087b22))
* **version-probe:** avoid cmds.about off main thread ([ee57310](https://github.com/loonghao/dcc-mcp-maya/commit/ee57310cb4bc6b3290b89d4672d8df44ad414afe))


### Code Refactoring

* remove legacy gateway toggles and align scripting surface ([3dd1a8a](https://github.com/loonghao/dcc-mcp-maya/commit/3dd1a8abdba9a448608af81929f682e2ebe22e3b))


### Documentation

* **maya:** P0-P2 token path, FBX contract, bulk workflow ([70718d1](https://github.com/loonghao/dcc-mcp-maya/commit/70718d1107eb5430369c191c42908989afe7f8fb))
* point AGENTS to upstream VRS gateway replay traces ([ff676f0](https://github.com/loonghao/dcc-mcp-maya/commit/ff676f032e6cf07b8b173f27d157f3cd73f29cb7))
* point AGENTS to upstream VRS gateway replay traces ([e36076c](https://github.com/loonghao/dcc-mcp-maya/commit/e36076c1593babc5fe98dc9765e30fe28e483d1b))
* **skills:** warn about rigidBody dynamics crashes in execute_python ([9c4f3fc](https://github.com/loonghao/dcc-mcp-maya/commit/9c4f3fcaa7a718af5e12005a227dbf17134744ef))

## [0.2.28](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.27...v0.2.28) (2026-05-12)


### Bug Fixes

* prune Maya log files on startup ([#207](https://github.com/loonghao/dcc-mcp-maya/issues/207)) ([334815c](https://github.com/loonghao/dcc-mcp-maya/commit/334815c64facbabe954ba63bd73bf3df28604fb5))
* stabilize Maya MCP execution and discovery ([6dea24c](https://github.com/loonghao/dcc-mcp-maya/commit/6dea24c81f9e9e0263b8dafcaa7d27233089b2da))


### Code Refactoring

* narrow typed output exception handling ([3cc24f4](https://github.com/loonghao/dcc-mcp-maya/commit/3cc24f40fc06df20056220610037a2902b84e2f2))
* split Maya registration into phases ([#208](https://github.com/loonghao/dcc-mcp-maya/issues/208)) ([0389919](https://github.com/loonghao/dcc-mcp-maya/commit/03899197274523d8f09f1dca4724c3f71b9a79bf))
* split standalone e2e scenarios ([95c2c77](https://github.com/loonghao/dcc-mcp-maya/commit/95c2c772d5ad85c4c76421054c9103a82f8b0f86))

## [0.2.27](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.26...v0.2.27) (2026-05-09)


### Features

* **readiness:** wire three-state ReadinessProbe into MayaMcpServer ([#184](https://github.com/loonghao/dcc-mcp-maya/issues/184)) ([#188](https://github.com/loonghao/dcc-mcp-maya/issues/188)) ([e96541a](https://github.com/loonghao/dcc-mcp-maya/commit/e96541a5626358130fc65b4fd4c4d621fd1c1b66))
* **resources:** wire Maya scene + producers into core 0.15.0 ResourceRegistry ([#187](https://github.com/loonghao/dcc-mcp-maya/issues/187)) ([#190](https://github.com/loonghao/dcc-mcp-maya/issues/190)) ([cf4b4a1](https://github.com/loonghao/dcc-mcp-maya/commit/cf4b4a17c6d5e81ee5feab4535c83e27f2469978))
* **shutdown:** harden plugin for non-cooperative Maya exits ([#186](https://github.com/loonghao/dcc-mcp-maya/issues/186)) ([#189](https://github.com/loonghao/dcc-mcp-maya/issues/189)) ([8c8f94e](https://github.com/loonghao/dcc-mcp-maya/commit/8c8f94e755f811b19feecf777d92cc4b662bfd96))
* **skills:** restore 10 bundled skills for mayapy E2E coverage ([#180](https://github.com/loonghao/dcc-mcp-maya/issues/180)) ([5a70f6e](https://github.com/loonghao/dcc-mcp-maya/commit/5a70f6eed04491f554c53ea7b93e769bd9ffdb7e))


### Bug Fixes

* exclude __skill__*/__group__* stubs from tools/list (issue [#174](https://github.com/loonghao/dcc-mcp-maya/issues/174)) ([#185](https://github.com/loonghao/dcc-mcp-maya/issues/185)) ([8a4bff2](https://github.com/loonghao/dcc-mcp-maya/commit/8a4bff295d2be201316f007d6dc2ab45e43f7418))


### Code Refactoring

* align Maya adapter with core contracts ([8d36e5d](https://github.com/loonghao/dcc-mcp-maya/commit/8d36e5d063b43865e0eb27fecb5c0a6756a097b0))


### Documentation

* fix VitePress AGENTS links ([36198fb](https://github.com/loonghao/dcc-mcp-maya/commit/36198fba91391425915e6248d60e52b8ee01a635))

## [0.2.26](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.25...v0.2.26) (2026-05-03)


### Features

* adopt core host dispatcher for Maya skills ([#177](https://github.com/loonghao/dcc-mcp-maya/issues/177)) ([45ff231](https://github.com/loonghao/dcc-mcp-maya/commit/45ff2310c96d0c7b8a4073610e6fd2de6bbdb851)), closes [#136](https://github.com/loonghao/dcc-mcp-maya/issues/136) [#173](https://github.com/loonghao/dcc-mcp-maya/issues/173) [#176](https://github.com/loonghao/dcc-mcp-maya/issues/176)
* **capability:** publish unloaded skills in capability manifest ([#178](https://github.com/loonghao/dcc-mcp-maya/issues/178)) ([5c82e5e](https://github.com/loonghao/dcc-mcp-maya/commit/5c82e5e6abea891d0bc2192d2875bf4fac3db368)), closes [#174](https://github.com/loonghao/dcc-mcp-maya/issues/174)
* **core-0.14.22:** wire tool_exposure + cursor-safe names, typed output helper ([#172](https://github.com/loonghao/dcc-mcp-maya/issues/172)) ([fb7b60f](https://github.com/loonghao/dcc-mcp-maya/commit/fb7b60f0339165f57ea614086e84f305da1b3990))

## [0.2.25](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.24...v0.2.25) (2026-05-02)


### Features

* **gateway:** compact capability manifest + context snapshot ([#163](https://github.com/loonghao/dcc-mcp-maya/issues/163), [#164](https://github.com/loonghao/dcc-mcp-maya/issues/164), [#165](https://github.com/loonghao/dcc-mcp-maya/issues/165)) ([#166](https://github.com/loonghao/dcc-mcp-maya/issues/166)) ([cec2bed](https://github.com/loonghao/dcc-mcp-maya/commit/cec2bede2e14fb6b33298949df52543d3e8ca80a))
* **project:** wire dcc-mcp-core register_project_tools into MayaMcpServer ([#576](https://github.com/loonghao/dcc-mcp-maya/issues/576)) ([#169](https://github.com/loonghao/dcc-mcp-maya/issues/169)) ([4733b8a](https://github.com/loonghao/dcc-mcp-maya/commit/4733b8a1570179a59486cbd3616130652d267ad9))


### Bug Fixes

* **executor:** honor tools.yaml affinity: any at runtime ([#168](https://github.com/loonghao/dcc-mcp-maya/issues/168)) ([d09d18c](https://github.com/loonghao/dcc-mcp-maya/commit/d09d18c3d1bf6f39a5b4c43ce56a25fd68568dd5))


### Documentation

* fix core dependency version inconsistency ([c0c4f28](https://github.com/loonghao/dcc-mcp-maya/commit/c0c4f2829ffcea4d12132fcb0f835c463959ab34))
* fix core dependency version inconsistency in llms.txt and llms-full.txt ([7cc8237](https://github.com/loonghao/dcc-mcp-maya/commit/7cc82373617c05b136caeca946c6df48b0764ab6))

## [0.2.24](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.23...v0.2.24) (2026-05-01)


### Bug Fixes

* **scripting:** wire minimal skill handlers after load ([7a519c7](https://github.com/loonghao/dcc-mcp-maya/commit/7a519c70db901ba1234334f6b0ba1695379d5224))

## [0.2.23](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.22...v0.2.23) (2026-05-01)


### Bug Fixes

* **scripting:** cooperative defer cancellation + native stdout capture ([#151](https://github.com/loonghao/dcc-mcp-maya/issues/151), [#153](https://github.com/loonghao/dcc-mcp-maya/issues/153)) ([3e1714d](https://github.com/loonghao/dcc-mcp-maya/commit/3e1714d1aa97f7d314eaebe6a490f03049ac12f2))
* **tests:** use tuple indexing for mock.call kwargs on Python 3.7 ([43e41a3](https://github.com/loonghao/dcc-mcp-maya/commit/43e41a30f48a98308d9b70d6bdaa456f2e804fe8))


### Documentation

* **advanced:** document defer=True long-running script workflow ([#153](https://github.com/loonghao/dcc-mcp-maya/issues/153)) ([8230341](https://github.com/loonghao/dcc-mcp-maya/commit/82303412339865a085015bdd0337f5f7f45984c5))

## [0.2.22](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.21...v0.2.22) (2026-05-01)


### Features

* **server:** DCC_MCP_MAYA_STRICT_SKILL_SCAN + stale-aware discovery ([#144](https://github.com/loonghao/dcc-mcp-maya/issues/144)) ([e51cbf7](https://github.com/loonghao/dcc-mcp-maya/commit/e51cbf7a81c8e334a24e63e8a2d70d18c9ad98a6))
* **server:** wire workflows + job recovery knobs ([#145](https://github.com/loonghao/dcc-mcp-maya/issues/145)) ([335e5c5](https://github.com/loonghao/dcc-mcp-maya/commit/335e5c5e1f1a4fdab7f249ecc0a6bba3b2d34962))
* **skills:** add inputSchema to high-impact tools ([#149](https://github.com/loonghao/dcc-mcp-maya/issues/149)) ([9e27849](https://github.com/loonghao/dcc-mcp-maya/commit/9e27849060b4735bce0e067fe75f56ae0c21b5a6))


### Bug Fixes

* **deps:** bump dcc-mcp-core to 0.14.19 for three-tier gateway election ([#143](https://github.com/loonghao/dcc-mcp-maya/issues/143)) ([efe91e4](https://github.com/loonghao/dcc-mcp-maya/commit/efe91e421d1415fce179b8cc1faeb7f0334d6011))
* **executor:** wrap dispatcher errors + pass DeferredToolResult through ([#151](https://github.com/loonghao/dcc-mcp-maya/issues/151), [#153](https://github.com/loonghao/dcc-mcp-maya/issues/153)) ([0d50c7e](https://github.com/loonghao/dcc-mcp-maya/commit/0d50c7ed37f040ead9ad17e107da730ca8c1ddc4))
* **plugin:** suppress commandPort security warning at startup ([#148](https://github.com/loonghao/dcc-mcp-maya/issues/148)) ([0aa51c3](https://github.com/loonghao/dcc-mcp-maya/commit/0aa51c3445bf95650614e3695eb3af0f0447b39b))
* **render:** capture_viewport falls back to off-screen render ([#152](https://github.com/loonghao/dcc-mcp-maya/issues/152)) ([288b039](https://github.com/loonghao/dcc-mcp-maya/commit/288b0399d7e64cc3615c92810ddaa3c201d0ac51))
* **server:** wire in-process executor on dispatcher attach ([#142](https://github.com/loonghao/dcc-mcp-maya/issues/142)) ([4fcd6bf](https://github.com/loonghao/dcc-mcp-maya/commit/4fcd6bff289b11d9f252c23342bc430c31503a58))
* **skills:** normalize execute_python/execute_mel params + capture stdout ([#150](https://github.com/loonghao/dcc-mcp-maya/issues/150), [#151](https://github.com/loonghao/dcc-mcp-maya/issues/151), [#153](https://github.com/loonghao/dcc-mcp-maya/issues/153)) ([7aabc19](https://github.com/loonghao/dcc-mcp-maya/commit/7aabc19ed665d3b8b58f7dbd0b9a099bfd27e43d))


### Documentation

* fix tool/skill count errors and add README_zh.md ([35bc326](https://github.com/loonghao/dcc-mcp-maya/commit/35bc326010615eb3e13f1d5091849d8786032c47))
* fix tool/skill count errors and add README_zh.md ([1e82e5a](https://github.com/loonghao/dcc-mcp-maya/commit/1e82e5ac8ef48ae8f6ab657d3cd1b31f33be722d))

## [0.2.21](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.20...v0.2.21) (2026-04-30)


### Features

* **server:** DCC_MCP_MAYA_STRICT_SKILL_SCAN + stale-aware discovery ([#144](https://github.com/loonghao/dcc-mcp-maya/issues/144)) ([9554dc8](https://github.com/loonghao/dcc-mcp-maya/commit/9554dc8da31bcd6cc58b55308e884e055c26f8b3))
* **server:** wire workflows + job recovery knobs ([#145](https://github.com/loonghao/dcc-mcp-maya/issues/145)) ([5548ff4](https://github.com/loonghao/dcc-mcp-maya/commit/5548ff4973f1f0d57702888c1060e7863e48b55a))


### Bug Fixes

* **deps:** bump dcc-mcp-core to 0.14.19 for three-tier gateway election ([#143](https://github.com/loonghao/dcc-mcp-maya/issues/143)) ([96bd336](https://github.com/loonghao/dcc-mcp-maya/commit/96bd336ca79d8440ea8e704522545c87bfa08b4e))
* **server:** wire in-process executor on dispatcher attach ([#142](https://github.com/loonghao/dcc-mcp-maya/issues/142)) ([89123ea](https://github.com/loonghao/dcc-mcp-maya/commit/89123ea07a08e2e6d0f1735ec4a7fa4085f29b4f))


### Documentation

* **agents:** link upstream dcc-mcp-core llms.txt as authoritative API reference ([#134](https://github.com/loonghao/dcc-mcp-maya/issues/134)) ([2de112f](https://github.com/loonghao/dcc-mcp-maya/commit/2de112f503e4a42c6ba382d73a793b18cea7148d))
* update skill count from 64 to 12 packages (73 scripts) ([#141](https://github.com/loonghao/dcc-mcp-maya/issues/141)) ([28ddd3c](https://github.com/loonghao/dcc-mcp-maya/commit/28ddd3c303aeb5628f482eb52150652e80765252))
* update version to 0.2.20 and add Rust-backed dispatcher documentation ([946026a](https://github.com/loonghao/dcc-mcp-maya/commit/946026ab7924ce7d438075bbc5e8175e8a08a1b6))
* update version to 0.2.20 and add Rust-backed dispatcher documentation ([b7b6ee0](https://github.com/loonghao/dcc-mcp-maya/commit/b7b6ee09d25f5272dd5902283b777f87bde99c07))

## [0.2.20](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.19...v0.2.20) (2026-04-29)


### Bug Fixes

* **plugin:** robust cleanup in uninitializePlugin + stale instance warning ([#130](https://github.com/loonghao/dcc-mcp-maya/issues/130)) ([042764c](https://github.com/loonghao/dcc-mcp-maya/commit/042764cdcdefb12be974755e8da9998e90cc8fa7))
* **pyexec:** auto-correct DCC_MCP_PYTHON_EXECUTABLE when set to a GUI binary ([#129](https://github.com/loonghao/dcc-mcp-maya/issues/129)) ([d1a0666](https://github.com/loonghao/dcc-mcp-maya/commit/d1a0666974ad479a2c3ade1207068ba6aa002781))


### Code Refactoring

* **dispatcher:** split dispatcher.py into a dispatcher/ directory module ([#131](https://github.com/loonghao/dcc-mcp-maya/issues/131)) ([be2e023](https://github.com/loonghao/dcc-mcp-maya/commit/be2e0230a10c83efe5d3c9ea534251a5393261fa))
* **server:** split MayaMcpServer per SRP into env / executor / loader / probe / transport modules ([#133](https://github.com/loonghao/dcc-mcp-maya/issues/133)) ([80601a0](https://github.com/loonghao/dcc-mcp-maya/commit/80601a0f5965d0fd13492fad9f8ff5373425e1ef))

## [0.2.19](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.18...v0.2.19) (2026-04-26)


### Bug Fixes

* **executor:** replace catalog.set_in_process_executor with register_handler for core 0.14.14 ([0e7885d](https://github.com/loonghao/dcc-mcp-maya/commit/0e7885d78e2da76c701180dd88a1a686ab69a757)), closes [#122](https://github.com/loonghao/dcc-mcp-maya/issues/122)
* **lint:** remove unused call import and fix import order in test_skills_round46 ([f762092](https://github.com/loonghao/dcc-mcp-maya/commit/f762092e870dfb4198295bb4d8a0003a2042b3f3))

## [0.2.18](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.17...v0.2.18) (2026-04-26)


### Features

* add defaults block to all skill tools.yaml files ([c5926d6](https://github.com/loonghao/dcc-mcp-maya/commit/c5926d63a12a574e7231693e8d571a83d4ee555f))
* **skills:** add defaults block to tools.yaml for DRY configuration ([bce59f1](https://github.com/loonghao/dcc-mcp-maya/commit/bce59f15763432d245ac14038f8f7a1d7503abfa))
* **skills:** add Maya introspect provider + OpenMaya per-version index ([#117](https://github.com/loonghao/dcc-mcp-maya/issues/117), [#115](https://github.com/loonghao/dcc-mcp-maya/issues/115)) ([b8adaa1](https://github.com/loonghao/dcc-mcp-maya/commit/b8adaa1b1dda92a2c4e93cf3b38e10c68657fb5a))
* **skills:** elevate maya-scripting as primary fall-through entry (bitter-lesson) ([2a93266](https://github.com/loonghao/dcc-mcp-maya/commit/2a932662c5e3bef868cc8fe217bf69ee64d8d6da)), closes [#114](https://github.com/loonghao/dcc-mcp-maya/issues/114)


### Bug Fixes

* align with dcc-mcp-core 0.14.13 API (find_skills -&gt; search_skills) ([e4eae4a](https://github.com/loonghao/dcc-mcp-maya/commit/e4eae4a7ca0de3e809d5faa623e9644f768d5db8))
* **ci:** fix ruff I001 import order and annotator idempotency ([a3a262e](https://github.com/loonghao/dcc-mcp-maya/commit/a3a262e0fe6b93fb4b2905c54e864be0a56ac75f))
* **server:** correctly call main(**params) in in-process executor ([#108](https://github.com/loonghao/dcc-mcp-maya/issues/108)) ([38b0f24](https://github.com/loonghao/dcc-mcp-maya/commit/38b0f24a8b664b677fd46e61590603613b0e3f84))
* set non-core tool groups to default_active: false for progressive exposure ([4e83d19](https://github.com/loonghao/dcc-mcp-maya/commit/4e83d19034ab3dc5d7ed61f386972ddb40f5dfd2))
* **tests:** make search_skills mock assertions Python 3.7 compatible ([7d283f1](https://github.com/loonghao/dcc-mcp-maya/commit/7d283f151f3586d91cbf6f759ef2bd303fedbb0a))
* **test:** update e2e test for progressive skill/group loading ([3fd597f](https://github.com/loonghao/dcc-mcp-maya/commit/3fd597fa4c86581021f79d0e8459b7c141ee15aa))
* **test:** use correct param name for activate_tool_group ([3d590cb](https://github.com/loonghao/dcc-mcp-maya/commit/3d590cb9e11c4b3c32849e427822145badfb5ed7))


### Code Refactoring

* reduce bundled skills from 64 to 12 core pipeline skills ([04d0c65](https://github.com/loonghao/dcc-mcp-maya/commit/04d0c65fc321b88cdc4a838a932d2dede2e8f72d))
* **test:** split progressive-loading test into two focused tests ([c495f45](https://github.com/loonghao/dcc-mcp-maya/commit/c495f45ea706bbf2610044e8c520f13253ddcf8e))

## [0.2.17](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.16...v0.2.17) (2026-04-24)


### Bug Fixes

* **server:** clear job_storage_path when empty string disables persistence ([f8f2dd8](https://github.com/loonghao/dcc-mcp-maya/commit/f8f2dd8180d85187fbdda4b9358a15ca5edc122f))


### Documentation

* remove stale skill_executor references; fix plugin path in AGENTS ([ec1c76c](https://github.com/loonghao/dcc-mcp-maya/commit/ec1c76c5db2168e271bc65154037b82773304b84))

## [0.2.16](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.15...v0.2.16) (2026-04-23)


### Documentation

* add AI-friendly documentation and fix VitePress navigation ([9eb4258](https://github.com/loonghao/dcc-mcp-maya/commit/9eb42589295f05a002609990ffcfa1a0d47b7935))

## [0.2.15](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.14...v0.2.15) (2026-04-22)


### Features

* **skills:** implement layered skill architecture with explicit routing ([#100](https://github.com/loonghao/dcc-mcp-maya/issues/100)) ([acd6c7c](https://github.com/loonghao/dcc-mcp-maya/commit/acd6c7cd2bc27b5a438ae6f9ee4a43dafe9ecfdf))

## [0.2.14](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.13...v0.2.14) (2026-04-22)


### Features

* **dispatcher:** add submit_async_callable + gateway integration tests ([#85](https://github.com/loonghao/dcc-mcp-maya/issues/85) [#86](https://github.com/loonghao/dcc-mcp-maya/issues/86) [#88](https://github.com/loonghao/dcc-mcp-maya/issues/88)) ([30f984a](https://github.com/loonghao/dcc-mcp-maya/commit/30f984a7e85c6cd5fc83948c98e284ab3914c6a2))
* **server:** wire Prometheus metrics, job persistence, and gateway routing ([#86](https://github.com/loonghao/dcc-mcp-maya/issues/86), [#87](https://github.com/loonghao/dcc-mcp-maya/issues/87), [#89](https://github.com/loonghao/dcc-mcp-maya/issues/89)) ([e1c5cf3](https://github.com/loonghao/dcc-mcp-maya/commit/e1c5cf31c55efde9d963904819a01f03c34d1cbe))
* **skills:** maya-render-farm honours cooperative cancellation ([#85](https://github.com/loonghao/dcc-mcp-maya/issues/85)) ([a993e76](https://github.com/loonghao/dcc-mcp-maya/commit/a993e76dd33d1620eefaf5a77016da792f2b02a4))

## [0.2.13](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.12...v0.2.13) (2026-04-22)


### Features

* **dispatcher:** cooperative cancellation + pump overrun stats ([#85](https://github.com/loonghao/dcc-mcp-maya/issues/85)) ([6d76e18](https://github.com/loonghao/dcc-mcp-maya/commit/6d76e18b675013b9205a5ff2684520937f90de3e))
* **server:** drain attached MayaUiDispatcher on stop() ([#85](https://github.com/loonghao/dcc-mcp-maya/issues/85), [#89](https://github.com/loonghao/dcc-mcp-maya/issues/89)) ([42d9a02](https://github.com/loonghao/dcc-mcp-maya/commit/42d9a020368fb774c78d3028f67c852f7d498b71))
* **skills:** annotate bundled tools.yaml with execution/affinity ([#84](https://github.com/loonghao/dcc-mcp-maya/issues/84)) ([#91](https://github.com/loonghao/dcc-mcp-maya/issues/91)) ([f0e2c54](https://github.com/loonghao/dcc-mcp-maya/commit/f0e2c5490ad8386750cdac662bbc6cf4ccb9619a))


### Bug Fixes

* **tests:** update E2E assertions for bare tool names (dcc-mcp-core 0.14.1+) ([2ba0843](https://github.com/loonghao/dcc-mcp-maya/commit/2ba084321062e7b0dc56b24671a8ac057652329c))


### Code Refactoring

* **skills:** migrate all skills to sibling-file pattern (dcc-mcp-core [#356](https://github.com/loonghao/dcc-mcp-maya/issues/356)) ([#90](https://github.com/loonghao/dcc-mcp-maya/issues/90)) ([1456661](https://github.com/loonghao/dcc-mcp-maya/commit/145666179b948e7b19bc815b87db023ab9883145))


### Documentation

* multi-Maya-instance deployment on a single workstation ([#88](https://github.com/loonghao/dcc-mcp-maya/issues/88)) ([#92](https://github.com/loonghao/dcc-mcp-maya/issues/92)) ([10893eb](https://github.com/loonghao/dcc-mcp-maya/commit/10893eb55516bb7d5c997c037f54db1276801b49))

## [0.2.12](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.11...v0.2.12) (2026-04-21)


### Features

* add minimal-mode default tool surface with progressive loading ([#80](https://github.com/loonghao/dcc-mcp-maya/issues/80)) ([b73379f](https://github.com/loonghao/dcc-mcp-maya/commit/b73379fee3213d2f39147bd25b0b62d38fe368a1))


### Bug Fixes

* **ci:** update e2e.yml for new assemble output paths ([b18ec68](https://github.com/loonghao/dcc-mcp-maya/commit/b18ec687836b635fda149baca2556476f3586671))


### Code Refactoring

* **packaging:** rewrite install scripts and add portable/pipeline ZIP variants ([4f9228c](https://github.com/loonghao/dcc-mcp-maya/commit/4f9228c2e3d7587ed0bc2c41a83d89285268ecf3))

## [0.2.11](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.10...v0.2.11) (2026-04-20)


### Bug Fixes

* **tests:** relax tool assertions for progressive skill loading ([#77](https://github.com/loonghao/dcc-mcp-maya/issues/77)) ([5a0f407](https://github.com/loonghao/dcc-mcp-maya/commit/5a0f407308c1759cc7578d5ed9eb78becc36311c))
* update justfile to use create_skill_server (renamed in core 0.13+) ([#74](https://github.com/loonghao/dcc-mcp-maya/issues/74)) ([4979239](https://github.com/loonghao/dcc-mcp-maya/commit/4979239ef9c1350f005a71a5f29a331ee6ce4360))

## [0.2.10](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.9...v0.2.10) (2026-04-20)


### Features

* **skills:** add ToolAnnotations and SkillGroup to all 64 skills ([c4de362](https://github.com/loonghao/dcc-mcp-maya/commit/c4de362a5be836b393f3133aea24931838946ba3))


### Bug Fixes

* **test:** update test_skills_round34 for ToolAnnotations/SkillGroup SKILL.md format ([57ece68](https://github.com/loonghao/dcc-mcp-maya/commit/57ece683b479ebdbe578a755fdd2b592df810514))

## [0.2.9](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.8...v0.2.9) (2026-04-20)


### Features

* **dispatcher:** add MayaUiDispatcher + MayaUiPump + MayaStandaloneDispatcher ([6c78c99](https://github.com/loonghao/dcc-mcp-maya/commit/6c78c997326c3b94210998e0292fa5cd3e95cbae)), closes [#66](https://github.com/loonghao/dcc-mcp-maya/issues/66)


### Bug Fixes

* **plugin:** export DCC_MCP_PYTHON_EXECUTABLE / init snippet before server start ([f91f1be](https://github.com/loonghao/dcc-mcp-maya/commit/f91f1be458a66e2b5456787119e89da03829fd36)), closes [#63](https://github.com/loonghao/dcc-mcp-maya/issues/63)
* **server:** restore module-level _server_instance for plugin compatibility ([6480127](https://github.com/loonghao/dcc-mcp-maya/commit/6480127c06d99e1decc618edc1d15782376eb889))
* **tests:** relax maya-scene tool assertion for progressive loading ([#71](https://github.com/loonghao/dcc-mcp-maya/issues/71)) ([399b32c](https://github.com/loonghao/dcc-mcp-maya/commit/399b32c3c8f98c08237ae7bf2eb5e442dcab7d62))
* **test:** update E2E tool name assertions for core 0.13+ naming convention ([b13ab6c](https://github.com/loonghao/dcc-mcp-maya/commit/b13ab6c87dc43c5f3ebbbc86837b6df4b059498f))
* **test:** update tool name assertions for core 0.13+ naming convention ([429eba2](https://github.com/loonghao/dcc-mcp-maya/commit/429eba2fba1e6c544870289b67af3b799851fc6f))


### Code Refactoring

* align with dcc-mcp-core 0.13 API ([31abc6f](https://github.com/loonghao/dcc-mcp-maya/commit/31abc6f2c9e94692375b8f158a67a65532e47d35))

## [0.2.8](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.7...v0.2.8) (2026-04-16)


### Code Refactoring

* use DccServerBase from dcc-mcp-core ([#54](https://github.com/loonghao/dcc-mcp-maya/issues/54)) ([b94c4cc](https://github.com/loonghao/dcc-mcp-maya/commit/b94c4cca7b63d73e9d63abc8197651677916b85b))

## [0.2.7](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.6...v0.2.7) (2026-04-15)


### Features

* **docker:** Add Docker-based multi-version Maya testing support ([683eeb4](https://github.com/loonghao/dcc-mcp-maya/commit/683eeb4f4a02aa4dcc6024e27aa1d0511dfefbc4))
* **hotreload:** automatic skill hot-reload without server restart ([85c81ca](https://github.com/loonghao/dcc-mcp-maya/commit/85c81ca3d202e3caf72cea4f5923e79c9bfbf671))
* **plugin:** default gateway mode + non-blocking restart + startup banner ([1b4b98f](https://github.com/loonghao/dcc-mcp-maya/commit/1b4b98f0adc5a70fa17d3d1ae436ff1a131905b7))
* **server:** add gateway support + rename plugin to fix namespace collision ([17e23e1](https://github.com/loonghao/dcc-mcp-maya/commit/17e23e1056fa16e7dd370a4cfadd0efb2cec76ad))
* **server:** auto-include dcc-mcp-core bundled skills by default ([2224c25](https://github.com/loonghao/dcc-mcp-maya/commit/2224c25f94e5a40309fa827aa92e05a6b5bda493))
* **server:** register diagnostic IPC handlers for dcc-diagnostics skill ([bd3e1dc](https://github.com/loonghao/dcc-mcp-maya/commit/bd3e1dcdc1ae98c077674f99a2358d3bb0b5e1b4))


### Bug Fixes

* Add mayapy availability check and lint fixes for CI ([e03e619](https://github.com/loonghao/dcc-mcp-maya/commit/e03e619fe6e3e3810d8464b3305d3c604c104623))
* Apply ruff format to resolve formatting issues ([72175e1](https://github.com/loonghao/dcc-mcp-maya/commit/72175e1861e4bececba1f30a312c9a0af74d2462))
* **ci:** exclude integration tests from standard CI run ([3e7a267](https://github.com/loonghao/dcc-mcp-maya/commit/3e7a2673e73b51665af1dc00eb84cb82f93e7d54))
* **ci:** fix e2e PYTHONPATH expansion and narrow test collection ([90edb81](https://github.com/loonghao/dcc-mcp-maya/commit/90edb81d4e1d26cd64da648a442340db5877693f))
* **ci:** fix SSL certificate failure in assemble step on Maya 2022/2023 ([5d7c6d4](https://github.com/loonghao/dcc-mcp-maya/commit/5d7c6d4c4befb8eb486ec91674d3c0220dd2de15))
* **ci:** format diagnostics.py and fix test_start_server assertion ([b1bd133](https://github.com/loonghao/dcc-mcp-maya/commit/b1bd13350acc147c9795696883c481d13d5e3e96))
* **ci:** install pytest deps into mayapy before running e2e tests ([762b164](https://github.com/loonghao/dcc-mcp-maya/commit/762b16456596ebbf476c9627f6f18e38c37c4bca))
* **e2e:** lazy-import requests in GatewayTestClient to fix E2E conftest loading ([5eac8e8](https://github.com/loonghao/dcc-mcp-maya/commit/5eac8e81ff6f3d1f98adb9d63953072c509a3faa))
* **packaging:** ensure packaged .mod module works in Maya standalone/batch mode ([d1cebd8](https://github.com/loonghao/dcc-mcp-maya/commit/d1cebd874241a0c5ce851f21ce728f4ec0c63302))
* Remove unused imports and blank line whitespace ([0c5edee](https://github.com/loonghao/dcc-mcp-maya/commit/0c5edee4fe85478575a02c013fbf718775b08569))
* resolve CI failures and clean up repo ([82fa545](https://github.com/loonghao/dcc-mcp-maya/commit/82fa545f9c4f9896917b64227a5710340e954d38))
* Skip get_capabilities tests until method is implemented ([a07a8a2](https://github.com/loonghao/dcc-mcp-maya/commit/a07a8a2d7589abbb2fdd2b60b730e90f0eac4b3b))
* Skip test_skills_round44 when DccCapabilities unavailable ([dd0a3c8](https://github.com/loonghao/dcc-mcp-maya/commit/dd0a3c80a2fbdf956fa135defa9cd842faec31e5))
* Upgrade upload-artifact to v4 ([54623ff](https://github.com/loonghao/dcc-mcp-maya/commit/54623ffa0029bd6e31f47b57a60f6cef72d58700))


### Code Refactoring

* **packaging:** generate .mod file at install time from module-info.json ([58e8022](https://github.com/loonghao/dcc-mcp-maya/commit/58e8022bf36fe4040dcef1e20fb1c50affa11283))


### Documentation

* document bundled skills, IPC diagnostics, and include_bundled param ([3eb5ff4](https://github.com/loonghao/dcc-mcp-maya/commit/3eb5ff46234a802af900258ccb07ef1527ad088c))

## [0.2.6](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.5...v0.2.6) (2026-04-12)


### Bug Fixes

* **plugin:** use maya.api.OpenMaya (API 2.0) to resolve MFnPlugin AttributeError ([44f8170](https://github.com/loonghao/dcc-mcp-maya/commit/44f817038164be27f49d74c2af421fc1c72620e0))


### Code Refactoring

* **plugin:** add maya_useNewAPI(); simplify to direct API 2.0 import ([9020a89](https://github.com/loonghao/dcc-mcp-maya/commit/9020a890179e37bf71acd8614811d19468a40ec0))

## [0.2.5](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.4...v0.2.5) (2026-04-12)


### Features

* **api:** emit maya_warning on Arnold fallback in create_hdri_dome and create_render_pass; add test_skills_round42 (27 tests) ([8f11f4b](https://github.com/loonghao/dcc-mcp-maya/commit/8f11f4b84c2192e08fed7d072465b69fbf4d2e67))
* **api:** emit maya_warning on Arnold fallback in load_hdri; achieve 100% coverage (test_skills_round41) ([4ce6850](https://github.com/loonghao/dcc-mcp-maya/commit/4ce6850f5e9dde4091f8d71fceb0668aa9969bbb))
* **capabilities:** add DccCapabilities module, server.get_capabilities(), get_frame_range skill; fix test_round41 port conflict; add test_skills_round44 (47 tests) ([e6f9c2a](https://github.com/loonghao/dcc-mcp-maya/commit/e6f9c2a3cfe92ef361a76a51a69db471e01e348f))
* **server:** add is_skill_loaded, get_skill_info to MayaMcpServer; add test_skills_round45 (48 tests) ([401f0c4](https://github.com/loonghao/dcc-mcp-maya/commit/401f0c4fc6a541e76775424959d843b3e3e17f6a))
* **skills:** add mtoa plugin availability guards to all 5 maya-arnold-aov scripts; add test_skills_round43 (28 tests) ([b540188](https://github.com/loonghao/dcc-mcp-maya/commit/b540188a7f1865ba0c1e2624eee90003c4897045))


### Bug Fixes

* **release:** add workflow_dispatch input for manual build-mod; fix Python 3.14-&gt;3.12 ([22f54cc](https://github.com/loonghao/dcc-mcp-maya/commit/22f54cc20247b8621ef4df2b86e30a2892c8dda9))
* **release:** use inputs.tag_name as fallback for version/tag in manual workflow dispatch ([06a7c42](https://github.com/loonghao/dcc-mcp-maya/commit/06a7c42b247e550f0ea8ee64667b9ff7d1e423f2))
* **tests:** fix Python 3.7 compat and lint in test_skills_round45 ([c179cdc](https://github.com/loonghao/dcc-mcp-maya/commit/c179cdc3debf91638e70bba669b8e2828c214559))

## [0.2.4](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.3...v0.2.4) (2026-04-12)


### Bug Fixes

* **e2e:** fix deformer E2E tests and mark HTTP tool-call tests as xfail ([a4b29d0](https://github.com/loonghao/dcc-mcp-maya/commit/a4b29d04ab3ea733444c7279ea62822123923234))

## [0.2.3](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.2...v0.2.3) (2026-04-12)


### Features

* add skill discovery API, search-hint fields, and test rounds 35-40 ([8b6b96e](https://github.com/loonghao/dcc-mcp-maya/commit/8b6b96e113e47ce8d7a5b33d452560fda3bc3a19))
* add SKILL.md lint checker, fix merge conflicts, add pyyaml dev dep ([53cc48b](https://github.com/loonghao/dcc-mcp-maya/commit/53cc48b95f1423900ff26380b3fee024f1824ab8))
* **api:** add ensure_valid_name, build_context_dict, cross-DCC model helpers; feat(test): add conftest load_and_call helpers + test_skills_round10 (90 tests) ([188618c](https://github.com/loonghao/dcc-mcp-maya/commit/188618c13f72d12bc6ef5c63ff166a74aaf63b03))


### Bug Fixes

* **ci:** exclude packaging marker from default test run and fix lint issues ([5e36e76](https://github.com/loonghao/dcc-mcp-maya/commit/5e36e761154a36e3fb0a5628814c64339e6efcf3))
* **packaging:** replace pip download with PyPI JSON API for cross-platform wheel retrieval ([349da9a](https://github.com/loonghao/dcc-mcp-maya/commit/349da9a3acbbd677d7abcbecf8da73c669302b68))
* **packaging:** replace pip download with PyPI JSON API for cross-platform wheel retrieval ([0038aec](https://github.com/loonghao/dcc-mcp-maya/commit/0038aec9c8d4a6bb36d63b086d55fd9bb131b0ec))

## [0.2.2](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.1...v0.2.2) (2026-04-12)


### Features

* **ci:** add Maya .mod module distribution with offline packaging ([ce501d3](https://github.com/loonghao/dcc-mcp-maya/commit/ce501d3ee3c0b96602bbe99a0e6383353bb7299b))

## [0.2.1](https://github.com/loonghao/dcc-mcp-maya/compare/v0.2.0...v0.2.1) (2026-04-11)


### Features

* **api:** add batch_validate_nodes, require_any_param, get_param_list helpers; refactor skinning-utils to use validate_node_exists ([3165e0c](https://github.com/loonghao/dcc-mcp-maya/commit/3165e0cae3e8e9dadf51ad76057de2e873261d5b))
* **api:** add dcc_mcp_maya.api — unified skill authoring helpers ([932a2f5](https://github.com/loonghao/dcc-mcp-maya/commit/932a2f5daaa5383322f1f97bb2908ecb9dc6eb87))
* **api:** add require_param, validate_node_exists, validate_node_type helpers; add prompt= to all 172 skill scripts ([0262f49](https://github.com/loonghao/dcc-mcp-maya/commit/0262f497780d0d9d8eb9ef8f4ef412f5a07bdc69))
* migrate to release-please for automated versioning and PyPI publish ([#13](https://github.com/loonghao/dcc-mcp-maya/issues/13)) ([b4f1d5c](https://github.com/loonghao/dcc-mcp-maya/commit/b4f1d5cd633d35e358557bb2a345cdc0d642f53e))
* Skills-first architecture — inline scripts, remove actions layer, SkillCatalog API ([87929a5](https://github.com/loonghao/dcc-mcp-maya/commit/87929a590b782fad9ca125c3680acf9342439914))
* **skills:** add maya-annotation, maya-audio, maya-cache, maya-color-grading, maya-constraints-advanced skills ([1b3389a](https://github.com/loonghao/dcc-mcp-maya/commit/1b3389a6a05de7d5cc49c7825123106dee0049a0))
* **skills:** add maya-blend-shape-utils, maya-xform-utils, maya-spline-ik, maya-gpu-cache, maya-instancer skills ([0e04fb6](https://github.com/loonghao/dcc-mcp-maya/commit/0e04fb6335b61ceb537b8126aaa1c81596ba0fbb))
* **skills:** add maya-expressions scripts, maya-mocap, maya-muscle, maya-scene-assembly, maya-proxy-mesh skills ([2e9a699](https://github.com/loonghao/dcc-mcp-maya/commit/2e9a699020828aae422e3aee6d8539fbde0972fa))
* **skills:** add maya-fluid, maya-ocean, maya-cloth-sim, maya-grooming, maya-export-preset skills ([30f3283](https://github.com/loonghao/dcc-mcp-maya/commit/30f32835ed5bb463f76c0f5e0cfc567052ad22ca))
* **skills:** add maya-paint-effects, maya-hdri, maya-camera-sequence, maya-namespaces, maya-texture-bake skills ([5b20538](https://github.com/loonghao/dcc-mcp-maya/commit/5b20538cd68c02635a2203ce7a19d2f806661092))
* **skills:** add maya-scripting, maya-utility, maya-pipeline skills ([0a2aabd](https://github.com/loonghao/dcc-mcp-maya/commit/0a2aabd1ea1fd80004360499d6763a4377dc3843))
* **skills:** add maya-shot-export, maya-material-library, maya-toon, maya-nparticles, maya-render-farm skills ([7ef3d78](https://github.com/loonghao/dcc-mcp-maya/commit/7ef3d78d845a1749662b392eae8b30d69e492bab))
* **skills:** add maya-skinning-utils, maya-rig-utils, maya-render-passes, maya-pose-library, maya-light-rig skills ([63efa00](https://github.com/loonghao/dcc-mcp-maya/commit/63efa0007888cb7cb93e0f5973293a19cc553823))
* **skills:** migrate all 369 skill scripts to dcc_mcp_core.skill API ([aa44efa](https://github.com/loonghao/dcc-mcp-maya/commit/aa44efa691a267d0a20e349a5e1993d17dfd8d15))
* **skills:** Skills SOP — 179+ Maya MCP actions, E2E coverage, multi-instance tests ([b7b2ff7](https://github.com/loonghao/dcc-mcp-maya/commit/b7b2ff724a02c65541d065b83c6592150b51c69f))


### Bug Fixes

* **annotation:** use hasattr check for standalone cmds.annotate detection ([862173b](https://github.com/loonghao/dcc-mcp-maya/commit/862173be5916740134565af278003415b93c77a3))
* **ci:** use ubuntu-22.04 for Python 3.7 (ubuntu-latest is 24.04, dropped 3.7) ([#12](https://github.com/loonghao/dcc-mcp-maya/issues/12)) ([fe2897c](https://github.com/loonghao/dcc-mcp-maya/commit/fe2897cf9ebbecf5df6f260b76256055dea6eb9d))
* **e2e:** fix annotation, metadata, script node and Python 3.7 test failures ([0f8073c](https://github.com/loonghao/dcc-mcp-maya/commit/0f8073ca165c8613e5f60061c4f9309f356eab12))
* **e2e:** resolve all e2e test failures ([4f436fa](https://github.com/loonghao/dcc-mcp-maya/commit/4f436fa0b21c83298453c8a973991e67430112e2))
* ensure Python 3.7+ compatibility across all source files ([#10](https://github.com/loonghao/dcc-mcp-maya/issues/10)) ([8373258](https://github.com/loonghao/dcc-mcp-maya/commit/83732589314ed05a62ce4f57ea324a15e8cfaa44))
* **release:** use PERSONAL_ACCESS_TOKEN for release-please PR creation ([#16](https://github.com/loonghao/dcc-mcp-maya/issues/16)) ([2b39f1f](https://github.com/loonghao/dcc-mcp-maya/commit/2b39f1f0bb559dd6b3a5f7d9efda4f315ee3313f))
* **test:** force ImportError in test_with_maya_import_error via patch.dict ([594ebc6](https://github.com/loonghao/dcc-mcp-maya/commit/594ebc6c4ab08f16017e07d0e66962fe4a1522dd))


### Code Refactoring

* **api:** fix Python 3.7 type annotations; refactor 14 skill scripts to use validate_node_exists/batch_validate_nodes; add test_skills_round26 (61 tests) ([28b41f7](https://github.com/loonghao/dcc-mcp-maya/commit/28b41f762f1a111cc3cddab5e5c91000c93c6e21))
* **api:** replace hand-written objExists guards with validate_node_exists/batch_validate_nodes in maya-attributes, maya-scene, maya-uv-ops, maya-constraints, maya-materials (34 files, 36 objExists removed); add test_skills_round27 (42 tests) ([53fbeb3](https://github.com/loonghao/dcc-mcp-maya/commit/53fbeb39aa33438163e3a7b48caeccf827ed33dc))
* **server:** migrate to create_skill_manager API + remove dead executor code ([#23](https://github.com/loonghao/dcc-mcp-maya/issues/23)) ([9dd3777](https://github.com/loonghao/dcc-mcp-maya/commit/9dd3777ecab3d6f4ea0789e77fda0ca4be3b79bc))
* **skills:** bulk migrate 136 scripts from cmds.objExists to validate_node_exists; add test_skills_round29 (25 tests) ([ed47f02](https://github.com/loonghao/dcc-mcp-maya/commit/ed47f02413cf4d3e65b80cd59bc5793b0e4aea0c))
* **skills:** migrate 18 cmds.objExists guards to validate_node_exists; add test_skills_round31 (70 tests); fix ruff E741 in test_round30 ([b24b615](https://github.com/loonghao/dcc-mcp-maya/commit/b24b615d4d46ebe879a0bcf882750db55074cd16))
* **skills:** migrate 26 list-comp cmds.objExists to batch_validate_nodes; add test_skills_round32 (76 tests) ([8ffa31c](https://github.com/loonghao/dcc-mcp-maya/commit/8ffa31c28f5933a5e2b4cf1d833b61b8bf6eae69))
* **skills:** migrate 44 cmds.objExists guards to validate_node_exists/batch_validate_nodes; add test_skills_round30 (36 tests) ([63df941](https://github.com/loonghao/dcc-mcp-maya/commit/63df941e8cc8a3eb7cf1881f3fe3b08dc4cd595b))
* **skills:** migrate all 369 skill scripts to dcc_mcp_maya.api ([acbd6a6](https://github.com/loonghao/dcc-mcp-maya/commit/acbd6a61fa1c82636dfc6cad28eb0f68721d131a))
* **skills:** migrate maya-mash, maya-selection, maya-xgen 15 scripts to skill_entry style; update test_skills_round13 for new API; add test_skills_round28 (49 tests) ([038bd17](https://github.com/loonghao/dcc-mcp-maya/commit/038bd173a27f759d2e0f59a6a03e74863c7215e9))


### Documentation

* update docs site with adapter/scene/snapshot API pages and additional guides ([3e0f0a4](https://github.com/loonghao/dcc-mcp-maya/commit/3e0f0a47b458da2bef82e4c7dec5ccafbcc322a3))

## [0.2.0](https://github.com/loonghao/dcc-mcp-maya/compare/v0.1.0...v0.2.0) (2026-04-08)

### ⚠ BREAKING CHANGES

* Removes dcc-mcp-ipc and fastmcp dependencies. The MCP server now runs directly inside Maya using dcc-mcp-core's McpHttpServer.

### Features

* Refactor to new architecture — McpHttpServer embedded in Maya ([#8](https://github.com/loonghao/dcc-mcp-maya/issues/8))
* Add MayaMcpServer with DeferredExecutor for main-thread safety
* 14 built-in MCP tools: scene management, primitives, MEL/Python scripting
* Module-level start_server() / stop_server() convenience API
* Maya plugin with DCC MCP menu and auto-start on load

### Bug Fixes

* Ensure Python 3.7+ compatibility — Optional/List typing, tomllib backport ([#10](https://github.com/loonghao/dcc-mcp-maya/issues/10))
* Use ubuntu-22.04 for Python 3.7 CI runner ([#12](https://github.com/loonghao/dcc-mcp-maya/issues/12))

## 0.1.0 (2026-04-01)

### Features

* Initial release with Maya RPyC service and external MCP adapter
