# eNuts Asset & Directory Inventory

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
├── .scripts/
│   └── updateInventory.py
├── .test/
│   ├── README.md
│   └── fixtures/
│       ├── __init__.py
│       ├── ipc/
│       │   ├── __init__.py
│       │   └── payloads.py
│       └── policy/
│           ├── __init__.py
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
│   │   └── __init__.py
│   ├── __monkeyPatch.py
│   ├── eNuts/
│   │   ├── UI/
│   │   │   ├── navigation/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── __navigation.py
│   │   │   │   ├── __pageKeys.py
│   │   │   │   └── __sideBarMenuBuilder.py
│   │   │   ├── pages/
│   │   │   │   ├── __annotator.py
│   │   │   │   ├── __init__.py
│   │   │   │   ├── __kgRecorder.py
│   │   │   │   └── __playbackBase.py
│   │   │   ├── widgets/
│   │   │   │   ├── __init__.py
│   │   │   │   └── spinners/
│   │   │   │       ├── __evolvingNeuralBrain.py
│   │   │   │       ├── __evolvingNeuralOrb.py
│   │   │   │       ├── __init__.py
│   │   │   │       └── __revolvingNeuralOrb.py
│   │   │   └── windows/
│   │   │       ├── __init__.py
│   │   │       └── __mainWindow.py
│   │   ├── application/
│   │   │   ├── __ENUTSServices.py
│   │   │   ├── __applicationInformation.py
│   │   │   ├── __eNutsApplications.py
│   │   │   ├── __init__.py
│   │   │   ├── __shell.py
│   │   │   ├── theme/
│   │   │   │   ├── __init__.py
│   │   │   │   └── __theme.py
│   │   │   └── workspace/
│   │   │       ├── __init__.py
│   │   │       └── __workSpace.py
│   │   ├── apps/
│   │   │   ├── main.py
│   │   │   └── mainX.py
│   │   ├── configuration/
│   │   │   ├── __eNutsConfiguration.py
│   │   │   ├── __information.py
│   │   │   └── __init__.py
│   │   ├── services/
│   │   │   ├── relays/
│   │   │   │   ├── deviceDiscovery/
│   │   │   │   │   ├── __deviceDiscovery.py
│   │   │   │   │   ├── __deviceManager.py
│   │   │   │   │   └── __init__.py
│   │   │   │   ├── relayTemplate/
│   │   │   │   │   ├── __clienTemplate.py
│   │   │   │   │   ├── __init__.py
│   │   │   │   │   └── __proxyTemplate.py
│   │   │   │   ├── streamer/
│   │   │   │   │   ├── __exceptions.py
│   │   │   │   │   ├── __init__.py
│   │   │   │   │   ├── __scrcpyUtils.py
│   │   │   │   │   ├── __streamer.py
│   │   │   │   │   └── __streamerProxy.py
│   │   │   │   └── tensorService/
│   │   │   │       ├── __init__.py
│   │   │   │       ├── __tensorClient.py
│   │   │   │       └── __tensorProxy.py
│   │   │   └── serviceMessasges/
│   │   │       ├── deviceDiscovery/
│   │   │       │   ├── __deviceDiscoveryStarted.py
│   │   │       │   ├── __deviceDiscoveryStopped.py
│   │   │       │   ├── __deviceListInitialized.py
│   │   │       │   ├── __deviceMessage.py
│   │   │       │   └── __init__.py
│   │   │       ├── streamer/
│   │   │       │   ├── __deviceStreamInitialized.py
│   │   │       │   ├── __deviceStreamStarted.py
│   │   │       │   ├── __deviceStreamStopped.py
│   │   │       │   └── __init__.py
│   │   │       └── tensor/
│   │   │           ├── __finishedDecoding.py
│   │   │           └── __init__.py
│   │   └── types/
│   │       └── interface/
│   │           ├── UI/
│   │           │   └── windows/
│   │           │       ├── __init__.py
│   │           │       └── __mainWindow.py
│   │           ├── application/
│   │           │   ├── __ENUTSServices.py
│   │           │   ├── __applicationInformation.py
│   │           │   ├── __init__.py
│   │           │   └── __shell.py
│   │           ├── configuration/
│   │           │   ├── __eNutsConfiguration.py
│   │           │   └── __init__.py
│   │           └── services/
│   │               ├── __deviceManager.py
│   │               ├── __init__.py
│   │               ├── __streamer.py
│   │               └── __tensorProxy.py
│   ├── fluxCore/
│   │   ├── action/
│   │   │   ├── __action.py
│   │   │   ├── __init__.py
│   │   │   └── android/
│   │   │       ├── __androidAction.py
│   │   │       ├── __const.py
│   │   │       ├── __init__.py
│   │   │       ├── enums/
│   │   │       │   ├── __eCommands.py
│   │   │       │   ├── __eKeyCode.py
│   │   │       │   ├── __eKeyState.py
│   │   │       │   ├── __eMetaState.py
│   │   │       │   ├── __ePanelCommand.py
│   │   │       │   ├── __ePowerMode.py
│   │   │       │   └── __init__.py
│   │   │       ├── gesture/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── __tap.py
│   │   │       │   └── __touch.py
│   │   │       └── injectKey/
│   │   │           ├── __init__.py
│   │   │           ├── __injectKey.py
│   │   │           ├── __injectKeyBase.py
│   │   │           ├── __injectKeyPress.py
│   │   │           └── __injectKeyRelease.py
│   │   ├── configurations/
│   │   │   ├── __init__.py
│   │   │   ├── frameRing/
│   │   │   │   ├── __decodeCapacity.py
│   │   │   │   ├── __frameRing.py
│   │   │   │   └── __init__.py
│   │   │   └── scrcpy/
│   │   │       ├── __SCRCPYConfig.py
│   │   │       └── __init__.py
│   │   ├── device/
│   │   │   ├── __device.py
│   │   │   ├── __init__.py
│   │   │   └── __scrcpy.py
│   │   ├── devices/
│   │   ├── emitters/
│   │   │   ├── __SCRCPYEmitter.py
│   │   │   └── __init__.py
│   │   ├── geometry/
│   │   │   ├── __circle.py
│   │   │   ├── __init__.py
│   │   │   ├── __point.py
│   │   │   └── __rectangle.py
│   │   ├── globals/
│   │   │   └── scrcpy.py
│   │   ├── packets/
│   │   │   ├── __AVConversion.py
│   │   │   ├── __imagePacket.py
│   │   │   ├── __init__.py
│   │   │   └── __packet.py
│   │   ├── policy/
│   │   │   ├── __DCPolicy.py
│   │   │   ├── __dcPolicyCore.py
│   │   │   ├── __init__.py
│   │   │   ├── __policyOption.py
│   │   │   ├── __utilities.py
│   │   │   └── vocabulary/
│   │   │       ├── __init__.py
│   │   │       ├── __intent.py
│   │   │       ├── __vocabulary.py
│   │   │       └── __vocabularyItem.py
│   │   ├── sockets/
│   │   │   ├── __controlSocket.py
│   │   │   ├── __init__.py
│   │   │   ├── __socket.py
│   │   │   └── __videoSocket.py
│   │   ├── stream/
│   │   │   ├── __deviceStream.py
│   │   │   ├── __frameDecoder.py
│   │   │   ├── __init__.py
│   │   │   ├── __ipcDeviceStream.py
│   │   │   ├── __presenter.py
│   │   │   ├── __streamDevice.py
│   │   │   ├── __streamHelpers.py
│   │   │   ├── frameBuffer/
│   │   │   │   ├── __bufferSlot.py
│   │   │   │   ├── __frameBuffer.py
│   │   │   │   ├── __frameBufferConfiguration.py
│   │   │   │   └── __init__.py
│   │   │   └── frameRing/
│   │   │       ├── __frameRing.py
│   │   │       └── slot/
│   │   │           ├── __init__.py
│   │   │           └── __ringSlot.py
│   │   ├── types/
│   │   │   ├── __eDecodeFormat.py
│   │   │   ├── __eSlotFlag.py
│   │   │   ├── __eTimeDeltaFormat.py
│   │   │   ├── __init__.py
│   │   │   └── interface/
│   │   │       ├── action/
│   │   │       │   ├── __actionMetadata.py
│   │   │       │   ├── __androidAction.py
│   │   │       │   └── __init__.py
│   │   │       ├── configuration/
│   │   │       │   └── scrcpy/
│   │   │       │       ├── __SCRCPYConfig.py
│   │   │       │       └── __init__.py
│   │   │       ├── device/
│   │   │       │   ├── __device.py
│   │   │       │   ├── __init__.py
│   │   │       │   └── __scrcpy.py
│   │   │       ├── devices/
│   │   │       ├── emitters/
│   │   │       │   ├── __SCRCPYEmitter.py
│   │   │       │   ├── __emitter.py
│   │   │       │   └── __init__.py
│   │   │       ├── geometry/
│   │   │       │   ├── __geoBase.py
│   │   │       │   ├── __init__.py
│   │   │       │   └── __point.py
│   │   │       ├── packets/
│   │   │       │   ├── __imagePacket.py
│   │   │       │   ├── __init__.py
│   │   │       │   └── __packet.py
│   │   │       ├── policy/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── __policy.py
│   │   │       │   └── vocabulary/
│   │   │       │       ├── __init__.py
│   │   │       │       ├── __vocabulary.py
│   │   │       │       └── __vocabularyItem.py
│   │   │       ├── sockets/
│   │   │       │   ├── __controlSocket.py
│   │   │       │   ├── __init__.py
│   │   │       │   ├── __socket.py
│   │   │       │   └── __videoSocket.py
│   │   │       └── stream/
│   │   │           ├── __frameConsumer.py
│   │   │           ├── __frameView.py
│   │   │           ├── frameBuffer/
│   │   │           │   ├── __bufferSlot.py
│   │   │           │   ├── __frameBuffer.py
│   │   │           │   └── __init__.py
│   │   │           └── frameRing/
│   │   │               ├── __frameRing.py
│   │   │               ├── __init__.py
│   │   │               └── slot/
│   │   │                   ├── __init__.py
│   │   │                   └── __ringSlot.py
│   │   └── utilities/
│   │       ├── __adbutils.py
│   │       ├── __frame.py
│   │       ├── __init__.py
│   │       ├── __socket.py
│   │       ├── __torch.py
│   │       └── scrcpy/
│   │           ├── __init__.py
│   │           └── __scrcpy.py
│   ├── jAGFx/
│   │   ├── IPC/
│   │   │   ├── __exceptions.py
│   │   │   ├── __helper.py
│   │   │   ├── __init__.py
│   │   │   ├── __relayManager.py
│   │   │   ├── cache/
│   │   │   │   ├── __cacheManagerBase.py
│   │   │   │   ├── __cacheSlotBase.py
│   │   │   │   ├── __init__.py
│   │   │   │   ├── cacheBytes/
│   │   │   │   │   ├── __bytesCacheManager.py
│   │   │   │   │   ├── __bytesCacheSlot.py
│   │   │   │   │   └── __init__.py
│   │   │   │   ├── cacheNDArray/
│   │   │   │   │   ├── __NDArrayCacheManager.py
│   │   │   │   │   ├── __NDArrayCacheSlot.py
│   │   │   │   │   └── __init__.py
│   │   │   │   └── messages/
│   │   │   │       ├── __init__.py
│   │   │   │       ├── __slotStateChanged.py
│   │   │   │       └── __slotTransport.py
│   │   │   ├── message/
│   │   │   │   ├── __error.py
│   │   │   │   ├── __handshake.py
│   │   │   │   ├── __heartBeat.py
│   │   │   │   ├── __init__.py
│   │   │   │   ├── __initialized.py
│   │   │   │   ├── __message.py
│   │   │   │   ├── __receiverStarted.py
│   │   │   │   ├── __receiverStopped.py
│   │   │   │   ├── __started.py
│   │   │   │   ├── __stopped.py
│   │   │   │   └── __terminate.py
│   │   │   └── relay/
│   │   │       ├── __client.py
│   │   │       ├── __init__.py
│   │   │       ├── __messageHandlers.py
│   │   │       ├── __proxy.py
│   │   │       └── __relay.py
│   │   ├── collections/
│   │   │   ├── __init__.py
│   │   │   ├── __tsDictionary.py
│   │   │   └── __tsList.py
│   │   ├── configuration/
│   │   │   ├── __applicationConfig.py
│   │   │   ├── __configuration.py
│   │   │   └── __init__.py
│   │   ├── dependencyInjection/
│   │   │   ├── Providers/
│   │   │   │   ├── __init__.py
│   │   │   │   └── __provider.py
│   │   │   ├── __init__.py
│   │   │   ├── abstracts/
│   │   │   │   ├── __dependent.py
│   │   │   │   └── __init__.py
│   │   │   └── lifecycle/
│   │   │       ├── __factory.py
│   │   │       ├── __init__.py
│   │   │       ├── __lifecyclebase.py
│   │   │       ├── __singleton.py
│   │   │       └── __transient.py
│   │   ├── globals/
│   │   │   ├── ipc.py
│   │   │   ├── message.py
│   │   │   ├── others.py
│   │   │   ├── serializer.py
│   │   │   └── services.py
│   │   ├── logging/
│   │   │   ├── __init__.py
│   │   │   ├── __log.py
│   │   │   ├── __logging.py
│   │   │   ├── __utilities.py
│   │   │   ├── data/
│   │   │   │   ├── __baseSourceInformation.py
│   │   │   │   ├── __callerInformation.py
│   │   │   │   └── __init__.py
│   │   │   ├── filters/
│   │   │   │   ├── __init__.py
│   │   │   │   └── __namespaceFilter.py
│   │   │   ├── formatters/
│   │   │   │   ├── __defaultFormatter.py
│   │   │   │   └── __init__.py
│   │   │   └── handlers/
│   │   │       ├── __dateRotatingFileHandler.py
│   │   │       ├── __dynamicQueueHandler.py
│   │   │       └── __init__.py
│   │   ├── names/
│   │   │   ├── __helpers.py
│   │   │   ├── __init__.py
│   │   │   └── __names.py
│   │   ├── serializer/
│   │   │   ├── __init__.py
│   │   │   ├── __serializable.py
│   │   │   └── __utilities.py
│   │   ├── services/
│   │   │   ├── __asyncProcess.py
│   │   │   ├── __asyncService.py
│   │   │   ├── __init__.py
│   │   │   └── __subscription.py
│   │   ├── singleton/
│   │   │   ├── __init__.py
│   │   │   └── __singleton.py
│   │   ├── types/
│   │   │   ├── __ANSIColors.py
│   │   │   ├── __color.py
│   │   │   ├── __eProxyState.py
│   │   │   ├── __init__.py
│   │   │   ├── __sharedMemoryState.py
│   │   │   ├── __typeChecks.py
│   │   │   └── interface/
│   │   │       ├── communication/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── __relayManager.py
│   │   │       │   ├── buffer/
│   │   │       │   │   ├── __init__.py
│   │   │       │   │   ├── __sharedMemoryManager.py
│   │   │       │   │   └── __sharedMemorySlot.py
│   │   │       │   ├── messages/
│   │   │       │   │   ├── __init__.py
│   │   │       │   │   └── __message.py
│   │   │       │   └── relay/
│   │   │       │       ├── __client.py
│   │   │       │       ├── __init__.py
│   │   │       │       ├── __proxy.py
│   │   │       │       └── __relay.py
│   │   │       ├── configuration/
│   │   │       │   ├── __applicationConfiguration.py
│   │   │       │   ├── __configuration.py
│   │   │       │   └── __init__.py
│   │   │       ├── dependencyInjection/
│   │   │       │   ├── __dependency.py
│   │   │       │   ├── __dependent.py
│   │   │       │   ├── __init__.py
│   │   │       │   └── __provider.py
│   │   │       ├── logger/
│   │   │       │   ├── __init__.py
│   │   │       │   └── __sourceInformation.py
│   │   │       ├── serializer/
│   │   │       │   ├── __init__.py
│   │   │       │   └── __serializable.py
│   │   │       └── services/
│   │   │           ├── __init__.py
│   │   │           ├── __services.py
│   │   │           └── __subscription.py
│   │   └── workflow/
│   │       ├── __init__.py
│   │       └── __workflow.py
│   ├── jAGQt/
│   │   ├── animations/
│   │   │   ├── __animationBase.py
│   │   │   ├── __init__.py
│   │   │   ├── __pixmapUtils.py
│   │   │   ├── __sizeAnimationBase.py
│   │   │   ├── blinds/
│   │   │   │   ├── __blindsAnimationBase.py
│   │   │   │   ├── __blindsIn.py
│   │   │   │   ├── __blindsOut.py
│   │   │   │   ├── __blindsTransition.py
│   │   │   │   ├── __eBlindsOrientation.py
│   │   │   │   └── __init__.py
│   │   │   ├── drawer/
│   │   │   │   ├── __drawerAnimationBase.py
│   │   │   │   ├── __drawerIn.py
│   │   │   │   ├── __drawerOut.py
│   │   │   │   ├── __drawerTransition.py
│   │   │   │   ├── __eDrawerDirection.py
│   │   │   │   └── __init__.py
│   │   │   ├── rubberband/
│   │   │   │   ├── __init__.py
│   │   │   │   └── __rubberBand.py
│   │   │   └── wipe/
│   │   │       ├── __eWipeMode.py
│   │   │       ├── __init__.py
│   │   │       ├── __wipeAnimationBase.py
│   │   │       ├── __wipeIn.py
│   │   │       ├── __wipeOut.py
│   │   │       └── __wipeTransition.py
│   │   ├── options/
│   │   │   ├── __animationOptions.py
│   │   │   ├── __init__.py
│   │   │   ├── __optionsBase.py
│   │   │   └── __sideBarOptions.py
│   │   ├── types/
│   │   │   ├── __eFitMode.py
│   │   │   ├── __init__.py
│   │   │   └── interface/
│   │   │       ├── animations/
│   │   │       │   ├── __animation.py
│   │   │       │   └── __init__.py
│   │   │       ├── components/
│   │   │       │   ├── __componentBase.py
│   │   │       │   └── __init__.py
│   │   │       ├── qt/
│   │   │       │   ├── __init__.py
│   │   │       │   └── __qwindow.py
│   │   │       ├── widgets/
│   │   │       │   ├── __page.py
│   │   │       │   └── commandBar/
│   │   │       │       ├── __commandBar.py
│   │   │       │       ├── __commandBarButton.py
│   │   │       │       ├── __commandBarGroup.py
│   │   │       │       └── __init__.py
│   │   │       └── window/
│   │   │           ├── __init__.py
│   │   │           ├── __mainWindowBase.py
│   │   │           └── windowBase/
│   │   │               ├── __init__.py
│   │   │               └── __windowBase.py
│   │   ├── utilities/
│   │   │   ├── __animation.py
│   │   │   ├── __init__.py
│   │   │   ├── __layout.py
│   │   │   └── __pushButton.py
│   │   ├── widgets/
│   │   │   ├── __init__.py
│   │   │   ├── canvas/
│   │   │   │   ├── __canvas.py
│   │   │   │   ├── __canvasBase.py
│   │   │   │   ├── __glCanvas.py
│   │   │   │   └── __init__.py
│   │   │   ├── commandBar/
│   │   │   │   ├── __base.py
│   │   │   │   ├── __commandBar.py
│   │   │   │   ├── __commandBarGroup.py
│   │   │   │   ├── __init__.py
│   │   │   │   └── commandBarButton/
│   │   │   │       ├── __commandBarButton.py
│   │   │   │       └── __init__.py
│   │   │   ├── components/
│   │   │   │   ├── __componentBase.py
│   │   │   │   ├── __init__.py
│   │   │   │   └── __objectName.py
│   │   │   ├── header/
│   │   │   │   ├── __header.py
│   │   │   │   ├── __iconPosition.py
│   │   │   │   └── __init__.py
│   │   │   ├── icon/
│   │   │   │   ├── __icon.py
│   │   │   │   ├── __init__.py
│   │   │   │   └── __stateFullIcon.py
│   │   │   ├── page/
│   │   │   │   ├── __init__.py
│   │   │   │   └── __page.py
│   │   │   ├── sideBar/
│   │   │   │   ├── __eSideBarState.py
│   │   │   │   ├── __init__.py
│   │   │   │   ├── __sideBar.py
│   │   │   │   ├── components/
│   │   │   │   │   ├── __init__.py
│   │   │   │   │   ├── __sideBarHeader.py
│   │   │   │   │   └── __sideBarItem.py
│   │   │   │   └── menu/
│   │   │   │       ├── __eSideBarMenuRole.py
│   │   │   │       ├── __init__.py
│   │   │   │       ├── __sideBarMenu.py
│   │   │   │       └── __sideBarMenuItem.py
│   │   │   └── text/
│   │   │       ├── __description.py
│   │   │       ├── __init__.py
│   │   │       ├── __text.py
│   │   │       └── __title.py
│   │   └── window/
│   │       ├── __init__.py
│   │       ├── __mainWindowBase.py
│   │       └── windowBase/
│   │           ├── __init__.py
│   │           └── __windowBase.py
│   ├── main.py
│   ├── poc.py
│   └── utilities/
│       ├── __asyncio.py
│       ├── __bitOperation.py
│       ├── __cacheClean.py
│       ├── __frame.py
│       ├── __helpers.py
│       ├── __init__.py
│       ├── __module.py
│       ├── __sysArguments.py
│       ├── __time.py
│       ├── asyncADB/
│       │   ├── __asyncADB.py
│       │   └── __init__.py
│       ├── generic/
│       │   ├── __generic.py
│       │   └── __init__.py
│       ├── io/
│       │   ├── __init__.py
│       │   └── __io.py
│       └── pyav/
│           ├── __init__.py
│           └── __pyAV.py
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

.test/fixtures:
	__init__.py - 

.test/fixtures/ipc:
	__init__.py - 
	payloads.py - 
		CLASSE(S):
			SmokePayload -> : smokepayload

.test/fixtures/policy:
	__init__.py - 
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
	poc.py - 

src/eNuts/application:
	__ENUTSServices.py - 
		CLASSE(S):
			eNutsServices -> : enutsservices
		CONSTANTS(S)/GLOBAL(S)
			CLIENT_DEVICE_MANAGER -> : client_device_manager
			CLIENT_TENSOR_SERVER -> : client_tensor_server
	__applicationInformation.py - 
		CLASSE(S):
			ApplicationInformation -> : applicationinformation
	__eNutsApplications.py - 
		CLASSE(S):
			eNutsApplication -> : enutsapplication
		CONSTANTS(S)/GLOBAL(S)
			CONFIG_DIR -> : config_dir
	__init__.py - 
	__shell.py - 
		CLASSE(S):
			Shell -> : shell

src/eNuts/application/theme:
	__init__.py - 
	__theme.py - 
		FUNCTION(S):
			loadStyles -> : loadstyles
			_loadPalette -> : _loadpalette
			loadStyle -> : loadstyle
		CONSTANTS(S)/GLOBAL(S)
			C_QSS_DIR -> : c_qss_dir
			C_QSS_EXTS -> : c_qss_exts

src/eNuts/application/workspace:
	__init__.py - 
	__workSpace.py - 
		CLASSE(S):
			WorkSpace -> : workspace
		CONSTANTS(S)/GLOBAL(S)
			C_SIDEBAR_ANIMATION_TYPE -> : c_sidebar_animation_type
			C_SIDEBAR_ANIMATION_MS -> : c_sidebar_animation_ms
			C_ON_FRAME -> : c_on_frame
			CURRENT_MENU_KEY -> : current_menu_key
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
	__init__.py - 

src/eNuts/services/relays/deviceDiscovery:
	__deviceDiscovery.py - 
		CLASSE(S):
			DeviceDiscovery -> : devicediscovery
		CONSTANTS(S)/GLOBAL(S)
			_POLL_INTERVAL -> : _poll_interval
			_TASK_DISCOVERY -> : _task_discovery
	__deviceManager.py - 
		CLASSE(S):
			DeviceManager -> : devicemanager
	__init__.py - 

src/eNuts/services/relays/relayTemplate:
	__clienTemplate.py - 
		CLASSE(S):
			templateClient -> : templateclient
	__init__.py - 
	__proxyTemplate.py - 
		CLASSE(S):
			proxyTemplate -> : proxytemplate

src/eNuts/services/relays/streamer:
	__exceptions.py - 
		CLASSE(S):
			DeviceUnavailableException -> : deviceunavailableexception
			SCRCPYPushException -> : scrcpypushexception
			SCRCPYStreamException -> : scrcpystreamexception
			SCRCPYServerDepoymentException -> : scrcpyserverdepoymentexception
	__init__.py - 
	__scrcpyUtils.py - 
		FUNCTION(S):
			deployServer -> : deployserver
			pushSCRCPYServer -> : pushscrcpyserver
			isSCRCPYServerDeployed -> : isscrcpyserverdeployed
			getSCRCPYADBSocket -> : getscrcpyadbsocket
	__streamer.py - 
		CLASSE(S):
			Streamer -> : streamer
		CONSTANTS(S)/GLOBAL(S)
			C_METADATA_TIMEOUT_S -> : c_metadata_timeout_s
	__streamerProxy.py - 
		CLASSE(S):
			StreamerProxy -> : streamerproxy

src/eNuts/services/relays/tensorService:
	__init__.py - 
	__tensorClient.py - 
		CLASSE(S):
			TensorServerClient -> : tensorserverclient
	__tensorProxy.py - 
		CLASSE(S):
			TensorServerProxy -> : tensorserverproxy

src/eNuts/services/serviceMessasges/deviceDiscovery:
	__deviceDiscoveryStarted.py - 
		CLASSE(S):
			DeviceDiscoveryStarted -> : devicediscoverystarted
	__deviceDiscoveryStopped.py - 
		CLASSE(S):
			DeviceDiscoveryStopped -> : devicediscoverystopped
	__deviceListInitialized.py - 
		CLASSE(S):
			DeviceListInitialized -> : devicelistinitialized
	__deviceMessage.py - 
		CLASSE(S):
			_deviceUpdate -> : _deviceupdate
			DeviceAdded -> : deviceadded
			DeviceRemoved -> : deviceremoved
	__init__.py - 

src/eNuts/services/serviceMessasges/streamer:
	__deviceStreamInitialized.py - 
		CLASSE(S):
			DeviceStreamInitialized -> : devicestreaminitialized
	__deviceStreamStarted.py - 
		CLASSE(S):
			DeviceStreamStarted -> : devicestreamstarted
	__deviceStreamStopped.py - 
		CLASSE(S):
			DeviceStreamStopped -> : devicestreamstopped
	__init__.py - 

src/eNuts/services/serviceMessasges/tensor:
	__finishedDecoding.py - 
		CLASSE(S):
			FinishedDecoding -> : finisheddecoding
	__init__.py - 

src/eNuts/types/interface/application:
	__ENUTSServices.py - 
		CLASSE(S):
			iENUTSServices -> : ienutsservices
	__applicationInformation.py - 
		CLASSE(S):
			iApplicationInformation -> : iapplicationinformation
	__init__.py - 
	__shell.py - 
		CLASSE(S):
			iShell -> : ishell

src/eNuts/types/interface/configuration:
	__eNutsConfiguration.py - 
		CLASSE(S):
			iENUTSConfiguration -> : ienutsconfiguration
	__init__.py - 

src/eNuts/types/interface/services:
	__deviceManager.py - 
		CLASSE(S):
			iDeviceManager -> : idevicemanager
	__init__.py - 
	__streamer.py - 
		CLASSE(S):
			iStreamer -> : istreamer
	__tensorProxy.py - 
		CLASSE(S):
			iTensorServerProxy -> : itensorserverproxy

src/eNuts/types/interface/UI/windows:
	__init__.py - 
	__mainWindow.py - 
		CLASSE(S):
			iENUTSWindow -> : ienutswindow

src/eNuts/UI/navigation:
	__init__.py - 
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
	__init__.py - 
	__kgRecorder.py - 
		CLASSE(S):
			KGRecorder -> : kgrecorder
		CONSTANTS(S)/GLOBAL(S)
			_CFG_PERSIST_DEVICE -> : _cfg_persist_device
	__playbackBase.py - 
		CLASSE(S):
			PlaybackBase -> : playbackbase

src/eNuts/UI/widgets:
	__init__.py - 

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
	__init__.py - 
	__revolvingNeuralOrb.py - 
		CLASSE(S):
			RevolvingNeuralOrb -> : revolvingneuralorb

src/eNuts/UI/windows:
	__init__.py - 
	__mainWindow.py - 
		CLASSE(S):
			ENUTSWindow -> : enutswindow

src/fluxCore/action:
	__action.py - 
		CLASSE(S):
			Action -> : action
		CONSTANTS(S)/GLOBAL(S)
			DEVICE_MINIMUM_WAIT -> : device_minimum_wait
	__init__.py - 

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
	__init__.py - 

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
	__init__.py - 

src/fluxCore/action/android/gesture:
	__init__.py - 
	__tap.py - 
		CLASSE(S):
			Tap -> : tap
	__touch.py - 
		CLASSE(S):
			Touch -> : touch

src/fluxCore/action/android/injectKey:
	__init__.py - 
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

src/fluxCore/configurations:
	__init__.py - 

src/fluxCore/configurations/frameRing:
	__decodeCapacity.py - 
		CLASSE(S):
			DecodeCapacity -> : decodecapacity
	__frameRing.py - 
		CLASSE(S):
			FrameRingConfiguration -> : frameringconfiguration
	__init__.py - 

src/fluxCore/configurations/scrcpy:
	__SCRCPYConfig.py - 
		CLASSE(S):
			SCRCPYConfig -> : scrcpyconfig
	__init__.py - 

src/fluxCore/device:
	__device.py - 
		CLASSE(S):
			Device -> : device
	__init__.py - 
	__scrcpy.py - 
		CLASSE(S):
			SCRCPY -> : scrcpy

src/fluxCore/emitters:
	__SCRCPYEmitter.py - 
		CLASSE(S):
			SCRCPYEmitter -> : scrcpyemitter
		CONSTANTS(S)/GLOBAL(S)
			C_METADATA_TIMEOUT_S -> : c_metadata_timeout_s
	__init__.py - 

src/fluxCore/geometry:
	__circle.py - 
		CLASSE(S):
			Circle -> : circle
	__init__.py - 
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
	__AVConversion.py - 
		FUNCTION(S):
			ToCUDATensor -> : tocudatensor
			toNDArray -> : tondarray
			toPILImage -> : topilimage
			toQImage -> : toqimage
			_CPUFrameToCUDATensor -> : _cpuframetocudatensor
			_GPUFrameToCUDATensor -> : _gpuframetocudatensor
			_isHWFrame -> : _ishwframe
		CONSTANTS(S)/GLOBAL(S)
			IMAGE_FORMAT_MAP -> : image_format_map
	__imagePacket.py - 
		CLASSE(S):
			ImagePacket -> : imagepacket
		CONSTANTS(S)/GLOBAL(S)
			GPU_REGISTER -> : gpu_register
	__init__.py - 
	__packet.py - 
		CLASSE(S):
			Packet -> : packet

src/fluxCore/policy:
	__DCPolicy.py - 
		CLASSE(S):
			DCPolicy -> : dcpolicy
	__dcPolicyCore.py - 
		CLASSE(S):
			DCPolicyCore -> : dcpolicycore
	__init__.py - 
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
	__init__.py - 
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
	__init__.py - 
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
	__init__.py - 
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
	__init__.py - 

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
	__init__.py - 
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
	__init__.py - 

src/fluxCore/types/interface/action:
	__actionMetadata.py - 
		CLASSE(S):
			iActionMetadata -> : iactionmetadata
		CONSTANTS(S)/GLOBAL(S)
			DEVICE_MINIMUM_WAIT -> : device_minimum_wait
	__androidAction.py - 
		CLASSE(S):
			iAndroidAction -> : iandroidaction
	__init__.py - 

src/fluxCore/types/interface/configuration/scrcpy:
	__SCRCPYConfig.py - 
		CLASSE(S):
			iSCRCPYConfig -> : iscrcpyconfig
	__init__.py - 

src/fluxCore/types/interface/device:
	__device.py - 
		CLASSE(S):
			iDevice -> : idevice
	__init__.py - 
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
	__init__.py - 

src/fluxCore/types/interface/geometry:
	__geoBase.py - 
		CLASSE(S):
			iGeometry -> : igeometry
	__init__.py - 
	__point.py - 
		CLASSE(S):
			iPoint -> : ipoint

src/fluxCore/types/interface/packets:
	__imagePacket.py - 
		CLASSE(S):
			iImagePacket -> : iimagepacket
	__init__.py - 
	__packet.py - 
		CLASSE(S):
			iPacket -> : ipacket

src/fluxCore/types/interface/policy:
	__init__.py - 
	__policy.py - 
		CLASSE(S):
			iPolicy -> : ipolicy

src/fluxCore/types/interface/policy/vocabulary:
	__init__.py - 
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
	__init__.py - 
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
	__init__.py - 

src/fluxCore/types/interface/stream/frameRing:
	__frameRing.py - 
		CLASSE(S):
			iFrameRing -> : iframering
	__init__.py - 

src/fluxCore/types/interface/stream/frameRing/slot:
	__init__.py - 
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
	__init__.py - 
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

src/fluxCore/utilities/scrcpy:
	__init__.py - 
	__scrcpy.py - 
		FUNCTION(S):
			isSCRCPYServerDeployed -> : isscrcpyserverdeployed
			pushSCRCPYServer -> : pushscrcpyserver
			deployServer -> : deployserver
			getSCRCPYADBSocket -> : getscrcpyadbsocket

src/jAGFx/collections:
	__init__.py - 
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
	__init__.py - 

src/jAGFx/dependencyInjection:
	__init__.py - 

src/jAGFx/dependencyInjection/abstracts:
	__dependent.py - 
		CLASSE(S):
			Dependent -> : dependent
	__init__.py - 

src/jAGFx/dependencyInjection/lifecycle:
	__factory.py - 
		CLASSE(S):
			Factory -> : factory
	__init__.py - 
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
	__init__.py - 
	__provider.py - 
		CLASSE(S):
			_provider -> : _provider
		CONSTANTS(S)/GLOBAL(S)
			Provider -> : provider

src/jAGFx/globals:
	ipc.py - 
		CONSTANTS(S)/GLOBAL(S)
			MESSAGE_QUEUE_SIZE -> : message_queue_size
			CLIENT_BEAT_EXPIRY -> : client_beat_expiry
			CLIENT_BEAT_MARGIN -> : client_beat_margin
	message.py - 
		CONSTANTS(S)/GLOBAL(S)
			MESSAGE_TIMEOUT -> : message_timeout
	others.py - 
		CONSTANTS(S)/GLOBAL(S)
			ENDSIGNAL -> : endsignal
	serializer.py - 
		CONSTANTS(S)/GLOBAL(S)
			KNOWN_TYPES -> : known_types
	services.py - 
		CONSTANTS(S)/GLOBAL(S)
			C_DEFAULT_STOP_TIMEOUT -> : c_default_stop_timeout
			LOG_LEVEL -> : log_level

src/jAGFx/IPC:
	__exceptions.py - 
		CLASSE(S):
			ProxyNotFoundException -> : proxynotfoundexception
			UnhandledMessageException -> : unhandledmessageexception
	__helper.py - 
		FUNCTION(S):
			totalClose -> : totalclose
			drainQueue -> : drainqueue
			closeQueue -> : closequeue
			asyncTotalClose -> : asynctotalclose
			asyncDrainQueue -> : asyncdrainqueue
			asyncCloseQueue -> : asyncclosequeue
	__init__.py - 
	__relayManager.py - 
		CLASSE(S):
			RelayManager -> : relaymanager

src/jAGFx/IPC/cache:
	__cacheManagerBase.py - 
		CLASSE(S):
			cacheManagerBase -> : cachemanagerbase
		CONSTANTS(S)/GLOBAL(S)
			MINIMUM_SLOTS -> : minimum_slots
			MINIMUM_CAPACITY -> : minimum_capacity
			MAXIMUM_GROWTH_FACTOR -> : maximum_growth_factor
			MINIMUM_GROWTH_FACTOR -> : minimum_growth_factor
			MAXIMUM_GROWTH_CAP -> : maximum_growth_cap
			MINIMUM_GROWTH_CAP -> : minimum_growth_cap
			MAXIMUM_MEMORY_UTILIZATION_CAP -> : maximum_memory_utilization_cap
			MINIMUM_MEMORY_UTILIZATION_CAP -> : minimum_memory_utilization_cap
	__cacheSlotBase.py - 
		CLASSE(S):
			cacheSlotBase -> : cacheslotbase
	__init__.py - 

src/jAGFx/IPC/cache/cacheBytes:
	__bytesCacheManager.py - 
		CLASSE(S):
			BytesCacheManager -> : bytescachemanager
	__bytesCacheSlot.py - 
		CLASSE(S):
			BytesCacheSlot -> : bytescacheslot
	__init__.py - 

src/jAGFx/IPC/cache/cacheNDArray:
	__NDArrayCacheManager.py - 
		CLASSE(S):
			NDArrayCacheManager -> : ndarraycachemanager
	__NDArrayCacheSlot.py - 
		CLASSE(S):
			NDArrayCacheSlot -> : ndarraycacheslot
	__init__.py - 

src/jAGFx/IPC/cache/messages:
	__init__.py - 
	__slotStateChanged.py - 
		CLASSE(S):
			SlotStateChanged -> : slotstatechanged
	__slotTransport.py - 
		CLASSE(S):
			slotTransportBase -> : slottransportbase
			SlotCreated -> : slotcreated
			SlotUpdated -> : slotupdated
			SlotStateChanged -> : slotstatechanged

src/jAGFx/IPC/message:
	__error.py - 
		CLASSE(S):
			ErrorPayload -> : errorpayload
			Error -> : error
		FUNCTION(S):
			errorPayloadFromException -> : errorpayloadfromexception
	__handshake.py - 
		CLASSE(S):
			Handshake -> : handshake
	__heartBeat.py - 
		CLASSE(S):
			Heartbeat -> : heartbeat
		CONSTANTS(S)/GLOBAL(S)
			DEFAULT_HEARTBEAT_RATE -> : default_heartbeat_rate
	__init__.py - 
	__initialized.py - 
		CLASSE(S):
			Initialized -> : initialized
	__message.py - 
		CLASSE(S):
			Message -> : message
	__receiverStarted.py - 
		CLASSE(S):
			ReceiverStarted -> : receiverstarted
	__receiverStopped.py - 
		CLASSE(S):
			ReceiverStopped -> : receiverstopped
	__started.py - 
		CLASSE(S):
			Started -> : started
	__stopped.py - 
		CLASSE(S):
			Stopped -> : stopped
	__terminate.py - 
		CLASSE(S):
			Terminate -> : terminate

src/jAGFx/IPC/relay:
	__client.py - 
		CLASSE(S):
			Client -> : client
		CONSTANTS(S)/GLOBAL(S)
			_TASK_BEAT -> : _task_beat
	__init__.py - 
	__messageHandlers.py - 
		FUNCTION(S):
			_handshake -> : _handshake
			_heartbeat -> : _heartbeat
			setProxyHandler -> : setproxyhandler
			getProxyHandler -> : getproxyhandler
			clearProxyHandlers -> : clearproxyhandlers
		CONSTANTS(S)/GLOBAL(S)
			MESSAGE_HANDLER_MAP -> : message_handler_map
			PROXY_HANDLER_MAP -> : proxy_handler_map
	__proxy.py - 
		CLASSE(S):
			Proxy -> : proxy
		CONSTANTS(S)/GLOBAL(S)
			_PROBE_FLAG_ATTR_NAME -> : _probe_flag_attr_name
	__relay.py - 
		CLASSE(S):
			Relay -> : relay

src/jAGFx/logging:
	__init__.py - 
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
	__init__.py - 

src/jAGFx/logging/filters:
	__init__.py - 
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
	__init__.py - 

src/jAGFx/logging/handlers:
	__dateRotatingFileHandler.py - 
		CLASSE(S):
			DateRotatingFileHandler -> : daterotatingfilehandler
	__dynamicQueueHandler.py - 
		CLASSE(S):
			DynamicQueueHandler -> : dynamicqueuehandler
	__init__.py - 

src/jAGFx/names:
	__helpers.py - 
		FUNCTION(S):
			getRandomName -> : getrandomname
			resetNames -> : resetnames
			name -> : name
	__init__.py - 
	__names.py - 
		CLASSE(S):
			_names -> : _names

src/jAGFx/serializer:
	__init__.py - 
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
	__init__.py - 
	__subscription.py - 
		CLASSE(S):
			Subscription -> : subscription

src/jAGFx/singleton:
	__init__.py - 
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
	__init__.py - 
	__sharedMemoryState.py - 
		CLASSE(S):
			eSharedMemoryState -> : esharedmemorystate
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
	__init__.py - 
	__relayManager.py - 
		CLASSE(S):
			iRelayManager -> : irelaymanager
		CONSTANTS(S)/GLOBAL(S)
			Handler -> : handler

src/jAGFx/types/interface/communication/buffer:
	__init__.py - 
	__sharedMemoryManager.py - 
		CLASSE(S):
			iSharedMemoryManager -> : isharedmemorymanager
	__sharedMemorySlot.py - 
		CLASSE(S):
			iSharedMemorySlot -> : isharedmemoryslot

src/jAGFx/types/interface/communication/messages:
	__init__.py - 
	__message.py - 
		CLASSE(S):
			iMessage -> : imessage

src/jAGFx/types/interface/communication/relay:
	__client.py - 
		CLASSE(S):
			iClient -> : iclient
	__init__.py - 
	__proxy.py - 
		CLASSE(S):
			iProxy -> : iproxy
	__relay.py - 
		CLASSE(S):
			iRelay -> : irelay

src/jAGFx/types/interface/configuration:
	__applicationConfiguration.py - 
		CLASSE(S):
			iApplicationConfiguration -> : iapplicationconfiguration
	__configuration.py - 
		CLASSE(S):
			iConfiguration -> : iconfiguration
	__init__.py - 

src/jAGFx/types/interface/dependencyInjection:
	__dependency.py - 
		CLASSE(S):
			iDependency -> : idependency
	__dependent.py - 
		CLASSE(S):
			iDependent -> : idependent
	__init__.py - 
	__provider.py - 
		CLASSE(S):
			iProvider -> : iprovider

src/jAGFx/types/interface/logger:
	__init__.py - 
	__sourceInformation.py - 
		CLASSE(S):
			iSourceInformation -> : isourceinformation

src/jAGFx/types/interface/serializer:
	__init__.py - 
	__serializable.py - 
		CLASSE(S):
			iSerializable -> : iserializable

src/jAGFx/types/interface/services:
	__init__.py - 
	__services.py - 
		CLASSE(S):
			iService -> : iservice
	__subscription.py - 
		CLASSE(S):
			iSubscription -> : isubscription

src/jAGFx/workflow:
	__init__.py - 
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
	__init__.py - 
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
	__init__.py - 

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
	__init__.py - 

src/jAGQt/animations/rubberband:
	__init__.py - 
	__rubberBand.py - 
		CLASSE(S):
			RubberBand -> : rubberband
		FUNCTION(S):
			_elastic01 -> : _elastic01

src/jAGQt/animations/wipe:
	__eWipeMode.py - 
		CLASSE(S):
			eWipeMode -> : ewipemode
	__init__.py - 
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
	__init__.py - 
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
	__init__.py - 

src/jAGQt/types/interface/animations:
	__animation.py - 
		CLASSE(S):
			iAnimation -> : ianimation
	__init__.py - 

src/jAGQt/types/interface/components:
	__componentBase.py - 
		CLASSE(S):
			iComponentBase -> : icomponentbase
	__init__.py - 

src/jAGQt/types/interface/qt:
	__init__.py - 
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
	__init__.py - 

src/jAGQt/types/interface/window:
	__init__.py - 
	__mainWindowBase.py - 
		CLASSE(S):
			iMainWindowBase -> : imainwindowbase

src/jAGQt/types/interface/window/windowBase:
	__init__.py - 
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
	__init__.py - 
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

src/jAGQt/widgets:
	__init__.py - 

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
	__init__.py - 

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
	__init__.py - 

src/jAGQt/widgets/commandBar/commandBarButton:
	__commandBarButton.py - 
		CLASSE(S):
			CommandBarButton -> : commandbarbutton
	__init__.py - 

src/jAGQt/widgets/components:
	__componentBase.py - 
		CLASSE(S):
			ComponentBase -> : componentbase
	__init__.py - 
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
	__init__.py - 

src/jAGQt/widgets/icon:
	__icon.py - 
		CLASSE(S):
			Icon -> : icon
	__init__.py - 
	__stateFullIcon.py - 
		CLASSE(S):
			StatefullIcon -> : statefullicon
		CONSTANTS(S)/GLOBAL(S)
			C_DEFAULT_WIPE_MS -> : c_default_wipe_ms

src/jAGQt/widgets/page:
	__init__.py - 
	__page.py - 
		CLASSE(S):
			Page -> : page

src/jAGQt/widgets/sideBar:
	__eSideBarState.py - 
		CLASSE(S):
			eSideBarState -> : esidebarstate
	__init__.py - 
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
	__init__.py - 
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
	__init__.py - 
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
	__init__.py - 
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
	__init__.py - 
	__mainWindowBase.py - 
		CLASSE(S):
			MainWindowBase -> : mainwindowbase

src/jAGQt/window/windowBase:
	__init__.py - 
	__windowBase.py - 
		CLASSE(S):
			WindowBase -> : windowbase

src/TEST:
	__init__.py - 

src/utilities:
	__asyncio.py - 
		FUNCTION(S):
			getRunningLoop -> : getrunningloop
			getEventLoop -> : geteventloop
			_getCoroutine -> : _getcoroutine
			logTaskException -> : logtaskexception
			createTask -> : createtask
	__bitOperation.py - 
		FUNCTION(S):
			findNextBitFlag -> : findnextbitflag
			findNextBitIndex -> : findnextbitindex
			removeBitFlag -> : removebitflag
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
			cap -> : cap
		CONSTANTS(S)/GLOBAL(S)
			ANSI_RE -> : ansi_re
			THIRD_PARTY_LOG_LEVEL -> : third_party_log_level
			THIRD_PARTY_LOGGERS -> : third_party_loggers
	__init__.py - 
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
			dirInfo -> : dirinfo
			pushFile -> : pushfile
			ADBDevices -> : adbdevices
			ADBShell -> : adbshell
			Devices -> : devices
	__init__.py - 

src/utilities/generic:
	__generic.py - 
		FUNCTION(S):
			isAnInstance -> : isaninstance
			getGenericType -> : getgenerictype
	__init__.py - 

src/utilities/io:
	__init__.py - 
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

src/utilities/pyav:
	__init__.py - 
	__pyAV.py - 
		FUNCTION(S):
			getGPUDevices -> : getgpudevices
			getCUDADevices -> : getcudadevices
			createCodecContext -> : createcodeccontext

```

---

## Change Summary

```text
0d491b7:
	refactor: update IPC message handling and memory management in cache and streamer components
		.docs/inventory.md
		src/eNuts/services/relays/streamer/__streamer.py
		src/eNuts/services/relays/streamer/__streamerProxy.py
		src/eNuts/services/relays/tensorService/__tensorClient.py
		src/jAGFx/IPC/cache/__cacheManagerBase.py
		src/jAGFx/IPC/cache/__cacheSlotBase.py
		src/jAGFx/IPC/cache/cacheBytes/__bytesCacheManager.py
		src/jAGFx/IPC/cache/cacheBytes/__bytesCacheSlot.py
		src/jAGFx/IPC/cache/cacheNDArray/__NDArrayCacheManager.py
		src/jAGFx/IPC/cache/messages/__slotUpdated.py

2e3c961:
	refactor: enhance IPC message handling and memory management in cache and streamer components
		src/eNuts/services/relays/streamer/__streamerProxy.py
		src/eNuts/services/relays/tensorService/__tensorClient.py
		src/jAGFx/IPC/cache/__cacheManagerBase.py
		src/jAGFx/IPC/cache/__cacheSlotBase.py
		src/jAGFx/IPC/cache/cacheBytes/__bytesCacheManager.py
		src/jAGFx/IPC/cache/cacheBytes/__bytesCacheSlot.py
		src/jAGFx/IPC/cache/cacheNDArray/__NDArrayCacheManager.py
		src/jAGFx/IPC/cache/cacheNDArray/__NDArrayCacheSlot.py

d4dd353:
	Refactor scrcpy configuration and improve type handling
		.docs/inventory.md
		src/eNuts/services/relays/streamer/__streamer.py
		src/eNuts/services/relays/streamer/__streamerProxy.py
		src/eNuts/services/relays/tensorService/__tensorClient.py
		src/fluxCore/globals/scrcpy.py
		src/fluxCore/packets/__imagePacket.py
		src/fluxCore/sockets/__videoSocket.py
		src/jAGFx/IPC/buffer/__sharedMemoryManager.py -> src/jAGFx/IPC/cache/__cacheManagerBase.py
		src/jAGFx/IPC/buffer/__sharedMemorySlot.py -> src/jAGFx/IPC/cache/__cacheSlotBase.py
		src/jAGFx/IPC/buffer/__init__.py -> src/jAGFx/IPC/cache/__init__.py
		src/jAGFx/IPC/cache/cacheBytes/__bytesCacheManager.py
		src/jAGFx/IPC/cache/cacheBytes/__bytesCacheSlot.py
		src/jAGFx/IPC/cache/cacheBytes/__init__.py
		src/jAGFx/IPC/cache/cacheNDArray/__NDArrayCacheManager.py
		src/jAGFx/IPC/cache/cacheNDArray/__NDArrayCacheSlot.py
		src/jAGFx/IPC/cache/cacheNDArray/__init__.py
		src/jAGFx/IPC/buffer/messages/__init__.py -> src/jAGFx/IPC/cache/messages/__init__.py
		src/jAGFx/IPC/buffer/messages/__slotStateChanged.py -> src/jAGFx/IPC/cache/messages/__slotStateChanged.py
		src/jAGFx/IPC/buffer/messages/__slotTransport.py -> src/jAGFx/IPC/cache/messages/__slotTransport.py
		src/jAGFx/IPC/buffer/messages/__slotUpdated.py -> src/jAGFx/IPC/cache/messages/__slotUpdated.py
		src/jAGFx/types/interface/communication/buffer/__sharedMemoryManager.py
		src/utilities/__asyncio.py
		src/utilities/generic/__generic.py
		src/utilities/generic/__init__.py

cb8f752:
	refactor: add OpenCV integration for image display and enhance ImagePacket output type handling
		src/eNuts/services/relays/tensorService/__tensorClient.py
		src/fluxCore/packets/__imagePacket.py

640dc73:
	refactor: add null check for image shape logging and simplify ImagePacket attributes
		src/eNuts/services/relays/tensorService/__tensorClient.py
		src/fluxCore/packets/__imagePacket.py

84eb7b4:
	refactor: enhance memory management and decoding processes in streamer and tensor components
		src/eNuts/services/relays/streamer/__streamer.py
		src/eNuts/services/relays/streamer/__streamerProxy.py
		src/eNuts/services/relays/tensorService/__tensorClient.py
		src/fluxCore/packets/__imagePacket.py
		src/fluxCore/types/interface/packets/__imagePacket.py
		src/jAGFx/IPC/buffer/__sharedMemoryManager.py
		src/jAGFx/IPC/buffer/messages/__slotStateChanged.py
		src/jAGFx/IPC/buffer/messages/__slotUpdated.py
		src/jAGFx/IPC/relay/__relay.py

f3f6388:
	refactor: enhance ownerId handling in streamer and IPC message classes
		src/eNuts/services/relays/streamer/__streamer.py
		src/eNuts/services/relays/streamer/__streamerProxy.py
		src/eNuts/services/relays/tensorService/__tensorClient.py
		src/eNuts/services/serviceMessasges/streamer/__deviceStreamStarted.py
		src/jAGFx/IPC/buffer/__sharedMemoryManager.py
		src/jAGFx/IPC/message/__receiverStopped.py
		src/jAGFx/IPC/relay/__client.py
		src/jAGFx/IPC/relay/__relay.py

b5117c3:
	refactor: enhance message structures and ownerId handling in device discovery and streamer components
		src/eNuts/services/relays/deviceDiscovery/__deviceDiscovery.py
		src/eNuts/services/relays/streamer/__streamer.py
		src/eNuts/services/serviceMessasges/deviceDiscovery/__deviceDiscoveryStarted.py
		src/eNuts/services/serviceMessasges/deviceDiscovery/__deviceDiscoveryStopped.py
		src/eNuts/services/serviceMessasges/streamer/__deviceStreamInitialized.py
		src/jAGFx/IPC/buffer/__sharedMemoryManager.py
		src/jAGFx/IPC/buffer/messages/__destroySlot.py
		src/jAGFx/IPC/buffer/messages/__init__.py
		src/jAGFx/IPC/buffer/messages/__slotStateChanged.py
		src/jAGFx/IPC/buffer/messages/__slotCreated.py -> src/jAGFx/IPC/buffer/messages/__slotTransport.py
		src/jAGFx/IPC/buffer/messages/__slotUpdated.py
		src/jAGFx/IPC/message/__receiverStarted.py
		src/jAGFx/IPC/message/__receiverStopped.py
		src/jAGFx/IPC/relay/__client.py
		src/jAGFx/IPC/relay/__proxy.py
		src/jAGFx/IPC/relay/__relay.py
		src/jAGFx/types/interface/communication/relay/__relay.py

e3f7ace:
	Refactor IPC message structure and remove unused components
		src/eNuts/services/relays/deviceDiscovery/__deviceDiscovery.py
		src/eNuts/services/relays/deviceDiscovery/__deviceManager.py
		src/eNuts/services/relays/streamer/__streamer.py
		src/eNuts/services/relays/streamer/__streamerProxy.py
		src/eNuts/services/relays/streamer/messages/__slotUpdate.py
		src/eNuts/services/relays/streamer/messages/__streamPacketInfo.py
		src/eNuts/services/relays/tensorService/__tensorClient.py
		src/eNuts/services/relays/tensorService/messages/__init__.py
		src/eNuts/services/relays/deviceDiscovery/messages/__deviceDiscoveryStarted.py -> src/eNuts/services/serviceMessasges/deviceDiscovery/__deviceDiscoveryStarted.py
		src/eNuts/services/relays/deviceDiscovery/messages/__deviceDiscoveryEnded.py -> src/eNuts/services/serviceMessasges/deviceDiscovery/__deviceDiscoveryStopped.py
		src/eNuts/services/relays/deviceDiscovery/messages/__deviceListInitialized.py -> src/eNuts/services/serviceMessasges/deviceDiscovery/__deviceListInitialized.py
		src/eNuts/services/relays/deviceDiscovery/messages/__deviceMessage.py -> src/eNuts/services/serviceMessasges/deviceDiscovery/__deviceMessage.py
		src/eNuts/services/relays/deviceDiscovery/messages/__init__.py -> src/eNuts/services/serviceMessasges/deviceDiscovery/__init__.py
		src/eNuts/services/relays/streamer/messages/__deviceStreamInitialized.py -> src/eNuts/services/serviceMessasges/streamer/__deviceStreamInitialized.py
		src/eNuts/services/relays/streamer/messages/__deviceStreamStarted.py -> src/eNuts/services/serviceMessasges/streamer/__deviceStreamStarted.py
		src/eNuts/services/relays/streamer/messages/__deviceStreamStopped.py -> src/eNuts/services/serviceMessasges/streamer/__deviceStreamStopped.py
		src/eNuts/services/relays/streamer/messages/__init__.py -> src/eNuts/services/serviceMessasges/streamer/__init__.py
		src/eNuts/services/relays/streamer/messages/__slotRequestToWrite.py -> src/eNuts/services/serviceMessasges/tensor/__finishedDecoding.py
		src/eNuts/services/relays/relayTemplate/messages/__init__.py -> src/eNuts/services/serviceMessasges/tensor/__init__.py
		src/jAGFx/IPC/__relayManager.py
		src/jAGFx/IPC/message/__error.py
		src/jAGFx/IPC/message/__handshake.py
		src/jAGFx/IPC/message/__heartBeat.py
		src/jAGFx/IPC/message/__information.py
		src/jAGFx/IPC/message/__init__.py
		src/jAGFx/IPC/message/__initialized.py
		src/jAGFx/IPC/message/__message.py
		src/jAGFx/IPC/message/__receiverStarted.py
		src/jAGFx/IPC/message/__receiverStopped.py
		src/jAGFx/IPC/message/__started.py
		src/jAGFx/IPC/message/__stopped.py
		src/jAGFx/IPC/message/__terminate.py
		src/jAGFx/IPC/relay/__proxy.py
		src/jAGFx/serializer/__serializable.py

14e76ce:
	refactor: enhance async handling in TensorServerClient and update ImagePacket initialization
		src/eNuts/services/relays/tensorService/__tensorClient.py
		src/fluxCore/packets/__imagePacket.py
		src/fluxCore/packets/__packet.py
		src/jAGFx/IPC/__helper.py
		src/jAGFx/IPC/__init__.py
		src/jAGFx/IPC/buffer/messages/__slotCreated.py
		src/jAGFx/IPC/relay/__relay.py

```