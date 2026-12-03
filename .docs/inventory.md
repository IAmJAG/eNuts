# eNuts Asset & Directory Inventory
*Auto-generated on: 2026-12-03 01:35:25 UTC*

## Current Directory Structure

```text
eNuts/
├── .bin/
│   └── scrcpy-server.jar
├── .clinerules/
│   ├── rules/
│   │   ├── CodingStyle.md
│   │   ├── Documentation.md
│   │   └── NamingConventions.md
│   └── templates/
│       └── documentTemplates.md
├── .gitignore
├── .pytest_cache/
│   ├── .gitignore
│   ├── CACHEDIR.TAG
│   ├── README.md
│   └── v/
│       └── cache/
│           ├── lastfailed
│           └── nodeids
├── .scripts/
│   └── updateInventory.py
├── .test/
│   ├── README.md
│   └── fixtures/
│       ├── ipc/
│       │   └── payloads.py
│       └── policy/
│           ├── builders.py
│           └── seeds.py
├── README.md
├── assets/
│   ├── gameInfo.json
│   ├── icons/
│   │   ├── KGRecorder.png
│   │   ├── annotation.png
│   │   ├── collapse.png
│   │   ├── dashboard.png
│   │   ├── expand.png
│   │   ├── logo.png
│   │   ├── settings.png
│   │   └── tools.png
│   ├── logo.png
│   ├── names.json
│   ├── names_categorized.json
│   └── templates/
│       ├── MiniMode.png
│       └── NormalMode.png
├── config/
│   ├── .fff
│   ├── eNuts/
│   │   └── appconfig.json
│   ├── emitter/
│   │   └── sizeBitrateMap.py
│   └── themes/
│       ├── dark
│       ├── dracula
│       ├── ironman
│       ├── light
│       ├── material
│       ├── options/
│       │   └── dark/
│       │       ├── Animation.json
│       │       └── SideBar.json
│       └── qss/
│           ├── main.css
│           ├── page.css
│           └── sideBar.css
├── src/
│   ├── TEST/
│   │   └── smoke/
│   │       ├── emitters/
│   │       └── ipc/
│   │           └── processHost.py
│   ├── __monkeyPatch.py
│   ├── eNuts/
│   │   ├── .ff
│   │   ├── UI/
│   │   │   ├── .ff
│   │   │   ├── navigation/
│   │   │   │   ├── __navigation.py
│   │   │   │   ├── __pageKeys.py
│   │   │   │   └── __sideBarMenuBuilder.py
│   │   │   ├── pages/
│   │   │   │   ├── __annotator.py
│   │   │   │   ├── __devicePage.py
│   │   │   │   ├── __helper.py
│   │   │   │   ├── __kgRecorder.py
│   │   │   │   ├── __pageKeys.py
│   │   │   │   ├── __playbackBase.py
│   │   │   │   ├── __recorderState.py
│   │   │   │   └── __smokePages.py
│   │   │   ├── widgets/
│   │   │   │   └── spinners/
│   │   │   │       ├── __evolvingNeuralBrain.py
│   │   │   │       ├── __evolvingNeuralOrb.py
│   │   │   │       └── __revolvingNeuralOrb.py
│   │   │   └── windows/
│   │   │       └── __mainWindow.py
│   │   ├── application/
│   │   │   ├── __ENUTSServices.py
│   │   │   ├── __applicationInformation.py
│   │   │   ├── __eNutsApplications.py
│   │   │   ├── __shell.py
│   │   │   ├── theme/
│   │   │   │   └── __theme.py
│   │   │   └── workspace/
│   │   │       └── __workSpace.py
│   │   ├── apps/
│   │   │   ├── main.py
│   │   │   └── mainX.py
│   │   ├── configuration/
│   │   │   ├── __eNutsConfiguration.py
│   │   │   └── __information.py
│   │   ├── services/
│   │   │   ├── .fff
│   │   │   └── proxies/
│   │   │       ├── deviceManager/
│   │   │       │   ├── __deviceDiscovery.py
│   │   │       │   ├── __deviceManager.py
│   │   │       │   └── messages/
│   │   │       │       ├── __deviceDiscoveryEnded.py
│   │   │       │       ├── __deviceDiscoveryStarted.py
│   │   │       │       ├── __deviceListInitialized.py
│   │   │       │       └── __deviceMessage.py
│   │   │       └── streamer/
│   │   │           ├── __streamManager.py
│   │   │           ├── __streamer.py
│   │   │           └── messages/
│   │   │               └── __startDeviceStream.py
│   │   └── types/
│   │       ├── .ff
│   │       └── interface/
│   │           ├── .ff
│   │           ├── UI/
│   │           │   └── windows/
│   │           │       └── __mainWindow.py
│   │           ├── application/
│   │           │   ├── __ENUTSServices.py
│   │           │   ├── __applicationInformation.py
│   │           │   ├── __shell.py
│   │           │   └── device/
│   │           ├── configuration/
│   │           │   └── __eNutsConfiguration.py
│   │           └── services/
│   │               ├── __deviceManager.py
│   │               └── __streamer.py
│   ├── fluxCore/
│   │   ├── .fff
│   │   ├── action/
│   │   │   ├── __action.py
│   │   │   └── android/
│   │   │       ├── __androidAction.py
│   │   │       ├── __const.py
│   │   │       ├── enums/
│   │   │       │   ├── __eCommands.py
│   │   │       │   ├── __eKeyCode.py
│   │   │       │   ├── __eKeyState.py
│   │   │       │   ├── __eMetaState.py
│   │   │       │   ├── __ePanelCommand.py
│   │   │       │   └── __ePowerMode.py
│   │   │       ├── gesture/
│   │   │       │   ├── __tap.py
│   │   │       │   └── __touch.py
│   │   │       └── injectKey/
│   │   │           ├── __injectKey.py
│   │   │           ├── __injectKeyBase.py
│   │   │           ├── __injectKeyPress.py
│   │   │           └── __injectKeyRelease.py
│   │   ├── configurations/
│   │   │   ├── frameRing/
│   │   │   │   ├── __decodeCapacity.py
│   │   │   │   └── __frameRing.py
│   │   │   └── scrcpy/
│   │   │       └── __SCRCPYConfig.py
│   │   ├── device/
│   │   │   ├── __SCRCPYDevice.py
│   │   │   └── __device.py
│   │   ├── devices/
│   │   │   └── __scrcpy.py
│   │   ├── emitters/
│   │   │   └── __SCRCPYEmitter.py
│   │   ├── geometry/
│   │   │   ├── __circle.py
│   │   │   ├── __point.py
│   │   │   └── __rectangle.py
│   │   ├── globals/
│   │   │   └── scrcpy.py
│   │   ├── packets/
│   │   │   ├── __SCRCPYPacket.py
│   │   │   ├── __packet.py
│   │   │   └── __tensorPacket.py
│   │   ├── policy/
│   │   │   ├── __dcPolicy.py
│   │   │   ├── __dcPolicyCore.py
│   │   │   ├── __policyOption.py
│   │   │   ├── __utilities.py
│   │   │   └── vocabulary/
│   │   │       ├── __intent.py
│   │   │       ├── __vocabulary.py
│   │   │       └── __vocabularyItem.py
│   │   ├── sockets/
│   │   │   ├── __controlSocket.py
│   │   │   ├── __socket.py
│   │   │   └── __videoSocket.py
│   │   ├── stream/
│   │   │   ├── __deviceStream.py
│   │   │   ├── __frameDecoder.py
│   │   │   ├── __ipcDeviceStream.py
│   │   │   ├── __presenter.py
│   │   │   ├── __streamDevice.py
│   │   │   ├── __streamHelpers.py
│   │   │   ├── frameBuffer/
│   │   │   │   ├── __bufferSlot.py
│   │   │   │   ├── __frameBuffer.py
│   │   │   │   └── __frameBufferConfiguration.py
│   │   │   └── frameRing/
│   │   │       ├── __frameRing.py
│   │   │       └── slot/
│   │   │           └── __ringSlot.py
│   │   ├── types/
│   │   │   ├── .fff
│   │   │   ├── __eDecodeFormat.py
│   │   │   ├── __eSlotFlag.py
│   │   │   ├── __eTimeDeltaFormat.py
│   │   │   └── interface/
│   │   │       ├── action/
│   │   │       │   ├── __actionMetadata.py
│   │   │       │   └── __androidAction.py
│   │   │       ├── configuration/
│   │   │       │   ├── .fff
│   │   │       │   └── scrcpy/
│   │   │       │       └── __SCRCPYConfig.py
│   │   │       ├── device/
│   │   │       │   └── __device.py
│   │   │       ├── devices/
│   │   │       │   └── __scrcpy.py
│   │   │       ├── emitters/
│   │   │       │   ├── __SCRCPYEmitter.py
│   │   │       │   └── __emitter.py
│   │   │       ├── geometry/
│   │   │       │   ├── __geoBase.py
│   │   │       │   └── __point.py
│   │   │       ├── packets/
│   │   │       │   ├── __imagePacket.py
│   │   │       │   └── __packet.py
│   │   │       ├── policy/
│   │   │       │   ├── __policy.py
│   │   │       │   └── vocabulary/
│   │   │       │       ├── __vocabulary.py
│   │   │       │       └── __vocabularyItem.py
│   │   │       ├── sockets/
│   │   │       │   ├── __controlSocket.py
│   │   │       │   ├── __socket.py
│   │   │       │   └── __videoSocket.py
│   │   │       └── stream/
│   │   │           ├── __frameConsumer.py
│   │   │           ├── __frameView.py
│   │   │           ├── frameBuffer/
│   │   │           │   ├── __bufferSlot.py
│   │   │           │   └── __frameBuffer.py
│   │   │           └── frameRing/
│   │   │               ├── __frameRing.py
│   │   │               └── slot/
│   │   │                   └── __ringSlot.py
│   │   └── utilities/
│   │       ├── __adbutils.py
│   │       ├── __frame.py
│   │       ├── __socket.py
│   │       ├── __torch.py
│   │       ├── pyav/
│   │       │   └── __pyAV.py
│   │       └── scrcpy/
│   │           └── __scrcpy.py
│   ├── jAGFx/
│   │   ├── .fff
│   │   ├── IPC/
│   │   │   ├── __IOQueue.py
│   │   │   ├── __bridge.py
│   │   │   ├── __endpointx.py
│   │   │   ├── __exceptions.py
│   │   │   ├── __helper.py
│   │   │   ├── __processHost.py
│   │   │   ├── __workers.py
│   │   │   ├── control/
│   │   │   │   └── __bridge.py
│   │   │   ├── message/
│   │   │   │   ├── __handshake.py
│   │   │   │   ├── __heartBeat.py
│   │   │   │   ├── __information.py
│   │   │   │   ├── __message.py
│   │   │   │   └── __terminate.py
│   │   │   ├── relay/
│   │   │   │   ├── __client.py
│   │   │   │   ├── __manager.py
│   │   │   │   └── __proxy.py
│   │   │   └── workerBase/
│   │   │       ├── __deviceMngr.py
│   │   │       ├── __endpoint.py
│   │   │       └── __workerbase.py
│   │   ├── collections/
│   │   │   ├── __tsDictionary.py
│   │   │   └── __tsList.py
│   │   ├── configuration/
│   │   │   ├── __applicationConfig.py
│   │   │   └── __configuration.py
│   │   ├── dependencyInjection/
│   │   │   ├── Providers/
│   │   │   │   └── __provider.py
│   │   │   ├── abstracts/
│   │   │   │   └── __dependent.py
│   │   │   └── lifecycle/
│   │   │       ├── __factory.py
│   │   │       ├── __lifecyclebase.py
│   │   │       ├── __singleton.py
│   │   │       └── __transient.py
│   │   ├── globals/
│   │   │   ├── serializer.py
│   │   │   └── services.py
│   │   ├── logging/
│   │   │   ├── __log.py
│   │   │   ├── __logging.py
│   │   │   ├── __utilities.py
│   │   │   ├── data/
│   │   │   │   ├── __baseSourceInformation.py
│   │   │   │   └── __callerInformation.py
│   │   │   ├── filters/
│   │   │   │   └── __namespaceFilter.py
│   │   │   ├── formatters/
│   │   │   │   └── __defaultFormatter.py
│   │   │   └── handlers/
│   │   │       ├── __dateRotatingFileHandler.py
│   │   │       └── __dynamicQueueHandler.py
│   │   ├── names/
│   │   │   ├── __helpers.py
│   │   │   └── __names.py
│   │   ├── serializer/
│   │   │   ├── __serializable.py
│   │   │   └── __utilities.py
│   │   ├── services/
│   │   │   ├── __asyncProcess.py
│   │   │   ├── __asyncService.py
│   │   │   └── __subscription.py
│   │   ├── singleton/
│   │   │   └── __singleton.py
│   │   ├── types/
│   │   │   ├── __ANSIColors.py
│   │   │   ├── __color.py
│   │   │   ├── __eProxyState.py
│   │   │   ├── __typeChecks.py
│   │   │   └── interface/
│   │   │       ├── .fff
│   │   │       ├── communication/
│   │   │       │   ├── __IOQueue.py
│   │   │       │   ├── __bridge.py
│   │   │       │   ├── __endpoint.py
│   │   │       │   ├── __processHost.py
│   │   │       │   ├── messages/
│   │   │       │   │   └── __message.py
│   │   │       │   └── relay/
│   │   │       │       ├── __client.py
│   │   │       │       └── __proxy.py
│   │   │       ├── configuration/
│   │   │       │   ├── __applicationConfiguration.py
│   │   │       │   └── __configuration.py
│   │   │       ├── dependencyInjection/
│   │   │       │   ├── __dependency.py
│   │   │       │   ├── __dependent.py
│   │   │       │   └── __provider.py
│   │   │       ├── logger/
│   │   │       │   └── __sourceInformation.py
│   │   │       ├── serializer/
│   │   │       │   └── __serializable.py
│   │   │       └── services/
│   │   │           ├── __services.py
│   │   │           └── __subscription.py
│   │   └── workflow/
│   │       └── __workflow.py
│   ├── jAGQt/
│   │   ├── .ff
│   │   ├── animations/
│   │   │   ├── __animationBase.py
│   │   │   ├── __pixmapUtils.py
│   │   │   ├── __sizeAnimationBase.py
│   │   │   ├── blinds/
│   │   │   │   ├── __blindsAnimationBase.py
│   │   │   │   ├── __blindsIn.py
│   │   │   │   ├── __blindsOut.py
│   │   │   │   ├── __blindsTransition.py
│   │   │   │   └── __eBlindsOrientation.py
│   │   │   ├── drawer/
│   │   │   │   ├── __drawerAnimationBase.py
│   │   │   │   ├── __drawerIn.py
│   │   │   │   ├── __drawerOut.py
│   │   │   │   ├── __drawerTransition.py
│   │   │   │   └── __eDrawerDirection.py
│   │   │   ├── rubberband/
│   │   │   │   └── __rubberBand.py
│   │   │   └── wipe/
│   │   │       ├── __eWipeMode.py
│   │   │       ├── __wipeAnimationBase.py
│   │   │       ├── __wipeIn.py
│   │   │       ├── __wipeOut.py
│   │   │       └── __wipeTransition.py
│   │   ├── icons/
│   │   │   └── animations/
│   │   ├── options/
│   │   │   ├── __animationOptions.py
│   │   │   ├── __optionsBase.py
│   │   │   └── __sideBarOptions.py
│   │   ├── types/
│   │   │   ├── .fff
│   │   │   ├── __eFitMode.py
│   │   │   └── interface/
│   │   │       ├── .fff
│   │   │       ├── animations/
│   │   │       │   └── __animation.py
│   │   │       ├── components/
│   │   │       │   └── __componentBase.py
│   │   │       ├── icons/
│   │   │       │   └── animation/
│   │   │       ├── qt/
│   │   │       │   └── __qwindow.py
│   │   │       ├── widgets/
│   │   │       │   ├── __page.py
│   │   │       │   ├── commandBar/
│   │   │       │   │   ├── __commandBar.py
│   │   │       │   │   ├── __commandBarButton.py
│   │   │       │   │   └── __commandBarGroup.py
│   │   │       │   ├── dashboard/
│   │   │       │   └── icons/
│   │   │       └── window/
│   │   │           ├── __mainWindowBase.py
│   │   │           └── windowBase/
│   │   │               └── __windowBase.py
│   │   ├── utilities/
│   │   │   ├── __animation.py
│   │   │   ├── __layout.py
│   │   │   └── __pushButton.py
│   │   ├── widgets/
│   │   │   ├── canvas/
│   │   │   │   ├── __canvas.py
│   │   │   │   ├── __canvasBase.py
│   │   │   │   └── __glCanvas.py
│   │   │   ├── commandBar/
│   │   │   │   ├── __base.py
│   │   │   │   ├── __commandBar.py
│   │   │   │   ├── __commandBarGroup.py
│   │   │   │   └── commandBarButton/
│   │   │   │       └── __commandBarButton.py
│   │   │   ├── components/
│   │   │   │   ├── __componentBase.py
│   │   │   │   └── __objectName.py
│   │   │   ├── dashboard/
│   │   │   ├── header/
│   │   │   │   ├── __header.py
│   │   │   │   └── __iconPosition.py
│   │   │   ├── icon/
│   │   │   │   ├── __icon.py
│   │   │   │   └── __stateFullIcon.py
│   │   │   ├── image/
│   │   │   ├── page/
│   │   │   │   └── __page.py
│   │   │   ├── sideBar/
│   │   │   │   ├── __eSideBarState.py
│   │   │   │   ├── __sideBar.py
│   │   │   │   ├── components/
│   │   │   │   │   ├── __sideBarHeader.py
│   │   │   │   │   └── __sideBarItem.py
│   │   │   │   └── menu/
│   │   │   │       ├── __eSideBarMenuRole.py
│   │   │   │       ├── __sideBarMenu.py
│   │   │   │       └── __sideBarMenuItem.py
│   │   │   └── text/
│   │   │       ├── __description.py
│   │   │       ├── __text.py
│   │   │       └── __title.py
│   │   └── window/
│   │       ├── __mainWindowBase.py
│   │       └── windowBase/
│   │           └── __windowBase.py
│   ├── main.py
│   └── utilities/
│       ├── __asyncio.py
│       ├── __cacheClean.py
│       ├── __frame.py
│       ├── __helpers.py
│       ├── __module.py
│       ├── __sysArguments.py
│       ├── __time.py
│       ├── asyncADB/
│       │   └── __asyncADB.py
│       └── io/
│           └── __io.py
└── typings/
    └── __builtins__.pyi
```

---

## File Details & Code Components

```text
.scripts:
	updateInventory.py - 
		FUNCTION(S):
			_runGitCommand -> : _rungitcommand
			_shouldIncludeFile -> : _shouldincludefile
			_findDocPath -> : _finddocpath
			_parsePythonFile -> : _parsepythonfile
			_parseChangeHistory -> : _parsechangehistory
			_buildTreeLines -> : _buildtreelines
			_buildFileDetailsLines -> : _buildfiledetailslines
			generateInventory -> : generateinventory
		CONSTANTS(S)/GLOBAL(S)
			C_TARGET_DIR -> : c_target_dir
			C_DOCS_DIR -> : c_docs_dir
			C_OUTPUT_FILE -> : c_output_file
			C_MAX_COMMITS -> : c_max_commits
			C_EXCLUDED_EXTENSIONS -> : c_excluded_extensions
			C_EXCLUDED_DIRECTORIES -> : c_excluded_directories
			C_EXCLUDED_FILES -> : c_excluded_files
			C_EXCLUDED_VARIABLES -> : c_excluded_variables

.test/fixtures/ipc:
	payloads.py - 
		CLASSE(S):
			SmokePayload -> : smokepayload

.test/fixtures/policy:
	builders.py - 
		FUNCTION(S):
			buildOptions -> : buildoptions
	seeds.py - 
		CONSTANTS(S)/GLOBAL(S)
			SEED_ACTIONS -> : seed_actions
			SEED_ARGUMENT_KINDS -> : seed_argument_kinds
			SEED_INTENTS -> : seed_intents

config/emitter:
	sizeBitrateMap.py - 

src:
	__monkeyPatch.py - 
	main.py - 
		FUNCTION(S):
			_program -> : _program
			program -> : program
		CONSTANTS(S)/GLOBAL(S)
			LOG_LEVEL -> : log_level

src/eNuts/application:
	__ENUTSServices.py - 
		CLASSE(S):
			eNutsServices -> : enutsservices
		CONSTANTS(S)/GLOBAL(S)
			DEVICE_MANAGER_CLIENT_ID -> : device_manager_client_id
	__applicationInformation.py - 
		CLASSE(S):
			ApplicationInformation -> : applicationinformation
	__eNutsApplications.py - 
		CLASSE(S):
			eNutsApplication -> : enutsapplication
		CONSTANTS(S)/GLOBAL(S)
			CONFIG_DIR -> : config_dir
	__shell.py - 
		CLASSE(S):
			Shell -> : shell

src/eNuts/application/theme:
	__theme.py - 
		FUNCTION(S):
			loadStyles -> : loadstyles
			_loadPalette -> : _loadpalette
			loadStyle -> : loadstyle
		CONSTANTS(S)/GLOBAL(S)
			C_QSS_DIR -> : c_qss_dir
			C_QSS_EXTS -> : c_qss_exts

src/eNuts/application/workspace:
	__workSpace.py - 
		CLASSE(S):
			WorkSpace -> : workspace
		CONSTANTS(S)/GLOBAL(S)
			C_SIDEBAR_ANIMATION_TYPE -> : c_sidebar_animation_type
			C_SIDEBAR_ANIMATION_MS -> : c_sidebar_animation_ms
			C_ON_FRAME -> : c_on_frame
			QSPolicy -> : qspolicy
			StyleBackground -> : stylebackground

src/eNuts/apps:
	main.py - 
		FUNCTION(S):
			main -> : main
			program -> : program
	mainX.py - 
		FUNCTION(S):
			main -> : main
			program -> : program

src/eNuts/configuration:
	__eNutsConfiguration.py - 
		CLASSE(S):
			eNutsConfiguration -> : enutsconfiguration
		CONSTANTS(S)/GLOBAL(S)
			CONFIG_PATH -> : config_path
	__information.py - 
		CLASSE(S):
			ApplicationInformation -> : applicationinformation

src/eNuts/services/proxies/deviceManager:
	__deviceDiscovery.py - 
		FUNCTION(S):
			deviceDiscovery -> : devicediscovery
			_discovery -> : _discovery
			deviceMessageHandler -> : devicemessagehandler
		CONSTANTS(S)/GLOBAL(S)
			POLL_INTERVAL -> : poll_interval
			Handler -> : handler
	__deviceManager.py - 
		CLASSE(S):
			DeviceManager -> : devicemanager

src/eNuts/services/proxies/deviceManager/messages:
	__deviceDiscoveryEnded.py - 
		CLASSE(S):
			DeviceDiscoveryEnded -> : devicediscoveryended
	__deviceDiscoveryStarted.py - 
		CLASSE(S):
			DeviceDiscoveryStarted -> : devicediscoverystarted
	__deviceListInitialized.py - 
		CLASSE(S):
			DeviceListInitialized -> : devicelistinitialized
	__deviceMessage.py - 
		CLASSE(S):
			_deviceUpdate -> : _deviceupdate
			DeviceAdded -> : deviceadded
			DeviceRemoved -> : deviceremoved

src/eNuts/services/proxies/streamer:
	__streamManager.py - 
		FUNCTION(S):
			streamStarter -> : streamstarter
			streamerMessageHandler -> : streamermessagehandler
			_initializeDevice -> : _initializedevice
		CONSTANTS(S)/GLOBAL(S)
			STREAMER_ID -> : streamer_id
			Handler -> : handler
			scrcpy -> : scrcpy
	__streamer.py - 
		CLASSE(S):
			Streamer -> : streamer

src/eNuts/services/proxies/streamer/messages:
	__startDeviceStream.py - 
		CLASSE(S):
			startDeviceStream -> : startdevicestream

src/eNuts/types/interface/application:
	__ENUTSServices.py - 
		CLASSE(S):
			iENUTSServices -> : ienutsservices
	__applicationInformation.py - 
		CLASSE(S):
			iApplicationInformation -> : iapplicationinformation
	__shell.py - 
		CLASSE(S):
			iShell -> : ishell

src/eNuts/types/interface/configuration:
	__eNutsConfiguration.py - 
		CLASSE(S):
			iENUTSConfiguration -> : ienutsconfiguration

src/eNuts/types/interface/services:
	__deviceManager.py - 
		CLASSE(S):
			iDeviceManager -> : idevicemanager
	__streamer.py - 
		CLASSE(S):
			iStreamer -> : istreamer

src/eNuts/types/interface/UI/windows:
	__mainWindow.py - 
		CLASSE(S):
			iENUTSWindow -> : ienutswindow

src/eNuts/UI/navigation:
	__navigation.py - 
		FUNCTION(S):
			resolvePageClass -> : resolvepageclass
			buildBlankPage -> : buildblankpage
			_flattenEntries -> : _flattenentries
			instantiatePage -> : instantiatepage
			buildNavigationPages -> : buildnavigationpages
		CONSTANTS(S)/GLOBAL(S)
			C_DEFAULT_PAGE_TYPE -> : c_default_page_type
			PAGE_AND_MENU -> : page_and_menu
	__pageKeys.py - 
		FUNCTION(S):
			devicePageKeyFromId -> : devicepagekeyfromid
			devicePageKey -> : devicepagekey
			serialFromPageKey -> : serialfrompagekey
		CONSTANTS(S)/GLOBAL(S)
			PAGE_DASHBOARD -> : page_dashboard
			PAGE_DEVICES -> : page_devices
			PAGE_TOOLS -> : page_tools
			PAGE_ANNOTATOR -> : page_annotator
			PAGE_KG_RECORDER -> : page_kg_recorder
			PAGE_SETTINGS -> : page_settings
			G_DEVICE_KEY_PREFIX -> : g_device_key_prefix
			G_DEVICE_NONE -> : g_device_none
	__sideBarMenuBuilder.py - 
		FUNCTION(S):
			setPageKey -> : setpagekey
			pageKeyOf -> : pagekeyof
			_iconOf -> : _iconof
			_addEntry -> : _addentry
			buildSideBarMenu -> : buildsidebarmenu
		CONSTANTS(S)/GLOBAL(S)
			G_PAGE_KEY_PROP -> : g_page_key_prop

src/eNuts/UI/pages:
	__annotator.py - 
		CLASSE(S):
			Annotator -> : annotator
	__devicePage.py - 
		CLASSE(S):
			DeviceFrameBridge -> : deviceframebridge
		FUNCTION(S):
			buildDevicePage -> : builddevicepage
			_applyFrame -> : _applyframe
	__helper.py - 
		CONSTANTS(S)/GLOBAL(S)
			C_QT_TO_ANDROID -> : c_qt_to_android
	__kgRecorder.py - 
		CLASSE(S):
			KGRecorder -> : kgrecorder
	__pageKeys.py - 
	__playbackBase.py - 
		CLASSE(S):
			PlaybackBase -> : playbackbase
	__recorderState.py - 
		CLASSE(S):
			eKGRecorderState -> : ekgrecorderstate
	__smokePages.py - 
		FUNCTION(S):
			buildSmokeTestPages -> : buildsmoketestpages
		CONSTANTS(S)/GLOBAL(S)
			PAGE_KEYS -> : page_keys

src/eNuts/UI/widgets/spinners:
	__evolvingNeuralBrain.py - 
		CLASSE(S):
			_BrainBakeWorker -> : _brainbakeworker
			EvolvingNeuralBrain -> : evolvingneuralbrain
		FUNCTION(S):
			_hash01 -> : _hash01
			_brainPoint -> : _brainpoint
	__evolvingNeuralOrb.py - 
		CLASSE(S):
			_MeshBakeWorker -> : _meshbakeworker
			EvolvingNeuralOrb -> : evolvingneuralorb
		FUNCTION(S):
			_spherePoint -> : _spherepoint
	__revolvingNeuralOrb.py - 
		CLASSE(S):
			RevolvingNeuralOrb -> : revolvingneuralorb

src/eNuts/UI/windows:
	__mainWindow.py - 
		CLASSE(S):
			ENUTSWindow -> : enutswindow

src/fluxCore/action:
	__action.py - 
		CLASSE(S):
			Action -> : action
		CONSTANTS(S)/GLOBAL(S)
			DEVICE_MINIMUM_WAIT -> : device_minimum_wait

src/fluxCore/action/android:
	__androidAction.py - 
		CLASSE(S):
			AndroidAction -> : androidaction
	__const.py - 
		CONSTANTS(S)/GLOBAL(S)
			PRESSURE_MAX -> : pressure_max
			PRESSURE_MIN -> : pressure_min
			PRIMARY_BUTTON -> : primary_button
			DEFAULT_FINGER_ID -> : default_finger_id

src/fluxCore/action/android/enums:
	__eCommands.py - 
		CLASSE(S):
			eCommandType -> : ecommandtype
	__eKeyCode.py - 
		CLASSE(S):
			eKeyCode -> : ekeycode
	__eKeyState.py - 
		CLASSE(S):
			eKeyState -> : ekeystate
	__eMetaState.py - 
		CLASSE(S):
			eMetaState -> : emetastate
	__ePanelCommand.py - 
		CLASSE(S):
			ePanelCommand -> : epanelcommand
	__ePowerMode.py - 
		CLASSE(S):
			ePowerMode -> : epowermode

src/fluxCore/action/android/gesture:
	__tap.py - 
		CLASSE(S):
			Tap -> : tap
	__touch.py - 
		CLASSE(S):
			Touch -> : touch

src/fluxCore/action/android/injectKey:
	__injectKey.py - 
		CLASSE(S):
			InjectKey -> : injectkey
	__injectKeyBase.py - 
		CLASSE(S):
			InjectKeyBase -> : injectkeybase
	__injectKeyPress.py - 
		CLASSE(S):
			InjectKeyPress -> : injectkeypress
	__injectKeyRelease.py - 
		CLASSE(S):
			InjectKeyRelease -> : injectkeyrelease

src/fluxCore/configurations/frameRing:
	__decodeCapacity.py - 
		CLASSE(S):
			DecodeCapacity -> : decodecapacity
	__frameRing.py - 
		CLASSE(S):
			FrameRingConfiguration -> : frameringconfiguration

src/fluxCore/configurations/scrcpy:
	__SCRCPYConfig.py - 
		CLASSE(S):
			SCRCPYConfig -> : scrcpyconfig

src/fluxCore/device:
	__SCRCPYDevice.py - 
		CLASSE(S):
			SCRCPYDevice -> : scrcpydevice
	__device.py - 
		CLASSE(S):
			Device -> : device

src/fluxCore/devices:
	__scrcpy.py - 
		CLASSE(S):
			SCRCPY -> : scrcpy

src/fluxCore/emitters:
	__SCRCPYEmitter.py - 
		CLASSE(S):
			SCRCPYEmitter -> : scrcpyemitter
		CONSTANTS(S)/GLOBAL(S)
			C_METADATA_TIMEOUT_S -> : c_metadata_timeout_s

src/fluxCore/geometry:
	__circle.py - 
		CLASSE(S):
			Circle -> : circle
	__point.py - 
		CLASSE(S):
			Point -> : point
	__rectangle.py - 
		CLASSE(S):
			Rectangle -> : rectangle

src/fluxCore/globals:
	scrcpy.py - 
		CONSTANTS(S)/GLOBAL(S)
			G_SCRCPY_JAR_NAME -> : g_scrcpy_jar_name
			G_SCRCPY_SERVER_PATH -> : g_scrcpy_server_path
			G_SCRCPY_ANDROID_PATH -> : g_scrcpy_android_path
			G_SCRCPY_MAX_SIZE -> : g_scrcpy_max_size
			G_SCRCPY_MAX_FPS -> : g_scrcpy_max_fps
			G_SCRCPY_BITRATEMAP -> : g_scrcpy_bitratemap

src/fluxCore/packets:
	__SCRCPYPacket.py - 
		CLASSE(S):
			SCRCPYPacket -> : scrcpypacket
	__packet.py - 
		CLASSE(S):
			Packet -> : packet
	__tensorPacket.py - 
		CLASSE(S):
			TensorPacket -> : tensorpacket

src/fluxCore/policy:
	__dcPolicy.py - 
		CLASSE(S):
			DCPolicy -> : dcpolicy
	__dcPolicyCore.py - 
		CLASSE(S):
			DCPolicyCore -> : dcpolicycore
	__policyOption.py - 
		CLASSE(S):
			PolicyOptions -> : policyoptions
	__utilities.py - 
		FUNCTION(S):
			getFeatureDimension -> : getfeaturedimension
			buildBackbone -> : buildbackbone
		CONSTANTS(S)/GLOBAL(S)
			G_DEFAULT_EMBEDDING_DIMENSION -> : g_default_embedding_dimension
			G_DEFAULT_FREEZE_BACKBONE -> : g_default_freeze_backbone
			G_DEFAULT_SPATIAL_OUTPUT_DIMENSION -> : g_default_spatial_output_dimension
			G_NORMALIZE_MEAN -> : g_normalize_mean
			G_NORMALIZE_STD -> : g_normalize_std
			G_DEFAULT_IMAGE_RESIZE -> : g_default_image_resize
			G_PARAM_DIM -> : g_param_dim
			G_DEFAULT_STACK_SIZE -> : g_default_stack_size
			G_DEFAULT_FEATURE_DIMENSION -> : g_default_feature_dimension

src/fluxCore/policy/vocabulary:
	__intent.py - 
		CLASSE(S):
			Intent -> : intent
	__vocabulary.py - 
		CLASSE(S):
			Vocabulary -> : vocabulary
	__vocabularyItem.py - 
		CLASSE(S):
			VocabularyItem -> : vocabularyitem

src/fluxCore/sockets:
	__controlSocket.py - 
		CLASSE(S):
			ControlSocket -> : controlsocket
	__socket.py - 
		CLASSE(S):
			SocketBase -> : socketbase
	__videoSocket.py - 
		CLASSE(S):
			VideoSocket -> : videosocket

src/fluxCore/stream:
	__deviceStream.py - 
		CLASSE(S):
			LocalDeviceStream -> : localdevicestream
		CONSTANTS(S)/GLOBAL(S)
			C_ON_FRAME -> : c_on_frame
			C_ON_METADATA_UPDATE -> : c_on_metadata_update
			C_ON_ERROR -> : c_on_error
			C_ON_INITIALIZED -> : c_on_initialized
			C_ON_STARTING -> : c_on_starting
			C_ON_STARTED -> : c_on_started
			C_ON_STOPPING -> : c_on_stopping
			C_ON_STOPPED -> : c_on_stopped
			C_ON_PAUSED -> : c_on_paused
			C_ON_RESUMED -> : c_on_resumed
			C_LIFECYCLE_EVENTS -> : c_lifecycle_events
	__frameDecoder.py - 
		CLASSE(S):
			FrameDecoder -> : framedecoder
	__ipcDeviceStream.py - 
		CLASSE(S):
			IpcDeviceStream -> : ipcdevicestream
	__presenter.py - 
		CLASSE(S):
			Presenter -> : presenter
		CONSTANTS(S)/GLOBAL(S)
			C_DEFAULT_DISPLAY_FPS -> : c_default_display_fps
	__streamDevice.py - 
		CLASSE(S):
			LocalDeviceStream -> : localdevicestream
		CONSTANTS(S)/GLOBAL(S)
			C_ON_FRAME -> : c_on_frame
			C_ON_METADATA_UPDATE -> : c_on_metadata_update
			C_ON_ERROR -> : c_on_error
			C_ON_INITIALIZED -> : c_on_initialized
			C_ON_STARTING -> : c_on_starting
			C_ON_STARTED -> : c_on_started
			C_ON_STOPPING -> : c_on_stopping
			C_ON_STOPPED -> : c_on_stopped
			C_ON_PAUSED -> : c_on_paused
			C_ON_RESUMED -> : c_on_resumed
			C_LIFECYCLE_EVENTS -> : c_lifecycle_events
	__streamHelpers.py - 
		FUNCTION(S):
			validateRingSize -> : validateringsize
		CONSTANTS(S)/GLOBAL(S)
			C_DEFAULT_RING_SIZE -> : c_default_ring_size
			C_RING_SIZES -> : c_ring_sizes
			C_MIN_RING_SIZE -> : c_min_ring_size

src/fluxCore/stream/frameBuffer:
	__bufferSlot.py - 
		CLASSE(S):
			BufferSlot -> : bufferslot
	__frameBuffer.py - 
		CLASSE(S):
			FrameBuffer -> : framebuffer
	__frameBufferConfiguration.py - 
		CLASSE(S):
			FrameBufferConfiguration -> : framebufferconfiguration

src/fluxCore/stream/frameRing:
	__frameRing.py - 
		CLASSE(S):
			FrameRing -> : framering
		CONSTANTS(S)/GLOBAL(S)
			C_DECODE_QUEUE_MINIMUM -> : c_decode_queue_minimum
			C_DECODE_QUEUE_MAXIMUM -> : c_decode_queue_maximum
			C_DECODE_QUEUE_SIZE -> : c_decode_queue_size
			C_EVICT_PERCENT -> : c_evict_percent
			C_RING_HIGH_WATERMARK -> : c_ring_high_watermark
			C_STOP_TOKEN -> : c_stop_token

src/fluxCore/stream/frameRing/slot:
	__ringSlot.py - 
		CLASSE(S):
			RingSlot -> : ringslot

src/fluxCore/types:
	__eDecodeFormat.py - 
		CLASSE(S):
			eDecodeFormat -> : edecodeformat
	__eSlotFlag.py - 
		CLASSE(S):
			eSlotFlag -> : eslotflag
	__eTimeDeltaFormat.py - 
		CLASSE(S):
			eTimeDeltaFormat -> : etimedeltaformat

src/fluxCore/types/interface/action:
	__actionMetadata.py - 
		CLASSE(S):
			iActionMetadata -> : iactionmetadata
		CONSTANTS(S)/GLOBAL(S)
			DEVICE_MINIMUM_WAIT -> : device_minimum_wait
	__androidAction.py - 
		CLASSE(S):
			iAndroidAction -> : iandroidaction

src/fluxCore/types/interface/configuration/scrcpy:
	__SCRCPYConfig.py - 
		CLASSE(S):
			iSCRCPYConfig -> : iscrcpyconfig

src/fluxCore/types/interface/device:
	__device.py - 
		CLASSE(S):
			iDevice -> : idevice

src/fluxCore/types/interface/devices:
	__scrcpy.py - 
		CLASSE(S):
			iSCRCPY -> : iscrcpy

src/fluxCore/types/interface/emitters:
	__SCRCPYEmitter.py - 
		CLASSE(S):
			iSCRCPYEmitter -> : iscrcpyemitter
	__emitter.py - 
		CLASSE(S):
			iEmitter -> : iemitter

src/fluxCore/types/interface/geometry:
	__geoBase.py - 
		CLASSE(S):
			iGeometry -> : igeometry
	__point.py - 
		CLASSE(S):
			iPoint -> : ipoint

src/fluxCore/types/interface/packets:
	__imagePacket.py - 
		CLASSE(S):
			iImagePacket -> : iimagepacket
	__packet.py - 
		CLASSE(S):
			iPacket -> : ipacket

src/fluxCore/types/interface/policy:
	__policy.py - 
		CLASSE(S):
			iPolicy -> : ipolicy

src/fluxCore/types/interface/policy/vocabulary:
	__vocabulary.py - 
		CLASSE(S):
			iVocabulary -> : ivocabulary
	__vocabularyItem.py - 
		CLASSE(S):
			iVocabularyItem -> : ivocabularyitem

src/fluxCore/types/interface/sockets:
	__controlSocket.py - 
		CLASSE(S):
			iControlSocket -> : icontrolsocket
	__socket.py - 
		CLASSE(S):
			iSocket -> : isocket
	__videoSocket.py - 
		CLASSE(S):
			iVideoSocket -> : ivideosocket

src/fluxCore/types/interface/stream:
	__frameConsumer.py - 
		CLASSE(S):
			iFrameConsumer -> : iframeconsumer
	__frameView.py - 
		CLASSE(S):
			iFrameView -> : iframeview

src/fluxCore/types/interface/stream/frameBuffer:
	__bufferSlot.py - 
		CLASSE(S):
			iBufferSlot -> : ibufferslot
	__frameBuffer.py - 
		CLASSE(S):
			iFrameBuffer -> : iframebuffer

src/fluxCore/types/interface/stream/frameRing:
	__frameRing.py - 
		CLASSE(S):
			iFrameRing -> : iframering

src/fluxCore/types/interface/stream/frameRing/slot:
	__ringSlot.py - 
		CLASSE(S):
			iRingSlot -> : iringslot

src/fluxCore/utilities:
	__adbutils.py - 
		FUNCTION(S):
			getADBDevice -> : getadbdevice
	__frame.py - 
		FUNCTION(S):
			_parseFrameHeader -> : _parseframeheader
			ReadSingleFrame -> : readsingleframe
			AsyncReadSingleFrame -> : asyncreadsingleframe
		CONSTANTS(S)/GLOBAL(S)
			C_MAX_FRAME_BYTES -> : c_max_frame_bytes
			C_FLAG_CONFIG -> : c_flag_config
			C_FLAG_KEYFRAME -> : c_flag_keyframe
			C_PTS_MASK -> : c_pts_mask
	__socket.py - 
		FUNCTION(S):
			ReadExact -> : readexact
			AsyncReadExact -> : asyncreadexact
			ReadAll -> : readall
			AsyncReadAll -> : asyncreadall
		CONSTANTS(S)/GLOBAL(S)
			C_RECV_CHUNK -> : c_recv_chunk
	__torch.py - 
		FUNCTION(S):
			getTorchDevice -> : gettorchdevice
			deterministicEmbedding -> : deterministicembedding
		CONSTANTS(S)/GLOBAL(S)
			G_DEFAULT_EMBED_DIM -> : g_default_embed_dim
			G_DEFAULT_FEATURE_DIM -> : g_default_feature_dim
			G_NORMALIZE_MEAN -> : g_normalize_mean
			G_NORMALIZE_STD -> : g_normalize_std
			G_FRAME_SIZE -> : g_frame_size
			G_PARAM_DIM -> : g_param_dim

src/fluxCore/utilities/pyav:
	__pyAV.py - 
		FUNCTION(S):
			createCodecContext -> : createcodeccontext

src/fluxCore/utilities/scrcpy:
	__scrcpy.py - 
		FUNCTION(S):
			isSCRCPYServerDeployed -> : isscrcpyserverdeployed
			pushSCRCPYServer -> : pushscrcpyserver
			deployServer -> : deployserver
			getSCRCPYADBSocket -> : getscrcpyadbsocket

src/jAGFx/collections:
	__tsDictionary.py - 
		CLASSE(S):
			TSDictionary -> : tsdictionary
	__tsList.py - 
		CLASSE(S):
			TSList -> : tslist

src/jAGFx/configuration:
	__applicationConfig.py - 
		CLASSE(S):
			ApplicationConfiguration -> : applicationconfiguration
		CONSTANTS(S)/GLOBAL(S)
			CONFIG_PATH -> : config_path
			CONFIG_FILENAME -> : config_filename
	__configuration.py - 
		CLASSE(S):
			Configuration -> : configuration
			Configuration -> : configuration

src/jAGFx/dependencyInjection/abstracts:
	__dependent.py - 
		CLASSE(S):
			Dependent -> : dependent

src/jAGFx/dependencyInjection/lifecycle:
	__factory.py - 
		CLASSE(S):
			Factory -> : factory
	__lifecyclebase.py - 
		CLASSE(S):
			LifeCycleBase -> : lifecyclebase
		CONSTANTS(S)/GLOBAL(S)
			D -> : d
	__singleton.py - 
		CLASSE(S):
			Singleton -> : singleton
	__transient.py - 
		CLASSE(S):
			Transient -> : transient

src/jAGFx/dependencyInjection/Providers:
	__provider.py - 
		CLASSE(S):
			_provider -> : _provider
		CONSTANTS(S)/GLOBAL(S)
			Provider -> : provider

src/jAGFx/globals:
	serializer.py - 
		CONSTANTS(S)/GLOBAL(S)
			KNOWN_TYPES -> : known_types
	services.py - 
		CONSTANTS(S)/GLOBAL(S)
			C_DEFAULT_STOP_TIMEOUT -> : c_default_stop_timeout
			LOG_LEVEL -> : log_level

src/jAGFx/IPC:
	__IOQueue.py - 
		CLASSE(S):
			IOQueue -> : ioqueue
	__bridge.py - 
		CLASSE(S):
			Bridge -> : bridge
		CONSTANTS(S)/GLOBAL(S)
			MessageProcessor -> : messageprocessor
	__endpointx.py - 
		CLASSE(S):
			EndpointX -> : endpointx
	__exceptions.py - 
		CLASSE(S):
			ProxyNotFoundException -> : proxynotfoundexception
	__helper.py - 
		FUNCTION(S):
			drainQueue -> : drainqueue
			asyncDrainQueue -> : asyncdrainqueue
			closeQueue -> : closequeue
			asyncCloseQueue -> : asyncclosequeue
	__processHost.py - 
		CLASSE(S):
			ProcessHost -> : processhost
		CONSTANTS(S)/GLOBAL(S)
			Handler -> : handler
	__workers.py - 
		FUNCTION(S):
			SCRCPYWorker -> : scrcpyworker
			clientWorker -> : clientworker
			echoWorker -> : echoworker

src/jAGFx/IPC/control:
	__bridge.py - 
		CLASSE(S):
			ControlBridge -> : controlbridge

src/jAGFx/IPC/message:
	__handshake.py - 
		CLASSE(S):
			Handshake -> : handshake
	__heartBeat.py - 
		CLASSE(S):
			Heartbeat -> : heartbeat
	__information.py - 
		CLASSE(S):
			Information -> : information
	__message.py - 
		CLASSE(S):
			Message -> : message
		CONSTANTS(S)/GLOBAL(S)
			G_DEFAULT_MSG_TIMEOUT -> : g_default_msg_timeout
	__terminate.py - 
		CLASSE(S):
			Terminate -> : terminate

src/jAGFx/IPC/relay:
	__client.py - 
		CLASSE(S):
			Client -> : client
		FUNCTION(S):
			_watcher -> : _watcher
			watcher -> : watcher
			beat -> : beat
			own -> : own
			dispatch -> : dispatch
			ownDispatch -> : owndispatch
		CONSTANTS(S)/GLOBAL(S)
			CLIENT_ID -> : client_id
			Handler -> : handler
	__manager.py - 
		FUNCTION(S):
			_watcher -> : _watcher
			watcher -> : watcher
			beat -> : beat
			own -> : own
			dispatch -> : dispatch
			ownDispatch -> : owndispatch
		CONSTANTS(S)/GLOBAL(S)
			CLIENT_ID -> : client_id
			Handler -> : handler
	__proxy.py - 
		CLASSE(S):
			_ProxyMeta -> : _proxymeta
			Proxy -> : proxy
		CONSTANTS(S)/GLOBAL(S)
			QUEUE_SIZE -> : queue_size
			DEFAULT_EXPIRY -> : default_expiry
			ENDSIGNAL -> : endsignal

src/jAGFx/IPC/workerBase:
	__deviceMngr.py - 
		FUNCTION(S):
			dispatch -> : dispatch
			deviceWatcher -> : devicewatcher
	__endpoint.py - 
		CLASSE(S):
			Endpoint -> : endpoint
	__workerbase.py - 
		FUNCTION(S):
			defaultMessageHandler -> : defaultmessagehandler
			handshakeHandler -> : handshakehandler
			handshakeConfirmHandler -> : handshakeconfirmhandler
			clientWorker -> : clientworker

src/jAGFx/logging:
	__log.py - 
	__logging.py - 
		FUNCTION(S):
			_resolveErr -> : _resolveerr
			trace -> : trace
			verbose -> : verbose
			debug -> : debug
			info -> : info
			warning -> : warning
			error -> : error
			critical -> : critical
			fatal -> : fatal
			_exitOnError -> : _exitonerror
		CONSTANTS(S)/GLOBAL(S)
			TRACE -> : trace
			VERBOSE -> : verbose
			EXITONERROR -> : exitonerror
	__utilities.py - 
		FUNCTION(S):
			_getConsoleLogger -> : _getconsolelogger
			_stopCurrentListener -> : _stopcurrentlistener
			_refreshQueueListener -> : _refreshqueuelistener
			setupLogging -> : setuplogging
			addFileHandler -> : addfilehandler
			removeFileHandler -> : removefilehandler
			setNamespaceLevel -> : setnamespacelevel
			suppressedLogger -> : suppressedlogger
			unsuppressedLogger -> : unsuppressedlogger
			stopLogging -> : stoplogging
			managedCall -> : managedcall
		CONSTANTS(S)/GLOBAL(S)
			DEF_FILE_HANDLER -> : def_file_handler
			DEF_FILE_FORMATTER -> : def_file_formatter
			C_LOG_FORMAT -> : c_log_format
			C_LOG_COLORS -> : c_log_colors
			C_SECONDARY_COLORS -> : c_secondary_colors
			G_LOG_QUEUE -> : g_log_queue
			G_LOG_LISTENER -> : g_log_listener
			G_ACTIVE_HANDLERS -> : g_active_handlers
			G_NAMESPACE_LEVELS -> : g_namespace_levels
			G_DEFAULT_LEVEL -> : g_default_level
			EXITONERROR -> : exitonerror
			fmtList -> : fmtlist

src/jAGFx/logging/data:
	__baseSourceInformation.py - 
		CLASSE(S):
			BaseSourceInformation -> : basesourceinformation
	__callerInformation.py - 
		CLASSE(S):
			CallerInformation -> : callerinformation

src/jAGFx/logging/filters:
	__namespaceFilter.py - 
		CLASSE(S):
			NamespaceFilter -> : namespacefilter

src/jAGFx/logging/formatters:
	__defaultFormatter.py - 
		CLASSE(S):
			DefaultFormatter -> : defaultformatter
			FileFormatter -> : fileformatter
		CONSTANTS(S)/GLOBAL(S)
			G_LOG_FORMAT -> : g_log_format
			G_LOG_FORMAT -> : g_log_format
			C_LOG_COLORS -> : c_log_colors
			C_SECONDARY_COLORS -> : c_secondary_colors

src/jAGFx/logging/handlers:
	__dateRotatingFileHandler.py - 
		CLASSE(S):
			DateRotatingFileHandler -> : daterotatingfilehandler
	__dynamicQueueHandler.py - 
		CLASSE(S):
			DynamicQueueHandler -> : dynamicqueuehandler

src/jAGFx/names:
	__helpers.py - 
		FUNCTION(S):
			getRandomName -> : getrandomname
			resetNames -> : resetnames
			name -> : name
	__names.py - 
		CLASSE(S):
			_names -> : _names

src/jAGFx/serializer:
	__serializable.py - 
		CLASSE(S):
			Serializable -> : serializable
	__utilities.py - 
		FUNCTION(S):
			_isSerializableType -> : _isserializabletype
			_decodeEnum -> : _decodeenum
			_decodeSerializeable -> : _decodeserializeable
			_decodeFunction -> : _decodefunction
			_decodeCustomType -> : _decodecustomtype
			jsonDecode -> : jsondecode
			importClass -> : importclass

src/jAGFx/services:
	__asyncProcess.py - 
		CLASSE(S):
			AsyncProcess -> : asyncprocess
		FUNCTION(S):
			processEntry -> : processentry
			_noop -> : _noop
	__asyncService.py - 
		CLASSE(S):
			AsyncService -> : asyncservice
	__subscription.py - 
		CLASSE(S):
			Subscription -> : subscription

src/jAGFx/singleton:
	__singleton.py - 
		CLASSE(S):
			SingletonM -> : singletonm
		FUNCTION(S):
			SingletonF -> : singletonf
			SingletonC -> : singletonc
		CONSTANTS(S)/GLOBAL(S)
			_SINGLETONINSTANCES -> : _singletoninstances
			_INSTANCELOCK -> : _instancelock

src/jAGFx/types:
	__ANSIColors.py - 
		CLASSE(S):
			eAnsiColors -> : eansicolors
	__color.py - 
		CLASSE(S):
			Color -> : color
	__eProxyState.py - 
		CLASSE(S):
			eProxyState -> : eproxystate
	__typeChecks.py - 
		FUNCTION(S):
			isNoOpMethod -> : isnoopmethod
			isUnion -> : isunion
			isAny -> : isany
			isNone -> : isnone
			isListOfT -> : islistoft
			_isStandardType -> : _isstandardtype
			_isGenericType -> : _isgenerictype
			Is -> : is

src/jAGFx/types/interface/communication:
	__IOQueue.py - 
		CLASSE(S):
			iIOQueue -> : iioqueue
	__bridge.py - 
		CLASSE(S):
			iBridge -> : ibridge
	__endpoint.py - 
		CLASSE(S):
			iEndpoint -> : iendpoint
	__processHost.py - 
		CLASSE(S):
			iProcessHost -> : iprocesshost
		CONSTANTS(S)/GLOBAL(S)
			Handler -> : handler

src/jAGFx/types/interface/communication/messages:
	__message.py - 
		CLASSE(S):
			iMessage -> : imessage

src/jAGFx/types/interface/communication/relay:
	__client.py - 
		CLASSE(S):
			iClient -> : iclient
		CONSTANTS(S)/GLOBAL(S)
			CLIENT_ID -> : client_id
			Handler -> : handler
	__proxy.py - 
		CLASSE(S):
			iProxy -> : iproxy

src/jAGFx/types/interface/configuration:
	__applicationConfiguration.py - 
		CLASSE(S):
			iApplicationConfiguration -> : iapplicationconfiguration
	__configuration.py - 
		CLASSE(S):
			iConfiguration -> : iconfiguration

src/jAGFx/types/interface/dependencyInjection:
	__dependency.py - 
		CLASSE(S):
			iDependency -> : idependency
	__dependent.py - 
		CLASSE(S):
			iDependent -> : idependent
	__provider.py - 
		CLASSE(S):
			iProvider -> : iprovider

src/jAGFx/types/interface/logger:
	__sourceInformation.py - 
		CLASSE(S):
			iSourceInformation -> : isourceinformation

src/jAGFx/types/interface/serializer:
	__serializable.py - 
		CLASSE(S):
			iSerializable -> : iserializable

src/jAGFx/types/interface/services:
	__services.py - 
		CLASSE(S):
			iService -> : iservice
	__subscription.py - 
		CLASSE(S):
			iSubscription -> : isubscription

src/jAGFx/workflow:
	__workflow.py - 
		FUNCTION(S):
			_normalize_workflow_name -> : _normalize_workflow_name
			_get_workflow_function -> : _get_workflow_function
			workflowMethod -> : workflowmethod
			_discover_workflows -> : _discover_workflows
			_run_workflow -> : _run_workflow
			_wrap_init -> : _wrap_init
			_prepare_subclass -> : _prepare_subclass
			_install_subclass_hook -> : _install_subclass_hook
			workflow -> : workflow
			workflow -> : workflow
			workflow -> : workflow
		CONSTANTS(S)/GLOBAL(S)
			_T -> : _t
			_SYNC_WF_PREFIX -> : _sync_wf_prefix
			_ASYNC_WF_PREFIX -> : _async_wf_prefix
			_WORKFLOW_METHOD -> : _workflow_method
			_WORKFLOW_METHOD_ASYNC -> : _workflow_method_async
			_WORKFLOW_METADATA -> : _workflow_metadata
			_WORKFLOW_ASYNC -> : _workflow_async
			_WORKFLOW_GUARD -> : _workflow_guard
			_WORKFLOW_INIT_WRAPPED -> : _workflow_init_wrapped
			_WORKFLOW_SUBCLASS_WRAPPED -> : _workflow_subclass_wrapped

src/jAGQt/animations:
	__animationBase.py - 
		CLASSE(S):
			AnimationBase -> : animationbase
		CONSTANTS(S)/GLOBAL(S)
			C_DEFAULT_DURATION_MS -> : c_default_duration_ms
	__pixmapUtils.py - 
		FUNCTION(S):
			assertSetPixmap -> : assertsetpixmap
			toPixmap -> : topixmap
			grabWidget -> : grabwidget
			scaleToTarget -> : scaletotarget
			applyPixmap -> : applypixmap
		CONSTANTS(S)/GLOBAL(S)
			ImageLike -> : imagelike
	__sizeAnimationBase.py - 
		CLASSE(S):
			SizeAnimationBase -> : sizeanimationbase

src/jAGQt/animations/blinds:
	__blindsAnimationBase.py - 
		CLASSE(S):
			BlindsAnimationBase -> : blindsanimationbase
		CONSTANTS(S)/GLOBAL(S)
			C_DEFAULT_STRIPS -> : c_default_strips
	__blindsIn.py - 
		CLASSE(S):
			BlindsIn -> : blindsin
	__blindsOut.py - 
		CLASSE(S):
			BlindsOut -> : blindsout
	__blindsTransition.py - 
		CLASSE(S):
			BlindsTransition -> : blindstransition
	__eBlindsOrientation.py - 
		CLASSE(S):
			eBlindsOrientation -> : eblindsorientation

src/jAGQt/animations/drawer:
	__drawerAnimationBase.py - 
		CLASSE(S):
			DrawerAnimationBase -> : draweranimationbase
	__drawerIn.py - 
		CLASSE(S):
			DrawerIn -> : drawerin
	__drawerOut.py - 
		CLASSE(S):
			DrawerOut -> : drawerout
	__drawerTransition.py - 
		CLASSE(S):
			DrawerTransition -> : drawertransition
	__eDrawerDirection.py - 
		CLASSE(S):
			eDrawerDirection -> : edrawerdirection

src/jAGQt/animations/rubberband:
	__rubberBand.py - 
		CLASSE(S):
			RubberBand -> : rubberband
		FUNCTION(S):
			_elastic01 -> : _elastic01

src/jAGQt/animations/wipe:
	__eWipeMode.py - 
		CLASSE(S):
			eWipeMode -> : ewipemode
	__wipeAnimationBase.py - 
		CLASSE(S):
			WipeAnimationBase -> : wipeanimationbase
		FUNCTION(S):
			_assertSetPixmap -> : _assertsetpixmap
			_toPixmap -> : _topixmap
		CONSTANTS(S)/GLOBAL(S)
			C_BLADE_WIDTH -> : c_blade_width
			C_BLADE_COLOR -> : c_blade_color
			ImageLike -> : imagelike
	__wipeIn.py - 
		CLASSE(S):
			WipeIn -> : wipein
	__wipeOut.py - 
		CLASSE(S):
			WipeOut -> : wipeout
	__wipeTransition.py - 
		CLASSE(S):
			WipeTransition -> : wipetransition

src/jAGQt/options:
	__animationOptions.py - 
		CLASSE(S):
			AnimationOptions -> : animationoptions
		CONSTANTS(S)/GLOBAL(S)
			C_DEFAULT_DURATION_MS -> : c_default_duration_ms
			C_DEFAULT_NAME -> : c_default_name
	__optionsBase.py - 
		CLASSE(S):
			OptionsBase -> : optionsbase
		CONSTANTS(S)/GLOBAL(S)
			C_OPTIONS_SUBDIR -> : c_options_subdir
			C_THEMES_SUBDIR -> : c_themes_subdir
	__sideBarOptions.py - 
		CLASSE(S):
			SideBarOptions -> : sidebaroptions
		CONSTANTS(S)/GLOBAL(S)
			C_DEFAULT_EXPANDED_WIDTH -> : c_default_expanded_width
			C_DEFAULT_COLLAPSED_WIDTH -> : c_default_collapsed_width
			C_DEFAULT_NAME -> : c_default_name
			C_DEFAULT_MENU_ICON_SIZE -> : c_default_menu_icon_size
			C_DEFAULT_MENU_CHILD_ICON_SIZE -> : c_default_menu_child_icon_size
			C_DEFAULT_MENU_FONT_PT -> : c_default_menu_font_pt
			C_DEFAULT_MENU_CHILD_FONT_PT -> : c_default_menu_child_font_pt
			C_DEFAULT_MENU_ITEM_MARGIN -> : c_default_menu_item_margin
			C_DEFAULT_MENU_CHILD_INDENT -> : c_default_menu_child_indent

src/jAGQt/types:
	__eFitMode.py - 
		CLASSE(S):
			eCanvasFitMode -> : ecanvasfitmode

src/jAGQt/types/interface/animations:
	__animation.py - 
		CLASSE(S):
			iAnimation -> : ianimation

src/jAGQt/types/interface/components:
	__componentBase.py - 
		CLASSE(S):
			iComponentBase -> : icomponentbase

src/jAGQt/types/interface/qt:
	__qwindow.py - 
		CLASSE(S):
			iQMainWindow -> : iqmainwindow

src/jAGQt/types/interface/widgets:
	__page.py - 
		CLASSE(S):
			Page -> : page
		CONSTANTS(S)/GLOBAL(S)
			Policy -> : policy

src/jAGQt/types/interface/widgets/commandBar:
	__commandBar.py - 
		CLASSE(S):
			iCommandBar -> : icommandbar
	__commandBarButton.py - 
		CLASSE(S):
			iCommandBarButton -> : icommandbarbutton
	__commandBarGroup.py - 
		CLASSE(S):
			iCommandBarGroup -> : icommandbargroup

src/jAGQt/types/interface/window:
	__mainWindowBase.py - 
		CLASSE(S):
			iMainWindowBase -> : imainwindowbase

src/jAGQt/types/interface/window/windowBase:
	__windowBase.py - 
		CLASSE(S):
			iWindowBase -> : iwindowbase

src/jAGQt/utilities:
	__animation.py - 
		CLASSE(S):
			AnimationError -> : animationerror
		FUNCTION(S):
			ValidateAnimationTarget -> : validateanimationtarget
			ValidateAnimationRange -> : validateanimationrange
			CreatePropertyAnimation -> : createpropertyanimation
			AnimateProperty -> : animateproperty
	__layout.py - 
		FUNCTION(S):
			newLayout -> : newlayout
			newLayout -> : newlayout
			newLayout -> : newlayout
			contentMargins -> : contentmargins
			_findLayoutParent -> : _findlayoutparent
			_replaceNestedLayout -> : _replacenestedlayout
			replaceLayout -> : replacelayout
	__pushButton.py - 
		CLASSE(S):
			_pushButton -> : _pushbutton
		FUNCTION(S):
			createButton -> : createbutton

src/jAGQt/widgets/canvas:
	__canvas.py - 
		CLASSE(S):
			Canvas -> : canvas
	__canvasBase.py - 
		CLASSE(S):
			CanvasBase -> : canvasbase
		CONSTANTS(S)/GLOBAL(S)
			BACKGROUND_COLOR -> : background_color
	__glCanvas.py - 
		CLASSE(S):
			GLCanvas -> : glcanvas

src/jAGQt/widgets/commandBar:
	__base.py - 
		CLASSE(S):
			_commandBarBase -> : _commandbarbase
		CONSTANTS(S)/GLOBAL(S)
			QtPolicy -> : qtpolicy
	__commandBar.py - 
		CLASSE(S):
			CommandBar -> : commandbar
		CONSTANTS(S)/GLOBAL(S)
			QtPolicy -> : qtpolicy
	__commandBarGroup.py - 
		CLASSE(S):
			CommandBarGroup -> : commandbargroup

src/jAGQt/widgets/commandBar/commandBarButton:
	__commandBarButton.py - 
		CLASSE(S):
			CommandBarButton -> : commandbarbutton

src/jAGQt/widgets/components:
	__componentBase.py - 
		CLASSE(S):
			ComponentBase -> : componentbase
	__objectName.py - 
		CLASSE(S):
			ObjectName -> : objectname
		CONSTANTS(S)/GLOBAL(S)
			QSPolicy -> : qspolicy
			StyleBackground -> : stylebackground

src/jAGQt/widgets/header:
	__header.py - 
		CLASSE(S):
			Header -> : header
		CONSTANTS(S)/GLOBAL(S)
			QBoxDirection -> : qboxdirection
			QPolicy -> : qpolicy
	__iconPosition.py - 
		CLASSE(S):
			IconPosition -> : iconposition

src/jAGQt/widgets/icon:
	__icon.py - 
		CLASSE(S):
			Icon -> : icon
	__stateFullIcon.py - 
		CLASSE(S):
			StatefullIcon -> : statefullicon
		CONSTANTS(S)/GLOBAL(S)
			C_DEFAULT_WIPE_MS -> : c_default_wipe_ms

src/jAGQt/widgets/page:
	__page.py - 
		CLASSE(S):
			Page -> : page

src/jAGQt/widgets/sideBar:
	__eSideBarState.py - 
		CLASSE(S):
			eSideBarState -> : esidebarstate
	__sideBar.py - 
		CLASSE(S):
			SideBar -> : sidebar
		CONSTANTS(S)/GLOBAL(S)
			C_EXPANDED_WIDTH -> : c_expanded_width
			C_COLLAPSED_WIDTH -> : c_collapsed_width
			C_STATE_ANIM_MS -> : c_state_anim_ms
			C_WIDTH_TOLERANCE -> : c_width_tolerance
			QSPolicy -> : qspolicy

src/jAGQt/widgets/sideBar/components:
	__sideBarHeader.py - 
		CLASSE(S):
			SideBarHeader -> : sidebarheader
		CONSTANTS(S)/GLOBAL(S)
			C_ICON_SIZE -> : c_icon_size
			C_COLLAPSED_WIDTH -> : c_collapsed_width
			QSPolicy -> : qspolicy
	__sideBarItem.py - 
		CLASSE(S):
			SideBarItem -> : sidebaritem
		CONSTANTS(S)/GLOBAL(S)
			QSPolicy -> : qspolicy
			StyleBackground -> : stylebackground

src/jAGQt/widgets/sideBar/menu:
	__eSideBarMenuRole.py - 
		CLASSE(S):
			eSideBarMenuRole -> : esidebarmenurole
	__sideBarMenu.py - 
		CLASSE(S):
			SideBarMenu -> : sidebarmenu
		CONSTANTS(S)/GLOBAL(S)
			QSPolicy -> : qspolicy
			StyleBackground -> : stylebackground
	__sideBarMenuItem.py - 
		CLASSE(S):
			SideBarMenuItem -> : sidebarmenuitem
		CONSTANTS(S)/GLOBAL(S)
			C_ROOT_ICON_SIZE -> : c_root_icon_size
			C_CHILD_ICON_SIZE -> : c_child_icon_size
			C_ROOT_FONT_PT -> : c_root_font_pt
			C_CHILD_FONT_PT -> : c_child_font_pt
			C_ITEM_MARGIN -> : c_item_margin
			C_CHILD_INDENT -> : c_child_indent
			C_COLLAPSED_WIDTH -> : c_collapsed_width
			C_DEFAULT_ICON -> : c_default_icon
			QSPolicy -> : qspolicy

src/jAGQt/widgets/text:
	__description.py - 
		CLASSE(S):
			Description -> : description
		CONSTANTS(S)/GLOBAL(S)
			QPolicy -> : qpolicy
	__text.py - 
		CLASSE(S):
			Text -> : text
		CONSTANTS(S)/GLOBAL(S)
			C_MIN_ELIDE_WIDTH -> : c_min_elide_width
			EMode -> : emode
			QPolicy -> : qpolicy
	__title.py - 
		CLASSE(S):
			Title -> : title
		CONSTANTS(S)/GLOBAL(S)
			QPolicy -> : qpolicy

src/jAGQt/window:
	__mainWindowBase.py - 
		CLASSE(S):
			MainWindowBase -> : mainwindowbase

src/jAGQt/window/windowBase:
	__windowBase.py - 
		CLASSE(S):
			WindowBase -> : windowbase

src/TEST/smoke/ipc:
	processHost.py - 
		CLASSE(S):
			_ProbeHost -> : _probehost
		FUNCTION(S):
			_check -> : _check
			_hop -> : _hop
			_wait -> : _wait
			_checkNoLoop -> : _checknoloop
			_program -> : _program
			_run -> : _run
			program -> : program
		CONSTANTS(S)/GLOBAL(S)
			_FLOW -> : _flow
			_FAILED -> : _failed

src/utilities:
	__asyncio.py - 
		FUNCTION(S):
			getRunningLoop -> : getrunningloop
			getEventLoop -> : geteventloop
			_getCoroutine -> : _getcoroutine
			logTaskException -> : logtaskexception
			createTask -> : createtask
	__cacheClean.py - 
		FUNCTION(S):
			PyCacheClean -> : pycacheclean
		CONSTANTS(S)/GLOBAL(S)
			CLEARNER_TARGET -> : clearner_target
	__frame.py - 
		FUNCTION(S):
			getCallersFrame -> : getcallersframe
			FormatFrame -> : formatframe
			getFrameInfo -> : getframeinfo
			getCallableFromFrame -> : getcallablefromframe
			formatTrace -> : formattrace
		CONSTANTS(S)/GLOBAL(S)
			IGNORE_MODULES -> : ignore_modules
	__helpers.py - 
		FUNCTION(S):
			StripAnsi -> : stripansi
		CONSTANTS(S)/GLOBAL(S)
			ANSI_RE -> : ansi_re
			THIRD_PARTY_LOG_LEVEL -> : third_party_log_level
			THIRD_PARTY_LOGGERS -> : third_party_loggers
	__module.py - 
		CLASSE(S):
			launchModule -> : launchmodule
	__sysArguments.py - 
		FUNCTION(S):
			RebuildArguments -> : rebuildarguments
			ProcessArguments -> : processarguments
	__time.py - 
		FUNCTION(S):
			fromNanoSeconds -> : fromnanoseconds

src/utilities/asyncADB:
	__asyncADB.py - 
		FUNCTION(S):
			ADBDevice -> : adbdevice
			ADBDevices -> : adbdevices
			ADBShell -> : adbshell
			Devices -> : devices
			SCRCPYDevices -> : scrcpydevices

src/utilities/io:
	__io.py - 
		FUNCTION(S):
			getAssetPath -> : getassetpath
			getStylePath -> : getstylepath
			getFontPath -> : getfontpath
			getICONPath -> : geticonpath
			getConfigPath -> : getconfigpath
			getStyleSheet -> : getstylesheet
			LoadCFG -> : loadcfg
			SaveCFG -> : savecfg
		CONSTANTS(S)/GLOBAL(S)
			ASSETSDIR -> : assetsdir
			CONFIGDIR -> : configdir
			FONTDIR -> : fontdir
			STYLEDIR -> : styledir
			ICONDIR -> : icondir

```

---

## Change Summary

```text
1e85cad:
	Implement code changes to enhance functionality and improve performance
		.docs/inventory.md

0bc08c1:
	Refactor IPC and communication relay structure
		src/eNuts/services/proxies/deviceManager/__deviceDiscovery.py
		src/eNuts/services/proxies/deviceManager/__deviceManager.py
		src/eNuts/services/proxies/streamer/__streamManager.py
		src/eNuts/services/proxies/streamer/__streamer.py
		src/eNuts/types/interface/application/__ENUTSServices.py
		src/eNuts/types/interface/services/__deviceManager.py
		src/eNuts/types/interface/services/__streamer.py
		src/fluxCore/emitters/__SCRCPYEmitter.py
		src/fluxCore/packets/__tensorPacket.py
		src/jAGFx/IPC/__processHost.py
		src/jAGFx/IPC/relay/__client.py
		src/jAGFx/IPC/proxy/__manager.py -> src/jAGFx/IPC/relay/__manager.py
		src/jAGFx/IPC/proxy/__proxy.py -> src/jAGFx/IPC/relay/__proxy.py
		src/jAGFx/services/__asyncProcess.py
		src/jAGFx/services/__asyncService.py
		src/jAGFx/types/interface/communication/__processHost.py
		src/jAGFx/types/interface/communication/relay/__client.py
		src/jAGFx/types/interface/communication/proxy/__proxy.py -> src/jAGFx/types/interface/communication/relay/__proxy.py
		src/jAGFx/workflow/__workflow.py

867c111:
	fix(logging): make QueueListener shutdown idempotent
		.docs/inventory.md
		src/jAGFx/logging/__utilities.py
		src/jAGFx/services/__asyncProcess.py

42551f3:
	fix(AsyncService): replace asyncRaiseEvent calls with raiseEvent for consistency
		src/jAGFx/services/__asyncService.py

9715ee6:
	fix(SCRCPYEmitter): update superclass initialization to use direct calls
		src/fluxCore/emitters/__SCRCPYEmitter.py

9709db7:
	fix(streamer): update import path for iSCRCPYConfig to correct module
		src/eNuts/types/interface/services/__streamer.py

f719f44:
	feat(scrcpy): implement iSCRCPYConfig interface and update SCRCPYEmitter initialization
		src/eNuts/UI/pages/__kgRecorder.py
		src/eNuts/services/proxies/streamer/__streamManager.py
		src/eNuts/services/proxies/streamer/__streamer.py
		src/eNuts/types/interface/services/__streamer.py
		src/fluxCore/configurations/scrcpy/__SCRCPYConfig.py
		src/fluxCore/emitters/__SCRCPYEmitter.py
		src/fluxCore/globals/scrcpy.py
		src/fluxCore/types/interface/configuration/scrcpy/__SCRCPYConfig.py
		src/jAGFx/IPC/__processHost.py
		src/jAGFx/services/__asyncService.py

76193d2:
	Merge branch 'development' of https://github.com/IAmJAG/eNuts into development

4f4cc1f:
	feat(streamer): add error handling for uninitialized device stream and improve SCRCPYEmitter initialization refactor(asyncADB): introduce ADBDevice function for device retrieval chore: remove unused Client class and related IPC client files
		src/eNuts/services/clients/streamer/__streamManager.py
		src/fluxCore/emitters/__SCRCPYEmitter.py
		src/jAGFx/IPC/client/__manager.py
		src/jAGFx/IPC/client/__client.py -> src/jAGFx/IPC/client/__proxy.py
		src/utilities/asyncADB/__asyncADB.py

5e72389:
	refactor(IPC): rename Client to Proxy
		.docs/eNuts/services/clients/deviceManager/deviceManager.md -> .docs/eNuts/services/proxies/deviceManager/deviceManager.md
		.docs/eNuts/services/clients/deviceManager/implementation.md -> .docs/eNuts/services/proxies/deviceManager/implementation.md
		.docs/eNuts/services/clients/deviceManager/requirement.md -> .docs/eNuts/services/proxies/deviceManager/requirement.md
		.docs/eNuts/services/clients/streamer/implementation.md -> .docs/eNuts/services/proxies/streamer/implementation.md
		.docs/eNuts/services/clients/streamer/requirement.md -> .docs/eNuts/services/proxies/streamer/requirement.md
		.docs/eNuts/services/clients/streamer/streamer.md -> .docs/eNuts/services/proxies/streamer/streamer.md
		.docs/inventory.md
		.docs/jAGFx/IPC/client/requirement.md
		.docs/jAGFx/IPC/message/handshake.md
		.docs/jAGFx/IPC/message/heartBeat.md
		.docs/jAGFx/IPC/processHost.md
		.docs/jAGFx/IPC/client/implementation.md -> .docs/jAGFx/IPC/proxy/implementation.md
		.docs/jAGFx/IPC/client/manager.md -> .docs/jAGFx/IPC/proxy/manager.md
		.docs/jAGFx/IPC/client/client.md -> .docs/jAGFx/IPC/proxy/proxy.md
		.docs/jAGFx/IPC/proxy/requirement.md
		src/eNuts/UI/pages/__kgRecorder.py
		src/eNuts/application/__ENUTSServices.py
		src/eNuts/application/__shell.py
		src/eNuts/services/clients/deviceManager/__deviceDiscovery.py -> src/eNuts/services/proxies/deviceManager/__deviceDiscovery.py
		src/eNuts/services/clients/deviceManager/__deviceManager.py -> src/eNuts/services/proxies/deviceManager/__deviceManager.py
		src/eNuts/services/clients/deviceManager/messages/__deviceDiscoveryEnded.py -> src/eNuts/services/proxies/deviceManager/messages/__deviceDiscoveryEnded.py
		src/eNuts/services/clients/deviceManager/messages/__deviceDiscoveryStarted.py -> src/eNuts/services/proxies/deviceManager/messages/__deviceDiscoveryStarted.py
		src/eNuts/services/clients/deviceManager/messages/__deviceListInitialized.py -> src/eNuts/services/proxies/deviceManager/messages/__deviceListInitialized.py
		src/eNuts/services/clients/deviceManager/messages/__deviceMessage.py -> src/eNuts/services/proxies/deviceManager/messages/__deviceMessage.py
		src/eNuts/services/clients/streamer/__streamManager.py -> src/eNuts/services/proxies/streamer/__streamManager.py
		src/eNuts/services/clients/streamer/__streamer.py -> src/eNuts/services/proxies/streamer/__streamer.py
		src/eNuts/services/clients/streamer/messages/__startDeviceStream.py -> src/eNuts/services/proxies/streamer/messages/__startDeviceStream.py
		src/eNuts/types/interface/application/__ENUTSServices.py
		src/eNuts/types/interface/services/__deviceManager.py
		src/eNuts/types/interface/services/__streamer.py
		src/jAGFx/IPC/__exceptions.py
		src/jAGFx/IPC/__processHost.py
		src/jAGFx/IPC/client/__manager.py -> src/jAGFx/IPC/proxy/__manager.py
		src/jAGFx/IPC/client/__client.py -> src/jAGFx/IPC/proxy/__proxy.py
		src/jAGFx/types/__eClientState.py -> src/jAGFx/types/__eProxyState.py
		src/jAGFx/types/interface/communication/__processHost.py
		src/jAGFx/types/interface/communication/client/__client.py -> src/jAGFx/types/interface/communication/proxy/__proxy.py

```