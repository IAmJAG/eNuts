# eNuts Source & Asset Inventory

## Current Directory Structure

```text
eNuts/
├── .bin/
│   └── scrcpy-server.jar
├── .scripts/
│   ├── gitPatch.py
│   ├── gptPatch.py
│   └── updateInventory.py
├── .test/
│   ├── README.md
│   ├── conftest.py
│   ├── dsBuilder/
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   └── fixtures.py
│   ├── fixtures/
│   │   ├── __init__.py
│   │   └── ipc/
│   │       ├── __init__.py
│   │       └── payloads.py
│   ├── kg_recorder/
│   │   └── test_kg_recorder.py
│   ├── smoke/
│   │   └── policy/
│   │       ├── test_classifier_split_balance.py
│   │       ├── test_classifier_trainer_class_weights.py
│   │       └── test_game_object_core_images.py
│   ├── streamer_throttle/
│   │   └── test_streamer_throttle.py
│   └── ui/
│       └── pages/
│           └── test_dsbuilder_classifier_merge.py
├── README.md
├── assets/
│   ├── dataset/
│   │   ├── .fff
│   │   └── lordnine/
│   │       └── manifest.json
│   ├── gameInfo.json
│   ├── icons/
│   │   ├── KGRecorder.png
│   │   ├── annotation.png
│   │   ├── builder.png
│   │   ├── collapse.png
│   │   ├── dashboard.png
│   │   ├── expand.png
│   │   ├── logo.png
│   │   ├── miniMode.png
│   │   ├── normalMode.png
│   │   ├── settings.png
│   │   └── tools.png
│   ├── logo.png
│   ├── menu/
│   │   └── enuts.json
│   ├── models/
│   │   └── classifier/
│   │       └── lordnine.pt
│   ├── names.json
│   ├── names_categorized.json
│   └── schema/
│       ├── lordnine.manifest.schema.json
│       └── windowsDirectory.json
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
│   ├── __monkeyPatch.py
│   ├── eNuts/
│   │   ├── .ff
│   │   ├── UI/
│   │   │   ├── .ff
│   │   │   ├── navigation/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── __menuBuilder.py
│   │   │   │   ├── __navigation.py
│   │   │   │   └── __pageKeys.py
│   │   │   ├── pages/
│   │   │   │   ├── __dsBuilder.py
│   │   │   │   ├── __eNutsPageBase.py
│   │   │   │   ├── __init__.py
│   │   │   │   ├── __kgRecorder.py
│   │   │   │   ├── __training.py
│   │   │   │   ├── exceptions/
│   │   │   │   │   ├── __exceptions.py
│   │   │   │   │   └── __init__.py
│   │   │   │   └── utility/
│   │   │   │       ├── __const.py
│   │   │   │       ├── __dsBuilderCore.py
│   │   │   │       ├── __dsManifest.py
│   │   │   │       ├── __init__.py
│   │   │   │       ├── __models.py
│   │   │   │       └── __utility.py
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
│   │   │       ├── __utilities.py
│   │   │       └── __workSpace.py
│   │   ├── apps/
│   │   │   ├── main.py
│   │   │   └── mainX.py
│   │   ├── configuration/
│   │   │   ├── __eNutsConfiguration.py
│   │   │   ├── __information.py
│   │   │   └── __init__.py
│   │   ├── data/
│   │   │   ├── __eNutsMenu.py
│   │   │   ├── __init__.py
│   │   │   └── __menuDefinition.py
│   │   ├── services/
│   │   │   ├── .fff
│   │   │   ├── recorder/
│   │   │   │   ├── __init__.py
│   │   │   │   └── __kgRecorderService.py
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
│   │   │       │   ├── __init__.py
│   │   │       │   ├── __inputEvent.py
│   │   │       │   └── __recordingControl.py
│   │   │       └── tensor/
│   │   │           ├── __finishedDecoding.py
│   │   │           └── __init__.py
│   │   └── types/
│   │       ├── .ff
│   │       ├── __init__.py
│   │       ├── __misc.py
│   │       ├── __recoderState.py
│   │       └── interface/
│   │           ├── .ff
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
│   │           ├── data/
│   │           │   ├── __enutsMenu.py
│   │           │   ├── __init__.py
│   │           │   └── __menuDefinition.py
│   │           └── services/
│   │               ├── __deviceManager.py
│   │               ├── __init__.py
│   │               ├── __streamer.py
│   │               └── __tensorProxy.py
│   ├── fluxCore/
│   │   ├── __init__.py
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
│   │   │   ├── __boundingBox.py
│   │   │   ├── __boundingBoxes.py
│   │   │   ├── __policyOption.py
│   │   │   ├── __utilities.py
│   │   │   ├── classifier/
│   │   │   │   ├── __classifier.py
│   │   │   │   ├── __dataset.py
│   │   │   │   ├── __init__.py
│   │   │   │   ├── __model.py
│   │   │   │   ├── __trainer.py
│   │   │   │   └── __utilities.py
│   │   │   ├── descreteContinues/
│   │   │   │   ├── __dcPolicy.py
│   │   │   │   ├── __dcPolicyCore.py
│   │   │   │   ├── __init__.py
│   │   │   │   ├── __policyOption.py
│   │   │   │   └── __utilities.py
│   │   │   ├── gameObject/
│   │   │   │   ├── __dataset.py
│   │   │   │   ├── __gameObjectCore.py
│   │   │   │   ├── __inference.py
│   │   │   │   ├── __init__.py
│   │   │   │   ├── __trainer.py
│   │   │   │   └── __utilities.py
│   │   │   ├── transformers/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── __letterBox.py
│   │   │   │   └── __transformer.py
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
│   │   │       │   ├── boundingBoxes/
│   │   │       │   │   ├── __boundingBox.py
│   │   │       │   │   ├── __boundingBoxes.py
│   │   │       │   │   └── __init__.py
│   │   │       │   ├── gameObject/
│   │   │       │   │   ├── __detector.py
│   │   │       │   │   └── __init__.py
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
│   │   ├── .fff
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
│   │   ├── __init__.py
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
│   │   ├── exceptions/
│   │   │   ├── __init__.py
│   │   │   └── __invalidArgumentException.py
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
│   │   │   ├── __exceptions.py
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
│   │   │   └── interface/
│   │   │       ├── .fff
│   │   │       ├── __init__.py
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
│   │   ├── .ff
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
│       ├── __sysArguments.py
│       ├── __time.py
│       ├── asyncADB/
│       │   ├── __asyncADB.py
│       │   └── __init__.py
│       ├── generic/
│       │   ├── __generic.py
│       │   └── __init__.py
│       ├── image/
│       │   ├── __converter.py
│       │   └── __init__.py
│       ├── io/
│       │   ├── __filesAndDirectory.py
│       │   ├── __init__.py
│       │   └── __io.py
│       ├── math/
│       │   ├── __init__.py
│       │   └── __minimum.py
│       ├── module/
│       │   ├── __init__.py
│       │   └── __module.py
│       ├── page/
│       │   ├── __contents.py
│       │   ├── __defsAndConsts.py
│       │   └── __init__.py
│       ├── pyav/
│       │   ├── __init__.py
│       │   └── __pyAV.py
│       └── types/
│           ├── .fff
│           ├── qt/
│           │   ├── __init__.py
│           │   └── __qt.py
│           └── typeCheck/
│               ├── __init__.py
│               └── __typeChecks.py
├── tmp_test_out.txt
├── typings/
│   └── __builtins__.pyi
└── yolo26n.pt
```

---

## Python File Details & Code Components

```text
.scripts:
	gitPatch.py
		FUNCTION(S):
			timestamp -> .scripts/gitPatch.py
			fileHash -> .scripts/gitPatch.py
			runGit -> .scripts/gitPatch.py
			loadHistory -> .scripts/gitPatch.py
			saveHistory -> .scripts/gitPatch.py
			applyPatch -> .scripts/gitPatch.py
			applyAll -> .scripts/gitPatch.py
			showHistory -> .scripts/gitPatch.py
			main -> .scripts/gitPatch.py
		CONSTANTS(S)/GLOBAL(S):
			PATCH_DIR -> .scripts/gitPatch.py
			HISTORY_FILE -> .scripts/gitPatch.py
	gptPatch.py
		FUNCTION(S):
			timestamp -> .scripts/gptPatch.py
			fileHash -> .scripts/gptPatch.py
			loadJson -> .scripts/gptPatch.py
			saveJson -> .scripts/gptPatch.py
			loadHistory -> .scripts/gptPatch.py
			gitValue -> .scripts/gptPatch.py
			gitMetadata -> .scripts/gptPatch.py
			sha256File -> .scripts/gptPatch.py
			getPatchRecordPath -> .scripts/gptPatch.py
			loadPatchRecord -> .scripts/gptPatch.py
			savePatchRecord -> .scripts/gptPatch.py
			getCommitPaths -> .scripts/gptPatch.py
			createPatchRecord -> .scripts/gptPatch.py
			linkPatchCommit -> .scripts/gptPatch.py
			resolvePatchPath -> .scripts/gptPatch.py
			loadPatch -> .scripts/gptPatch.py
			backupFiles -> .scripts/gptPatch.py
			restoreFiles -> .scripts/gptPatch.py
			writeFiles -> .scripts/gptPatch.py
			applyPatch -> .scripts/gptPatch.py
			reversePatch -> .scripts/gptPatch.py
			discoverPatches -> .scripts/gptPatch.py
			applyAll -> .scripts/gptPatch.py
			showHistory -> .scripts/gptPatch.py
			splitClasses -> .scripts/gptPatch.py
			main -> .scripts/gptPatch.py
		CONSTANTS(S)/GLOBAL(S):
			C_PATCH_DIR -> .scripts/gptPatch.py
			C_HISTORY_FILE -> .scripts/gptPatch.py
			C_BACKUP_DIR -> .scripts/gptPatch.py
			C_RECORD_DIR -> .scripts/gptPatch.py
			C_MANIFEST_FILE -> .scripts/gptPatch.py
	updateInventory.py
		FUNCTION(S):
			_validateProjectRoot -> .scripts/updateInventory.py
			_getRelativePath -> .scripts/updateInventory.py
			_isExcludedPath -> .scripts/updateInventory.py
			_shouldIncludeFile -> .scripts/updateInventory.py
			_findDocPath -> .scripts/updateInventory.py
			_classifyVariable -> .scripts/updateInventory.py
			_parsePythonFile -> .scripts/updateInventory.py
			_buildTreeLines -> .scripts/updateInventory.py
			_buildFileDetailsLines -> .scripts/updateInventory.py
			generateInventory -> .scripts/updateInventory.py
		CONSTANTS(S)/GLOBAL(S):
			C_TARGET_DIR -> .scripts/updateInventory.py
			C_PROJECT_DIR -> .scripts/updateInventory.py
			C_DOCS_DIR -> .scripts/updateInventory.py
			C_OUTPUT_FILE -> .scripts/updateInventory.py
			C_EXCLUDED_DIRECTORIES -> .scripts/updateInventory.py
			C_EXCLUDED_PATHS -> .scripts/updateInventory.py
			C_EXCLUDED_EXTENSIONS -> .scripts/updateInventory.py
			C_EXCLUDED_FILES -> .scripts/updateInventory.py
			C_EXCLUDED_VARIABLES -> .scripts/updateInventory.py

.test:
	conftest.py
		CONSTANTS(S)/GLOBAL(S):
			eNuts_src -> .test/conftest.py
			sibling_markers -> .test/conftest.py

.test/dsBuilder:
	__init__.py
	conftest.py
	fixtures.py
		CLASSE(S):
			DatasetFixture -> .test/dsBuilder/fixtures.py
		FUNCTION(S):
			runAsync -> .test/dsBuilder/fixtures.py
			makeFixture -> .test/dsBuilder/fixtures.py
		CONSTANTS(S)/GLOBAL(S):
			IMAGE_EXTENSIONS -> .test/dsBuilder/fixtures.py
			_repo_src -> .test/dsBuilder/fixtures.py

.test/fixtures:
	__init__.py

.test/fixtures/ipc:
	__init__.py
	payloads.py
		CLASSE(S):
			SmokePayload -> .test/fixtures/ipc/payloads.py

.test/kg_recorder:
	test_kg_recorder.py
		CLASSE(S):
			TestNormalizedCoordinates -> .test/kg_recorder/test_kg_recorder.py
			TestActionSerialization -> .test/kg_recorder/test_kg_recorder.py
			TestInputEventMessage -> .test/kg_recorder/test_kg_recorder.py
			TestRecordingControlMessage -> .test/kg_recorder/test_kg_recorder.py
			TestKGRecorderService -> .test/kg_recorder/test_kg_recorder.py
			TestWriterErrorHandling -> .test/kg_recorder/test_kg_recorder.py
			TestSessionRaceConditions -> .test/kg_recorder/test_kg_recorder.py
			TestFrameEncodingSkip -> .test/kg_recorder/test_kg_recorder.py
			TestGLCanvasCoordinateMapping -> .test/kg_recorder/test_kg_recorder.py
			TestJpegEncodingOffload -> .test/kg_recorder/test_kg_recorder.py
			TestRecordingOrder -> .test/kg_recorder/test_kg_recorder.py
			TestQueueOverflow -> .test/kg_recorder/test_kg_recorder.py
			TestKeyPressReleaseActions -> .test/kg_recorder/test_kg_recorder.py
			TestKeyMapping -> .test/kg_recorder/test_kg_recorder.py
			TestModifierStateMapping -> .test/kg_recorder/test_kg_recorder.py
			TestInputTimestampCapture -> .test/kg_recorder/test_kg_recorder.py
			TestInputEventTimestampRoundTrip -> .test/kg_recorder/test_kg_recorder.py
			TestTensorEventIngestion -> .test/kg_recorder/test_kg_recorder.py
			TestStopBoundary -> .test/kg_recorder/test_kg_recorder.py
			TestEventSerialization -> .test/kg_recorder/test_kg_recorder.py
			TestMP4Writer -> .test/kg_recorder/test_kg_recorder.py
			TestMP4WriterCloseResilience -> .test/kg_recorder/test_kg_recorder.py
			TestArtifactValidation -> .test/kg_recorder/test_kg_recorder.py
			TestStopSessionFullValidation -> .test/kg_recorder/test_kg_recorder.py
			TestPhase5InputHandling -> .test/kg_recorder/test_kg_recorder.py
			TestFrameEnqueueMP4 -> .test/kg_recorder/test_kg_recorder.py
			TestEventTimeline -> .test/kg_recorder/test_kg_recorder.py
			TestEventsJsonlAtomicWrite -> .test/kg_recorder/test_kg_recorder.py
			TestSessionLifecycle -> .test/kg_recorder/test_kg_recorder.py
			TestEndToEndDataset -> .test/kg_recorder/test_kg_recorder.py

.test/smoke/policy:
	test_classifier_split_balance.py
		FUNCTION(S):
			_build_fixture -> .test/smoke/policy/test_classifier_split_balance.py
			_cleanup -> .test/smoke/policy/test_classifier_split_balance.py
			test_original_train_and_validation_disjoint -> .test/smoke/policy/test_classifier_split_balance.py
			test_balanced_train_and_validation_disjoint -> .test/smoke/policy/test_classifier_split_balance.py
			test_every_class_has_train_and_validation -> .test/smoke/policy/test_classifier_split_balance.py
			test_class_with_two_images_splits_one_train_one_validation -> .test/smoke/policy/test_classifier_split_balance.py
			test_train_final_entry_and_no_validation_leakage -> .test/smoke/policy/test_classifier_split_balance.py
		CONSTANTS(S)/GLOBAL(S):
			DATA_LAB -> .test/smoke/policy/test_classifier_split_balance.py
			ASSETS_CLASSIFIER -> .test/smoke/policy/test_classifier_split_balance.py
			TEST_DATASET -> .test/smoke/policy/test_classifier_split_balance.py
			IMAGE_SIZE -> .test/smoke/policy/test_classifier_split_balance.py
			EPOCHS -> .test/smoke/policy/test_classifier_split_balance.py
			VALIDATION_RATIO -> .test/smoke/policy/test_classifier_split_balance.py
			SEED -> .test/smoke/policy/test_classifier_split_balance.py
			CLASS_ALPHA -> .test/smoke/policy/test_classifier_split_balance.py
			CLASS_BETA -> .test/smoke/policy/test_classifier_split_balance.py
			CLASS_GAMMA -> .test/smoke/policy/test_classifier_split_balance.py
	test_classifier_trainer_class_weights.py
		CLASSE(S):
			_CapturedCE -> .test/smoke/policy/test_classifier_trainer_class_weights.py
		FUNCTION(S):
			_build_fixture -> .test/smoke/policy/test_classifier_trainer_class_weights.py
			_cleanup -> .test/smoke/policy/test_classifier_trainer_class_weights.py
			test_resolve_class_weights_none_uniform -> .test/smoke/policy/test_classifier_trainer_class_weights.py
			test_resolve_class_weights_list_aligned -> .test/smoke/policy/test_classifier_trainer_class_weights.py
			test_resolve_class_weights_dict_keyed_by_name -> .test/smoke/policy/test_classifier_trainer_class_weights.py
			test_resolve_class_weights_validation -> .test/smoke/policy/test_classifier_trainer_class_weights.py
			_make_trainer -> .test/smoke/policy/test_classifier_trainer_class_weights.py
			test_train_wires_default_weight_none -> .test/smoke/policy/test_classifier_trainer_class_weights.py
			test_train_wires_override_class_weights_and_smoothing -> .test/smoke/policy/test_classifier_trainer_class_weights.py
		CONSTANTS(S)/GLOBAL(S):
			DATA_LAB -> .test/smoke/policy/test_classifier_trainer_class_weights.py
			ASSETS_CLASSIFIER -> .test/smoke/policy/test_classifier_trainer_class_weights.py
			TEST_DATASET -> .test/smoke/policy/test_classifier_trainer_class_weights.py
			IMAGE_SIZE -> .test/smoke/policy/test_classifier_trainer_class_weights.py
			EPOCHS -> .test/smoke/policy/test_classifier_trainer_class_weights.py
			CLASS_ALPHA -> .test/smoke/policy/test_classifier_trainer_class_weights.py
			CLASS_BETA -> .test/smoke/policy/test_classifier_trainer_class_weights.py
	test_game_object_core_images.py
		FUNCTION(S):
			processImage -> .test/smoke/policy/test_game_object_core_images.py
			main -> .test/smoke/policy/test_game_object_core_images.py
		CONSTANTS(S)/GLOBAL(S):
			IMAGE_DIR -> .test/smoke/policy/test_game_object_core_images.py
			OUTPUT_DIR -> .test/smoke/policy/test_game_object_core_images.py
			IMAGE_EXTENSIONS -> .test/smoke/policy/test_game_object_core_images.py
			TARGET_WIDTH -> .test/smoke/policy/test_game_object_core_images.py
			TARGET_HEIGHT -> .test/smoke/policy/test_game_object_core_images.py
			CONFIDENCE_THRESHOLD -> .test/smoke/policy/test_game_object_core_images.py
			IOU_THRESHOLD -> .test/smoke/policy/test_game_object_core_images.py

.test/streamer_throttle:
	test_streamer_throttle.py
		CLASSE(S):
			TestCacheManagerCapacityFloor -> .test/streamer_throttle/test_streamer_throttle.py
			TestStreamerProxyNonBlockingHandler -> .test/streamer_throttle/test_streamer_throttle.py
			TestStreamerProxyProcessFrame -> .test/streamer_throttle/test_streamer_throttle.py
			TestKGRecorderFrameOwnership -> .test/streamer_throttle/test_streamer_throttle.py
			TestLetterBoxBatchDim -> .test/streamer_throttle/test_streamer_throttle.py
			TestGameObjectCoreInferBatchDim -> .test/streamer_throttle/test_streamer_throttle.py
			TestTensorClientPreSizedCapacity -> .test/streamer_throttle/test_streamer_throttle.py

.test/ui/pages:
	test_dsbuilder_classifier_merge.py
		FUNCTION(S):
			_merge_manifest -> .test/ui/pages/test_dsbuilder_classifier_merge.py
			_write_ann -> .test/ui/pages/test_dsbuilder_classifier_merge.py
			test_parse_single_line -> .test/ui/pages/test_dsbuilder_classifier_merge.py
			test_parse_multiple_lines -> .test/ui/pages/test_dsbuilder_classifier_merge.py
			test_parse_skips_blank_lines -> .test/ui/pages/test_dsbuilder_classifier_merge.py
			test_parse_malformed_raises_with_file_and_line -> .test/ui/pages/test_dsbuilder_classifier_merge.py
			test_parse_nonfloat_raises_with_file_and_line -> .test/ui/pages/test_dsbuilder_classifier_merge.py
			test_merge_no_annotation_still_processes_image -> .test/ui/pages/test_dsbuilder_classifier_merge.py
			test_merge_one_line_adds_one_region -> .test/ui/pages/test_dsbuilder_classifier_merge.py
			test_merge_multiple_lines_adds_every_unseen_region -> .test/ui/pages/test_dsbuilder_classifier_merge.py
			test_merge_existing_region_not_duplicated -> .test/ui/pages/test_dsbuilder_classifier_merge.py
			test_merge_equal_dimensions_different_position_kept_distinct -> .test/ui/pages/test_dsbuilder_classifier_merge.py
			test_merge_existing_survive_subsequent_run -> .test/ui/pages/test_dsbuilder_classifier_merge.py
			test_merge_schema_retained -> .test/ui/pages/test_dsbuilder_classifier_merge.py
			test_merge_class_id_not_included -> .test/ui/pages/test_dsbuilder_classifier_merge.py
		CONSTANTS(S)/GLOBAL(S):
			REPO_ROOT -> .test/ui/pages/test_dsbuilder_classifier_merge.py

config/emitter:
	sizeBitrateMap.py

src:
	__monkeyPatch.py
	main.py
		FUNCTION(S):
			_program -> src/main.py
			program -> src/main.py
		CONSTANTS(S)/GLOBAL(S):
			LOG_LEVEL -> src/main.py
	poc.py

src/eNuts/UI/navigation:
	__init__.py
	__menuBuilder.py
		FUNCTION(S):
			setPageKey -> src/eNuts/UI/navigation/__menuBuilder.py
			pageKeyOf -> src/eNuts/UI/navigation/__menuBuilder.py
			_iconOf -> src/eNuts/UI/navigation/__menuBuilder.py
			_addEntry -> src/eNuts/UI/navigation/__menuBuilder.py
			buildSideBarMenu -> src/eNuts/UI/navigation/__menuBuilder.py
		CONSTANTS(S)/GLOBAL(S):
			G_PAGE_KEY_PROP -> src/eNuts/UI/navigation/__menuBuilder.py
	__navigation.py
		Documentation: .docs/eNuts/UI/navigation/navigation.md
		FUNCTION(S):
			resolvePageClass -> src/eNuts/UI/navigation/__navigation.py
			buildBlankPage -> src/eNuts/UI/navigation/__navigation.py
			_flattenEntries -> src/eNuts/UI/navigation/__navigation.py
			instantiatePage -> src/eNuts/UI/navigation/__navigation.py
			buildNavigationPages -> src/eNuts/UI/navigation/__navigation.py
		CONSTANTS(S)/GLOBAL(S):
			C_DEFAULT_PAGE_TYPE -> src/eNuts/UI/navigation/__navigation.py
			PAGE_AND_MENU -> src/eNuts/UI/navigation/__navigation.py
	__pageKeys.py
		Documentation: .docs/eNuts/UI/navigation/pageKeys.md
		FUNCTION(S):
			devicePageKeyFromId -> src/eNuts/UI/navigation/__pageKeys.py
			devicePageKey -> src/eNuts/UI/navigation/__pageKeys.py
			serialFromPageKey -> src/eNuts/UI/navigation/__pageKeys.py
		CONSTANTS(S)/GLOBAL(S):
			PAGE_DASHBOARD -> src/eNuts/UI/navigation/__pageKeys.py
			PAGE_DEVICES -> src/eNuts/UI/navigation/__pageKeys.py
			PAGE_TOOLS -> src/eNuts/UI/navigation/__pageKeys.py
			PAGE_TRAINING -> src/eNuts/UI/navigation/__pageKeys.py
			PAGE_DS_BUILDER -> src/eNuts/UI/navigation/__pageKeys.py
			PAGE_KG_RECORDER -> src/eNuts/UI/navigation/__pageKeys.py
			PAGE_SETTINGS -> src/eNuts/UI/navigation/__pageKeys.py
			G_DEVICE_KEY_PREFIX -> src/eNuts/UI/navigation/__pageKeys.py
			G_DEVICE_NONE -> src/eNuts/UI/navigation/__pageKeys.py

src/eNuts/UI/pages:
	__dsBuilder.py
		CLASSE(S):
			DSBuilder -> src/eNuts/UI/pages/__dsBuilder.py
	__eNutsPageBase.py
		CLASSE(S):
			ENUTSPageBase -> src/eNuts/UI/pages/__eNutsPageBase.py
	__init__.py
	__kgRecorder.py
		CLASSE(S):
			KGRecorder -> src/eNuts/UI/pages/__kgRecorder.py
		CONSTANTS(S)/GLOBAL(S):
			_CFG_PERSIST_DEVICE -> src/eNuts/UI/pages/__kgRecorder.py
	__training.py
		CLASSE(S):
			_ProgressBridge -> src/eNuts/UI/pages/__training.py
			Training -> src/eNuts/UI/pages/__training.py

src/eNuts/UI/pages/exceptions:
	__exceptions.py
		CLASSE(S):
			DatasetBuilderError -> src/eNuts/UI/pages/exceptions/__exceptions.py
			ManifestError -> src/eNuts/UI/pages/exceptions/__exceptions.py
	__init__.py

src/eNuts/UI/pages/utility:
	__const.py
		CONSTANTS(S)/GLOBAL(S):
			WORKING_DIR -> src/eNuts/UI/pages/utility/__const.py
			DATA_ROOT -> src/eNuts/UI/pages/utility/__const.py
			DATA_SRC -> src/eNuts/UI/pages/utility/__const.py
			DATA_DST -> src/eNuts/UI/pages/utility/__const.py
			IMAGE_EXTENSIONS -> src/eNuts/UI/pages/utility/__const.py
			MANIFEST_SCHEMA_PATH -> src/eNuts/UI/pages/utility/__const.py
			SUPPORTED_IMAGE_EXTENSIONS -> src/eNuts/UI/pages/utility/__const.py
			ANNOTATION_PREFIXES -> src/eNuts/UI/pages/utility/__const.py
			IMAGE_KEY_FMT -> src/eNuts/UI/pages/utility/__const.py
			MODEL_KEY_FMT -> src/eNuts/UI/pages/utility/__const.py
			DEF_ROW_MARGINS -> src/eNuts/UI/pages/utility/__const.py
			DEF_LAYOUT_SPACING -> src/eNuts/UI/pages/utility/__const.py
			PATH_DATASET -> src/eNuts/UI/pages/utility/__const.py
			ROW_HEIGHT -> src/eNuts/UI/pages/utility/__const.py
			MODELS -> src/eNuts/UI/pages/utility/__const.py
			SET_MODEL_KEY -> src/eNuts/UI/pages/utility/__const.py
	__dsBuilderCore.py
		CLASSE(S):
			DSBuilderCore -> src/eNuts/UI/pages/utility/__dsBuilderCore.py
	__dsManifest.py
		FUNCTION(S):
			loadManifest -> src/eNuts/UI/pages/utility/__dsManifest.py
			saveManifest -> src/eNuts/UI/pages/utility/__dsManifest.py
			_writeJSON -> src/eNuts/UI/pages/utility/__dsManifest.py
			_readJSON -> src/eNuts/UI/pages/utility/__dsManifest.py
		CONSTANTS(S)/GLOBAL(S):
			_SCHEMA_VERSION -> src/eNuts/UI/pages/utility/__dsManifest.py
	__init__.py
	__models.py
		FUNCTION(S):
			getModels -> src/eNuts/UI/pages/utility/__models.py
			getDatasetCombo -> src/eNuts/UI/pages/utility/__models.py
			getGenerateButton -> src/eNuts/UI/pages/utility/__models.py
			_getOnBTNClicked -> src/eNuts/UI/pages/utility/__models.py
			_getLoggers -> src/eNuts/UI/pages/utility/__models.py
			_getOnRadClicked -> src/eNuts/UI/pages/utility/__models.py
			_getModelsFunction -> src/eNuts/UI/pages/utility/__models.py
			_generateDetector -> src/eNuts/UI/pages/utility/__models.py
			_generateClassifier -> src/eNuts/UI/pages/utility/__models.py
		CONSTANTS(S)/GLOBAL(S):
			LEVEL_COLORS -> src/eNuts/UI/pages/utility/__models.py
			_GENERATION_TASKS -> src/eNuts/UI/pages/utility/__models.py
	__utility.py
		FUNCTION(S):
			discoverClassifierFiles -> src/eNuts/UI/pages/utility/__utility.py

src/eNuts/UI/widgets:
	__init__.py

src/eNuts/UI/widgets/spinners:
	__evolvingNeuralBrain.py
		CLASSE(S):
			_BrainBakeWorker -> src/eNuts/UI/widgets/spinners/__evolvingNeuralBrain.py
			EvolvingNeuralBrain -> src/eNuts/UI/widgets/spinners/__evolvingNeuralBrain.py
		FUNCTION(S):
			_hash01 -> src/eNuts/UI/widgets/spinners/__evolvingNeuralBrain.py
			_brainPoint -> src/eNuts/UI/widgets/spinners/__evolvingNeuralBrain.py
	__evolvingNeuralOrb.py
		CLASSE(S):
			_MeshBakeWorker -> src/eNuts/UI/widgets/spinners/__evolvingNeuralOrb.py
			EvolvingNeuralOrb -> src/eNuts/UI/widgets/spinners/__evolvingNeuralOrb.py
		FUNCTION(S):
			_spherePoint -> src/eNuts/UI/widgets/spinners/__evolvingNeuralOrb.py
	__init__.py
	__revolvingNeuralOrb.py
		CLASSE(S):
			RevolvingNeuralOrb -> src/eNuts/UI/widgets/spinners/__revolvingNeuralOrb.py

src/eNuts/UI/windows:
	__init__.py
	__mainWindow.py
		CLASSE(S):
			ENUTSWindow -> src/eNuts/UI/windows/__mainWindow.py

src/eNuts/application:
	__ENUTSServices.py
		Documentation: .docs/eNuts/application/ENUTSServices.md
		CLASSE(S):
			eNutsServices -> src/eNuts/application/__ENUTSServices.py
		CONSTANTS(S)/GLOBAL(S):
			CLIENT_DEVICE_MANAGER -> src/eNuts/application/__ENUTSServices.py
			CLIENT_TENSOR_SERVER -> src/eNuts/application/__ENUTSServices.py
	__applicationInformation.py
		CLASSE(S):
			ApplicationInformation -> src/eNuts/application/__applicationInformation.py
	__eNutsApplications.py
		CLASSE(S):
			eNutsApplication -> src/eNuts/application/__eNutsApplications.py
		CONSTANTS(S)/GLOBAL(S):
			CONFIG_DIR -> src/eNuts/application/__eNutsApplications.py
	__init__.py
	__shell.py
		CLASSE(S):
			Shell -> src/eNuts/application/__shell.py

src/eNuts/application/theme:
	__init__.py
	__theme.py
		FUNCTION(S):
			loadStyles -> src/eNuts/application/theme/__theme.py
			_loadPalette -> src/eNuts/application/theme/__theme.py
			loadStyle -> src/eNuts/application/theme/__theme.py
		CONSTANTS(S)/GLOBAL(S):
			C_QSS_DIR -> src/eNuts/application/theme/__theme.py
			C_QSS_EXTS -> src/eNuts/application/theme/__theme.py

src/eNuts/application/workspace:
	__init__.py
	__utilities.py
		FUNCTION(S):
			newMenu -> src/eNuts/application/workspace/__utilities.py
			instantiatePage -> src/eNuts/application/workspace/__utilities.py
	__workSpace.py
		CLASSE(S):
			WorkSpace -> src/eNuts/application/workspace/__workSpace.py
		CONSTANTS(S)/GLOBAL(S):
			C_SIDEBAR_ANIMATION_TYPE -> src/eNuts/application/workspace/__workSpace.py
			C_SIDEBAR_ANIMATION_MS -> src/eNuts/application/workspace/__workSpace.py
			C_ON_FRAME -> src/eNuts/application/workspace/__workSpace.py
			ENUTS_MENU_PATH -> src/eNuts/application/workspace/__workSpace.py
			MENU_DATA_KEY -> src/eNuts/application/workspace/__workSpace.py
			StyleBackground -> src/eNuts/application/workspace/__workSpace.py

src/eNuts/apps:
	main.py
		FUNCTION(S):
			main -> src/eNuts/apps/main.py
			program -> src/eNuts/apps/main.py
	mainX.py
		FUNCTION(S):
			main -> src/eNuts/apps/mainX.py
			program -> src/eNuts/apps/mainX.py

src/eNuts/configuration:
	__eNutsConfiguration.py
		CLASSE(S):
			eNutsConfiguration -> src/eNuts/configuration/__eNutsConfiguration.py
		CONSTANTS(S)/GLOBAL(S):
			CONFIG_PATH -> src/eNuts/configuration/__eNutsConfiguration.py
	__information.py
		CLASSE(S):
			ApplicationInformation -> src/eNuts/configuration/__information.py
	__init__.py

src/eNuts/data:
	__eNutsMenu.py
		CLASSE(S):
			ENUTSMenu -> src/eNuts/data/__eNutsMenu.py
	__init__.py
	__menuDefinition.py
		CLASSE(S):
			MenuDefinition -> src/eNuts/data/__menuDefinition.py

src/eNuts/services/recorder:
	__init__.py
	__kgRecorderService.py
		Documentation: .docs/eNuts/services/recorder/kgRecorderService.md
		CLASSE(S):
			eKGRecordingSessionState -> src/eNuts/services/recorder/__kgRecorderService.py
			MP4Writer -> src/eNuts/services/recorder/__kgRecorderService.py
			KGRecordingSessionConfig -> src/eNuts/services/recorder/__kgRecorderService.py
			KGRecordingSessionMeta -> src/eNuts/services/recorder/__kgRecorderService.py
			KGRecordingSession -> src/eNuts/services/recorder/__kgRecorderService.py
			KGRecorderService -> src/eNuts/services/recorder/__kgRecorderService.py
		FUNCTION(S):
			_write_events_jsonl_sync -> src/eNuts/services/recorder/__kgRecorderService.py
			_write_meta_sync -> src/eNuts/services/recorder/__kgRecorderService.py

src/eNuts/services/relays/deviceDiscovery:
	__deviceDiscovery.py
		CLASSE(S):
			DeviceDiscovery -> src/eNuts/services/relays/deviceDiscovery/__deviceDiscovery.py
		CONSTANTS(S)/GLOBAL(S):
			_POLL_INTERVAL -> src/eNuts/services/relays/deviceDiscovery/__deviceDiscovery.py
			_TASK_DISCOVERY -> src/eNuts/services/relays/deviceDiscovery/__deviceDiscovery.py
	__deviceManager.py
		CLASSE(S):
			DeviceManager -> src/eNuts/services/relays/deviceDiscovery/__deviceManager.py
	__init__.py

src/eNuts/services/relays/relayTemplate:
	__clienTemplate.py
		CLASSE(S):
			templateClient -> src/eNuts/services/relays/relayTemplate/__clienTemplate.py
	__init__.py
	__proxyTemplate.py
		CLASSE(S):
			proxyTemplate -> src/eNuts/services/relays/relayTemplate/__proxyTemplate.py

src/eNuts/services/relays/streamer:
	__exceptions.py
		CLASSE(S):
			DeviceUnavailableException -> src/eNuts/services/relays/streamer/__exceptions.py
			SCRCPYPushException -> src/eNuts/services/relays/streamer/__exceptions.py
			SCRCPYStreamException -> src/eNuts/services/relays/streamer/__exceptions.py
			SCRCPYServerDepoymentException -> src/eNuts/services/relays/streamer/__exceptions.py
	__init__.py
	__scrcpyUtils.py
		FUNCTION(S):
			deployServer -> src/eNuts/services/relays/streamer/__scrcpyUtils.py
			pushSCRCPYServer -> src/eNuts/services/relays/streamer/__scrcpyUtils.py
			isSCRCPYServerDeployed -> src/eNuts/services/relays/streamer/__scrcpyUtils.py
			getSCRCPYADBSocket -> src/eNuts/services/relays/streamer/__scrcpyUtils.py
	__streamer.py
		Documentation: .docs/eNuts/services/relays/streamer/streamer.md
		CLASSE(S):
			Streamer -> src/eNuts/services/relays/streamer/__streamer.py
		CONSTANTS(S)/GLOBAL(S):
			C_METADATA_TIMEOUT_S -> src/eNuts/services/relays/streamer/__streamer.py
			C_ACTION_QUEUE_MAXSIZE -> src/eNuts/services/relays/streamer/__streamer.py
	__streamerProxy.py
		CLASSE(S):
			StreamerProxy -> src/eNuts/services/relays/streamer/__streamerProxy.py

src/eNuts/services/relays/tensorService:
	__init__.py
	__tensorClient.py
		CLASSE(S):
			TensorServerClient -> src/eNuts/services/relays/tensorService/__tensorClient.py
	__tensorProxy.py
		CLASSE(S):
			TensorServerProxy -> src/eNuts/services/relays/tensorService/__tensorProxy.py

src/eNuts/services/serviceMessasges/deviceDiscovery:
	__deviceDiscoveryStarted.py
		CLASSE(S):
			DeviceDiscoveryStarted -> src/eNuts/services/serviceMessasges/deviceDiscovery/__deviceDiscoveryStarted.py
	__deviceDiscoveryStopped.py
		CLASSE(S):
			DeviceDiscoveryStopped -> src/eNuts/services/serviceMessasges/deviceDiscovery/__deviceDiscoveryStopped.py
	__deviceListInitialized.py
		CLASSE(S):
			DeviceListInitialized -> src/eNuts/services/serviceMessasges/deviceDiscovery/__deviceListInitialized.py
	__deviceMessage.py
		CLASSE(S):
			_deviceUpdate -> src/eNuts/services/serviceMessasges/deviceDiscovery/__deviceMessage.py
			DeviceAdded -> src/eNuts/services/serviceMessasges/deviceDiscovery/__deviceMessage.py
			DeviceRemoved -> src/eNuts/services/serviceMessasges/deviceDiscovery/__deviceMessage.py
	__init__.py

src/eNuts/services/serviceMessasges/streamer:
	__deviceStreamInitialized.py
		CLASSE(S):
			DeviceStreamInitialized -> src/eNuts/services/serviceMessasges/streamer/__deviceStreamInitialized.py
	__deviceStreamStarted.py
		CLASSE(S):
			DeviceStreamStarted -> src/eNuts/services/serviceMessasges/streamer/__deviceStreamStarted.py
	__deviceStreamStopped.py
		CLASSE(S):
			DeviceStreamStopped -> src/eNuts/services/serviceMessasges/streamer/__deviceStreamStopped.py
	__init__.py
	__inputEvent.py
		CLASSE(S):
			InputEvent -> src/eNuts/services/serviceMessasges/streamer/__inputEvent.py
	__recordingControl.py
		CLASSE(S):
			RecordingControl -> src/eNuts/services/serviceMessasges/streamer/__recordingControl.py
			RecordingControlAck -> src/eNuts/services/serviceMessasges/streamer/__recordingControl.py

src/eNuts/services/serviceMessasges/tensor:
	__finishedDecoding.py
		CLASSE(S):
			FinishedDecoding -> src/eNuts/services/serviceMessasges/tensor/__finishedDecoding.py
	__init__.py

src/eNuts/types:
	__init__.py
	__misc.py
	__recoderState.py
		CLASSE(S):
			eRecorderState -> src/eNuts/types/__recoderState.py

src/eNuts/types/interface/UI/windows:
	__init__.py
	__mainWindow.py
		CLASSE(S):
			iENUTSWindow -> src/eNuts/types/interface/UI/windows/__mainWindow.py

src/eNuts/types/interface/application:
	__ENUTSServices.py
		CLASSE(S):
			iENUTSServices -> src/eNuts/types/interface/application/__ENUTSServices.py
	__applicationInformation.py
		CLASSE(S):
			iApplicationInformation -> src/eNuts/types/interface/application/__applicationInformation.py
	__init__.py
	__shell.py
		CLASSE(S):
			iShell -> src/eNuts/types/interface/application/__shell.py

src/eNuts/types/interface/configuration:
	__eNutsConfiguration.py
		CLASSE(S):
			iENUTSConfiguration -> src/eNuts/types/interface/configuration/__eNutsConfiguration.py
	__init__.py

src/eNuts/types/interface/data:
	__enutsMenu.py
		CLASSE(S):
			iENUTSMenu -> src/eNuts/types/interface/data/__enutsMenu.py
	__init__.py
	__menuDefinition.py
		CLASSE(S):
			iMenuDefinition -> src/eNuts/types/interface/data/__menuDefinition.py

src/eNuts/types/interface/services:
	__deviceManager.py
		CLASSE(S):
			iDeviceManager -> src/eNuts/types/interface/services/__deviceManager.py
	__init__.py
	__streamer.py
		CLASSE(S):
			iStreamer -> src/eNuts/types/interface/services/__streamer.py
	__tensorProxy.py
		CLASSE(S):
			iTensorServerProxy -> src/eNuts/types/interface/services/__tensorProxy.py

src/fluxCore:
	__init__.py

src/fluxCore/action:
	__action.py
		CLASSE(S):
			Action -> src/fluxCore/action/__action.py
		CONSTANTS(S)/GLOBAL(S):
			DEVICE_MINIMUM_WAIT -> src/fluxCore/action/__action.py
	__init__.py

src/fluxCore/action/android:
	__androidAction.py
		CLASSE(S):
			AndroidAction -> src/fluxCore/action/android/__androidAction.py
	__const.py
		CONSTANTS(S)/GLOBAL(S):
			PRESSURE_MAX -> src/fluxCore/action/android/__const.py
			PRESSURE_MIN -> src/fluxCore/action/android/__const.py
			PRIMARY_BUTTON -> src/fluxCore/action/android/__const.py
			DEFAULT_FINGER_ID -> src/fluxCore/action/android/__const.py
	__init__.py

src/fluxCore/action/android/enums:
	__eCommands.py
		CLASSE(S):
			eCommandType -> src/fluxCore/action/android/enums/__eCommands.py
	__eKeyCode.py
		CLASSE(S):
			eKeyCode -> src/fluxCore/action/android/enums/__eKeyCode.py
	__eKeyState.py
		CLASSE(S):
			eKeyState -> src/fluxCore/action/android/enums/__eKeyState.py
	__eMetaState.py
		CLASSE(S):
			eMetaState -> src/fluxCore/action/android/enums/__eMetaState.py
	__ePanelCommand.py
		CLASSE(S):
			ePanelCommand -> src/fluxCore/action/android/enums/__ePanelCommand.py
	__ePowerMode.py
		CLASSE(S):
			ePowerMode -> src/fluxCore/action/android/enums/__ePowerMode.py
	__init__.py

src/fluxCore/action/android/gesture:
	__init__.py
	__tap.py
		CLASSE(S):
			Tap -> src/fluxCore/action/android/gesture/__tap.py
	__touch.py
		CLASSE(S):
			Touch -> src/fluxCore/action/android/gesture/__touch.py

src/fluxCore/action/android/injectKey:
	__init__.py
	__injectKey.py
		CLASSE(S):
			InjectKey -> src/fluxCore/action/android/injectKey/__injectKey.py
	__injectKeyBase.py
		CLASSE(S):
			InjectKeyBase -> src/fluxCore/action/android/injectKey/__injectKeyBase.py
	__injectKeyPress.py
		CLASSE(S):
			InjectKeyPress -> src/fluxCore/action/android/injectKey/__injectKeyPress.py
	__injectKeyRelease.py
		CLASSE(S):
			InjectKeyRelease -> src/fluxCore/action/android/injectKey/__injectKeyRelease.py

src/fluxCore/configurations:
	__init__.py

src/fluxCore/configurations/frameRing:
	__decodeCapacity.py
		CLASSE(S):
			DecodeCapacity -> src/fluxCore/configurations/frameRing/__decodeCapacity.py
	__frameRing.py
		CLASSE(S):
			FrameRingConfiguration -> src/fluxCore/configurations/frameRing/__frameRing.py
	__init__.py

src/fluxCore/configurations/scrcpy:
	__SCRCPYConfig.py
		CLASSE(S):
			SCRCPYConfig -> src/fluxCore/configurations/scrcpy/__SCRCPYConfig.py
	__init__.py

src/fluxCore/device:
	__device.py
		Documentation: .docs/fluxCore/device/device.md
		CLASSE(S):
			Device -> src/fluxCore/device/__device.py
	__init__.py
	__scrcpy.py
		CLASSE(S):
			SCRCPY -> src/fluxCore/device/__scrcpy.py

src/fluxCore/emitters:
	__SCRCPYEmitter.py
		CLASSE(S):
			SCRCPYEmitter -> src/fluxCore/emitters/__SCRCPYEmitter.py
		CONSTANTS(S)/GLOBAL(S):
			C_METADATA_TIMEOUT_S -> src/fluxCore/emitters/__SCRCPYEmitter.py
	__init__.py

src/fluxCore/geometry:
	__circle.py
		CLASSE(S):
			Circle -> src/fluxCore/geometry/__circle.py
	__init__.py
	__point.py
		CLASSE(S):
			Point -> src/fluxCore/geometry/__point.py
	__rectangle.py
		CLASSE(S):
			Rectangle -> src/fluxCore/geometry/__rectangle.py

src/fluxCore/globals:
	scrcpy.py
		CONSTANTS(S)/GLOBAL(S):
			G_SCRCPY_JAR_NAME -> src/fluxCore/globals/scrcpy.py
			G_SCRCPY_SERVER_PATH -> src/fluxCore/globals/scrcpy.py
			G_SCRCPY_ANDROID_PATH -> src/fluxCore/globals/scrcpy.py
			G_SCRCPY_MAX_SIZE -> src/fluxCore/globals/scrcpy.py
			G_SCRCPY_MAX_FPS -> src/fluxCore/globals/scrcpy.py
			G_SCRCPY_BITRATEMAP -> src/fluxCore/globals/scrcpy.py

src/fluxCore/packets:
	__AVConversion.py
		FUNCTION(S):
			ToCUDATensor -> src/fluxCore/packets/__AVConversion.py
			toNDArray -> src/fluxCore/packets/__AVConversion.py
			toPILImage -> src/fluxCore/packets/__AVConversion.py
			toQImage -> src/fluxCore/packets/__AVConversion.py
			_CPUFrameToCUDATensor -> src/fluxCore/packets/__AVConversion.py
			_GPUFrameToCUDATensor -> src/fluxCore/packets/__AVConversion.py
			_isHWFrame -> src/fluxCore/packets/__AVConversion.py
		CONSTANTS(S)/GLOBAL(S):
			IMAGE_FORMAT_MAP -> src/fluxCore/packets/__AVConversion.py
	__imagePacket.py
		CLASSE(S):
			ImagePacket -> src/fluxCore/packets/__imagePacket.py
		CONSTANTS(S)/GLOBAL(S):
			GPU_REGISTER -> src/fluxCore/packets/__imagePacket.py
	__init__.py
	__packet.py
		CLASSE(S):
			Packet -> src/fluxCore/packets/__packet.py

src/fluxCore/policy:
	__boundingBox.py
		CLASSE(S):
			BoundingBox -> src/fluxCore/policy/__boundingBox.py
	__boundingBoxes.py
		CLASSE(S):
			BoundingBoxes -> src/fluxCore/policy/__boundingBoxes.py
	__policyOption.py
		CLASSE(S):
			PolicyOptions -> src/fluxCore/policy/__policyOption.py
	__utilities.py
		FUNCTION(S):
			getFeatureDimension -> src/fluxCore/policy/__utilities.py
			buildBackbone -> src/fluxCore/policy/__utilities.py
		CONSTANTS(S)/GLOBAL(S):
			G_DEFAULT_EMBEDDING_DIMENSION -> src/fluxCore/policy/__utilities.py
			G_DEFAULT_FREEZE_BACKBONE -> src/fluxCore/policy/__utilities.py
			G_DEFAULT_SPATIAL_OUTPUT_DIMENSION -> src/fluxCore/policy/__utilities.py
			G_NORMALIZE_MEAN -> src/fluxCore/policy/__utilities.py
			G_NORMALIZE_STD -> src/fluxCore/policy/__utilities.py
			G_DEFAULT_IMAGE_RESIZE -> src/fluxCore/policy/__utilities.py
			G_PARAM_DIM -> src/fluxCore/policy/__utilities.py
			G_DEFAULT_STACK_SIZE -> src/fluxCore/policy/__utilities.py
			G_DEFAULT_FEATURE_DIMENSION -> src/fluxCore/policy/__utilities.py

src/fluxCore/policy/classifier:
	__classifier.py
		CLASSE(S):
			Classifier -> src/fluxCore/policy/classifier/__classifier.py
	__dataset.py
		CLASSE(S):
			JCDataset -> src/fluxCore/policy/classifier/__dataset.py
		FUNCTION(S):
			randomBrightness -> src/fluxCore/policy/classifier/__dataset.py
			defaultTrainTransform -> src/fluxCore/policy/classifier/__dataset.py
	__init__.py
	__model.py
		CLASSE(S):
			Model -> src/fluxCore/policy/classifier/__model.py
	__trainer.py
		CLASSE(S):
			Trainer -> src/fluxCore/policy/classifier/__trainer.py
	__utilities.py
		FUNCTION(S):
			collateBatch -> src/fluxCore/policy/classifier/__utilities.py
		CONSTANTS(S)/GLOBAL(S):
			IMAGE_SIZE -> src/fluxCore/policy/classifier/__utilities.py
			INPUT_CHANNELS -> src/fluxCore/policy/classifier/__utilities.py
			FEATURE_DIMENSION -> src/fluxCore/policy/classifier/__utilities.py
			BATCH_SIZE -> src/fluxCore/policy/classifier/__utilities.py
			LEARNING_RATE -> src/fluxCore/policy/classifier/__utilities.py
			VALIDATION_RATIO -> src/fluxCore/policy/classifier/__utilities.py
			ID_VERSION -> src/fluxCore/policy/classifier/__utilities.py
			ID_MODELSTATE -> src/fluxCore/policy/classifier/__utilities.py
			ID_CLASSES -> src/fluxCore/policy/classifier/__utilities.py
			ID_OPTIONS -> src/fluxCore/policy/classifier/__utilities.py
			ID_IMAGE_SIZE -> src/fluxCore/policy/classifier/__utilities.py
			ID_INPUT_CHANNELS -> src/fluxCore/policy/classifier/__utilities.py
			ID_COLOR_SPACE -> src/fluxCore/policy/classifier/__utilities.py
			ID_NORMALIZATION -> src/fluxCore/policy/classifier/__utilities.py

src/fluxCore/policy/descreteContinues:
	__dcPolicy.py
		CLASSE(S):
			DCPolicy -> src/fluxCore/policy/descreteContinues/__dcPolicy.py
	__dcPolicyCore.py
		CLASSE(S):
			DCPolicyCore -> src/fluxCore/policy/descreteContinues/__dcPolicyCore.py
	__init__.py
	__policyOption.py
		CLASSE(S):
			PolicyOptions -> src/fluxCore/policy/descreteContinues/__policyOption.py
	__utilities.py
		FUNCTION(S):
			getFeatureDimension -> src/fluxCore/policy/descreteContinues/__utilities.py
			buildBackbone -> src/fluxCore/policy/descreteContinues/__utilities.py
		CONSTANTS(S)/GLOBAL(S):
			G_DEFAULT_EMBEDDING_DIMENSION -> src/fluxCore/policy/descreteContinues/__utilities.py
			G_DEFAULT_FREEZE_BACKBONE -> src/fluxCore/policy/descreteContinues/__utilities.py
			G_DEFAULT_SPATIAL_OUTPUT_DIMENSION -> src/fluxCore/policy/descreteContinues/__utilities.py
			G_NORMALIZE_MEAN -> src/fluxCore/policy/descreteContinues/__utilities.py
			G_NORMALIZE_STD -> src/fluxCore/policy/descreteContinues/__utilities.py
			G_DEFAULT_IMAGE_RESIZE -> src/fluxCore/policy/descreteContinues/__utilities.py
			G_PARAM_DIM -> src/fluxCore/policy/descreteContinues/__utilities.py
			G_DEFAULT_STACK_SIZE -> src/fluxCore/policy/descreteContinues/__utilities.py
			G_DEFAULT_FEATURE_DIMENSION -> src/fluxCore/policy/descreteContinues/__utilities.py

src/fluxCore/policy/gameObject:
	__dataset.py
		CLASSE(S):
			GameObjectDataset -> src/fluxCore/policy/gameObject/__dataset.py
	__gameObjectCore.py
		CLASSE(S):
			GameObjectCore -> src/fluxCore/policy/gameObject/__gameObjectCore.py
		CONSTANTS(S)/GLOBAL(S):
			DEFAULT_YOLO -> src/fluxCore/policy/gameObject/__gameObjectCore.py
	__inference.py
		CLASSE(S):
			Inference -> src/fluxCore/policy/gameObject/__inference.py
	__init__.py
	__trainer.py
		CLASSE(S):
			GameObjectTrainer -> src/fluxCore/policy/gameObject/__trainer.py
		CONSTANTS(S)/GLOBAL(S):
			TRAIN_FILENAME -> src/fluxCore/policy/gameObject/__trainer.py
			VAL_FILENAME -> src/fluxCore/policy/gameObject/__trainer.py
			DATA_YAML_FILENAME -> src/fluxCore/policy/gameObject/__trainer.py
			RUNS_DIRNAME -> src/fluxCore/policy/gameObject/__trainer.py
			DETECT_DIRNAME -> src/fluxCore/policy/gameObject/__trainer.py
			RUN_DIRNAME -> src/fluxCore/policy/gameObject/__trainer.py
			WEIGHTS_FILENAME -> src/fluxCore/policy/gameObject/__trainer.py
			RESULTS_FILENAME -> src/fluxCore/policy/gameObject/__trainer.py
	__utilities.py
		FUNCTION(S):
			collateBatch -> src/fluxCore/policy/gameObject/__utilities.py
		CONSTANTS(S)/GLOBAL(S):
			DEFAULT_IMAGE_WIDTH -> src/fluxCore/policy/gameObject/__utilities.py
			DEFAULT_IMAGE_HEIGHT -> src/fluxCore/policy/gameObject/__utilities.py
			DEFAULT_BATCH_SIZE -> src/fluxCore/policy/gameObject/__utilities.py
			DEFAULT_EPOCHS -> src/fluxCore/policy/gameObject/__utilities.py
			DEFAULT_LEARNING_RATE -> src/fluxCore/policy/gameObject/__utilities.py
			DEFAULT_VALIDATION_RATIO -> src/fluxCore/policy/gameObject/__utilities.py
			DEFAULT_SEED -> src/fluxCore/policy/gameObject/__utilities.py
			DEFAULT_CONFIDENCE -> src/fluxCore/policy/gameObject/__utilities.py
			ID_VERSION -> src/fluxCore/policy/gameObject/__utilities.py
			ID_MODELSTATE -> src/fluxCore/policy/gameObject/__utilities.py
			ID_CLASSES -> src/fluxCore/policy/gameObject/__utilities.py
			ID_IMAGE_SIZE -> src/fluxCore/policy/gameObject/__utilities.py
			ID_IMAGE_WIDTH -> src/fluxCore/policy/gameObject/__utilities.py
			ID_IMAGE_HEIGHT -> src/fluxCore/policy/gameObject/__utilities.py
			IMAGE_EXTENSIONS -> src/fluxCore/policy/gameObject/__utilities.py
			LABEL_EXTENSION -> src/fluxCore/policy/gameObject/__utilities.py
			CLASSES_FILENAME -> src/fluxCore/policy/gameObject/__utilities.py
			TRAIN_IMAGE_DIRNAME -> src/fluxCore/policy/gameObject/__utilities.py
			TRAIN_LABEL_DIRNAME -> src/fluxCore/policy/gameObject/__utilities.py

src/fluxCore/policy/transformers:
	__init__.py
	__letterBox.py
		FUNCTION(S):
			letterBox -> src/fluxCore/policy/transformers/__letterBox.py
	__transformer.py
		CLASSE(S):
			TransformMetadata -> src/fluxCore/policy/transformers/__transformer.py
			YOLOImageTransformer -> src/fluxCore/policy/transformers/__transformer.py

src/fluxCore/policy/vocabulary:
	__init__.py
	__intent.py
		CLASSE(S):
			Intent -> src/fluxCore/policy/vocabulary/__intent.py
	__vocabulary.py
		Documentation: .docs/fluxCore/policy/vocabulary/vocabulary.md
		CLASSE(S):
			Vocabulary -> src/fluxCore/policy/vocabulary/__vocabulary.py
	__vocabularyItem.py
		Documentation: .docs/fluxCore/policy/vocabulary/vocabularyItem.md
		CLASSE(S):
			VocabularyItem -> src/fluxCore/policy/vocabulary/__vocabularyItem.py

src/fluxCore/sockets:
	__controlSocket.py
		CLASSE(S):
			ControlSocket -> src/fluxCore/sockets/__controlSocket.py
	__init__.py
	__socket.py
		CLASSE(S):
			SocketBase -> src/fluxCore/sockets/__socket.py
	__videoSocket.py
		CLASSE(S):
			VideoSocket -> src/fluxCore/sockets/__videoSocket.py

src/fluxCore/stream:
	__deviceStream.py
		Documentation: .docs/fluxCore/stream/deviceStream.md
		CLASSE(S):
			LocalDeviceStream -> src/fluxCore/stream/__deviceStream.py
		CONSTANTS(S)/GLOBAL(S):
			C_ON_FRAME -> src/fluxCore/stream/__deviceStream.py
			C_ON_METADATA_UPDATE -> src/fluxCore/stream/__deviceStream.py
			C_ON_ERROR -> src/fluxCore/stream/__deviceStream.py
			C_ON_INITIALIZED -> src/fluxCore/stream/__deviceStream.py
			C_ON_STARTING -> src/fluxCore/stream/__deviceStream.py
			C_ON_STARTED -> src/fluxCore/stream/__deviceStream.py
			C_ON_STOPPING -> src/fluxCore/stream/__deviceStream.py
			C_ON_STOPPED -> src/fluxCore/stream/__deviceStream.py
			C_ON_PAUSED -> src/fluxCore/stream/__deviceStream.py
			C_ON_RESUMED -> src/fluxCore/stream/__deviceStream.py
			C_LIFECYCLE_EVENTS -> src/fluxCore/stream/__deviceStream.py
	__frameDecoder.py
		CLASSE(S):
			FrameDecoder -> src/fluxCore/stream/__frameDecoder.py
	__init__.py
	__ipcDeviceStream.py
		CLASSE(S):
			IpcDeviceStream -> src/fluxCore/stream/__ipcDeviceStream.py
	__presenter.py
		CLASSE(S):
			Presenter -> src/fluxCore/stream/__presenter.py
		CONSTANTS(S)/GLOBAL(S):
			C_DEFAULT_DISPLAY_FPS -> src/fluxCore/stream/__presenter.py
	__streamDevice.py
		CLASSE(S):
			LocalDeviceStream -> src/fluxCore/stream/__streamDevice.py
		CONSTANTS(S)/GLOBAL(S):
			C_ON_FRAME -> src/fluxCore/stream/__streamDevice.py
			C_ON_METADATA_UPDATE -> src/fluxCore/stream/__streamDevice.py
			C_ON_ERROR -> src/fluxCore/stream/__streamDevice.py
			C_ON_INITIALIZED -> src/fluxCore/stream/__streamDevice.py
			C_ON_STARTING -> src/fluxCore/stream/__streamDevice.py
			C_ON_STARTED -> src/fluxCore/stream/__streamDevice.py
			C_ON_STOPPING -> src/fluxCore/stream/__streamDevice.py
			C_ON_STOPPED -> src/fluxCore/stream/__streamDevice.py
			C_ON_PAUSED -> src/fluxCore/stream/__streamDevice.py
			C_ON_RESUMED -> src/fluxCore/stream/__streamDevice.py
			C_LIFECYCLE_EVENTS -> src/fluxCore/stream/__streamDevice.py
	__streamHelpers.py
		FUNCTION(S):
			validateRingSize -> src/fluxCore/stream/__streamHelpers.py
		CONSTANTS(S)/GLOBAL(S):
			C_DEFAULT_RING_SIZE -> src/fluxCore/stream/__streamHelpers.py
			C_RING_SIZES -> src/fluxCore/stream/__streamHelpers.py
			C_MIN_RING_SIZE -> src/fluxCore/stream/__streamHelpers.py

src/fluxCore/stream/frameBuffer:
	__bufferSlot.py
		CLASSE(S):
			BufferSlot -> src/fluxCore/stream/frameBuffer/__bufferSlot.py
	__frameBuffer.py
		Documentation: .docs/fluxCore/stream/frameBuffer/frameBuffer.md
		CLASSE(S):
			FrameBuffer -> src/fluxCore/stream/frameBuffer/__frameBuffer.py
	__frameBufferConfiguration.py
		CLASSE(S):
			FrameBufferConfiguration -> src/fluxCore/stream/frameBuffer/__frameBufferConfiguration.py
	__init__.py

src/fluxCore/stream/frameRing:
	__frameRing.py
		Documentation: .docs/fluxCore/stream/frameRing/frameRing.md
		CLASSE(S):
			FrameRing -> src/fluxCore/stream/frameRing/__frameRing.py
		CONSTANTS(S)/GLOBAL(S):
			C_DECODE_QUEUE_MINIMUM -> src/fluxCore/stream/frameRing/__frameRing.py
			C_DECODE_QUEUE_MAXIMUM -> src/fluxCore/stream/frameRing/__frameRing.py
			C_DECODE_QUEUE_SIZE -> src/fluxCore/stream/frameRing/__frameRing.py
			C_EVICT_PERCENT -> src/fluxCore/stream/frameRing/__frameRing.py
			C_RING_HIGH_WATERMARK -> src/fluxCore/stream/frameRing/__frameRing.py
			C_STOP_TOKEN -> src/fluxCore/stream/frameRing/__frameRing.py

src/fluxCore/stream/frameRing/slot:
	__init__.py
	__ringSlot.py
		Documentation: .docs/fluxCore/stream/frameRing/slot/ringSlot.md
		CLASSE(S):
			RingSlot -> src/fluxCore/stream/frameRing/slot/__ringSlot.py

src/fluxCore/types:
	__eDecodeFormat.py
		CLASSE(S):
			eDecodeFormat -> src/fluxCore/types/__eDecodeFormat.py
	__eSlotFlag.py
		CLASSE(S):
			eSlotFlag -> src/fluxCore/types/__eSlotFlag.py
	__eTimeDeltaFormat.py
		CLASSE(S):
			eTimeDeltaFormat -> src/fluxCore/types/__eTimeDeltaFormat.py
	__init__.py

src/fluxCore/types/interface/action:
	__actionMetadata.py
		CLASSE(S):
			iActionMetadata -> src/fluxCore/types/interface/action/__actionMetadata.py
		CONSTANTS(S)/GLOBAL(S):
			DEVICE_MINIMUM_WAIT -> src/fluxCore/types/interface/action/__actionMetadata.py
	__androidAction.py
		CLASSE(S):
			iAndroidAction -> src/fluxCore/types/interface/action/__androidAction.py
	__init__.py

src/fluxCore/types/interface/configuration/scrcpy:
	__SCRCPYConfig.py
		CLASSE(S):
			iSCRCPYConfig -> src/fluxCore/types/interface/configuration/scrcpy/__SCRCPYConfig.py
	__init__.py

src/fluxCore/types/interface/device:
	__device.py
		CLASSE(S):
			iDevice -> src/fluxCore/types/interface/device/__device.py
	__init__.py
	__scrcpy.py
		CLASSE(S):
			iSCRCPY -> src/fluxCore/types/interface/device/__scrcpy.py

src/fluxCore/types/interface/emitters:
	__SCRCPYEmitter.py
		CLASSE(S):
			iSCRCPYEmitter -> src/fluxCore/types/interface/emitters/__SCRCPYEmitter.py
	__emitter.py
		CLASSE(S):
			iEmitter -> src/fluxCore/types/interface/emitters/__emitter.py
	__init__.py

src/fluxCore/types/interface/geometry:
	__geoBase.py
		CLASSE(S):
			iGeometry -> src/fluxCore/types/interface/geometry/__geoBase.py
	__init__.py
	__point.py
		CLASSE(S):
			iPoint -> src/fluxCore/types/interface/geometry/__point.py

src/fluxCore/types/interface/packets:
	__imagePacket.py
		CLASSE(S):
			iImagePacket -> src/fluxCore/types/interface/packets/__imagePacket.py
	__init__.py
	__packet.py
		CLASSE(S):
			iPacket -> src/fluxCore/types/interface/packets/__packet.py

src/fluxCore/types/interface/policy:
	__init__.py
	__policy.py
		CLASSE(S):
			iPolicy -> src/fluxCore/types/interface/policy/__policy.py

src/fluxCore/types/interface/policy/boundingBoxes:
	__boundingBox.py
		CLASSE(S):
			iBoundingBox -> src/fluxCore/types/interface/policy/boundingBoxes/__boundingBox.py
	__boundingBoxes.py
		CLASSE(S):
			iBoundingBoxes -> src/fluxCore/types/interface/policy/boundingBoxes/__boundingBoxes.py
	__init__.py

src/fluxCore/types/interface/policy/gameObject:
	__detector.py
		CLASSE(S):
			iDetector -> src/fluxCore/types/interface/policy/gameObject/__detector.py
	__init__.py

src/fluxCore/types/interface/policy/vocabulary:
	__init__.py
	__vocabulary.py
		CLASSE(S):
			iVocabulary -> src/fluxCore/types/interface/policy/vocabulary/__vocabulary.py
	__vocabularyItem.py
		CLASSE(S):
			iVocabularyItem -> src/fluxCore/types/interface/policy/vocabulary/__vocabularyItem.py

src/fluxCore/types/interface/sockets:
	__controlSocket.py
		CLASSE(S):
			iControlSocket -> src/fluxCore/types/interface/sockets/__controlSocket.py
	__init__.py
	__socket.py
		CLASSE(S):
			iSocket -> src/fluxCore/types/interface/sockets/__socket.py
	__videoSocket.py
		CLASSE(S):
			iVideoSocket -> src/fluxCore/types/interface/sockets/__videoSocket.py

src/fluxCore/types/interface/stream:
	__frameConsumer.py
		CLASSE(S):
			iFrameConsumer -> src/fluxCore/types/interface/stream/__frameConsumer.py
	__frameView.py
		CLASSE(S):
			iFrameView -> src/fluxCore/types/interface/stream/__frameView.py

src/fluxCore/types/interface/stream/frameBuffer:
	__bufferSlot.py
		CLASSE(S):
			iBufferSlot -> src/fluxCore/types/interface/stream/frameBuffer/__bufferSlot.py
	__frameBuffer.py
		CLASSE(S):
			iFrameBuffer -> src/fluxCore/types/interface/stream/frameBuffer/__frameBuffer.py
	__init__.py

src/fluxCore/types/interface/stream/frameRing:
	__frameRing.py
		CLASSE(S):
			iFrameRing -> src/fluxCore/types/interface/stream/frameRing/__frameRing.py
	__init__.py

src/fluxCore/types/interface/stream/frameRing/slot:
	__init__.py
	__ringSlot.py
		CLASSE(S):
			iRingSlot -> src/fluxCore/types/interface/stream/frameRing/slot/__ringSlot.py

src/fluxCore/utilities:
	__adbutils.py
		FUNCTION(S):
			getADBDevice -> src/fluxCore/utilities/__adbutils.py
	__frame.py
		FUNCTION(S):
			_parseFrameHeader -> src/fluxCore/utilities/__frame.py
			ReadSingleFrame -> src/fluxCore/utilities/__frame.py
			AsyncReadSingleFrame -> src/fluxCore/utilities/__frame.py
		CONSTANTS(S)/GLOBAL(S):
			C_MAX_FRAME_BYTES -> src/fluxCore/utilities/__frame.py
			C_FLAG_CONFIG -> src/fluxCore/utilities/__frame.py
			C_FLAG_KEYFRAME -> src/fluxCore/utilities/__frame.py
			C_PTS_MASK -> src/fluxCore/utilities/__frame.py
	__init__.py
	__socket.py
		FUNCTION(S):
			ReadExact -> src/fluxCore/utilities/__socket.py
			AsyncReadExact -> src/fluxCore/utilities/__socket.py
			ReadAll -> src/fluxCore/utilities/__socket.py
			AsyncReadAll -> src/fluxCore/utilities/__socket.py
		CONSTANTS(S)/GLOBAL(S):
			C_RECV_CHUNK -> src/fluxCore/utilities/__socket.py
	__torch.py
		FUNCTION(S):
			getTorchDevice -> src/fluxCore/utilities/__torch.py
			deterministicEmbedding -> src/fluxCore/utilities/__torch.py
		CONSTANTS(S)/GLOBAL(S):
			G_DEFAULT_EMBED_DIM -> src/fluxCore/utilities/__torch.py
			G_DEFAULT_FEATURE_DIM -> src/fluxCore/utilities/__torch.py
			G_NORMALIZE_MEAN -> src/fluxCore/utilities/__torch.py
			G_NORMALIZE_STD -> src/fluxCore/utilities/__torch.py
			G_FRAME_SIZE -> src/fluxCore/utilities/__torch.py
			G_PARAM_DIM -> src/fluxCore/utilities/__torch.py

src/fluxCore/utilities/scrcpy:
	__init__.py
	__scrcpy.py
		FUNCTION(S):
			isSCRCPYServerDeployed -> src/fluxCore/utilities/scrcpy/__scrcpy.py
			pushSCRCPYServer -> src/fluxCore/utilities/scrcpy/__scrcpy.py
			deployServer -> src/fluxCore/utilities/scrcpy/__scrcpy.py
			getSCRCPYADBSocket -> src/fluxCore/utilities/scrcpy/__scrcpy.py

src/jAGFx:
	__init__.py

src/jAGFx/IPC:
	__exceptions.py
		CLASSE(S):
			ProxyNotFoundException -> src/jAGFx/IPC/__exceptions.py
			UnhandledMessageException -> src/jAGFx/IPC/__exceptions.py
	__helper.py
		FUNCTION(S):
			totalClose -> src/jAGFx/IPC/__helper.py
			drainQueue -> src/jAGFx/IPC/__helper.py
			closeQueue -> src/jAGFx/IPC/__helper.py
			asyncTotalClose -> src/jAGFx/IPC/__helper.py
			asyncDrainQueue -> src/jAGFx/IPC/__helper.py
			asyncCloseQueue -> src/jAGFx/IPC/__helper.py
	__init__.py
	__relayManager.py
		Documentation: .docs/jAGFx/IPC/relayManager.md
		CLASSE(S):
			RelayManager -> src/jAGFx/IPC/__relayManager.py

src/jAGFx/IPC/cache:
	__cacheManagerBase.py
		CLASSE(S):
			cacheManagerBase -> src/jAGFx/IPC/cache/__cacheManagerBase.py
		CONSTANTS(S)/GLOBAL(S):
			MINIMUM_SLOTS -> src/jAGFx/IPC/cache/__cacheManagerBase.py
			MINIMUM_CAPACITY -> src/jAGFx/IPC/cache/__cacheManagerBase.py
			MAXIMUM_GROWTH_FACTOR -> src/jAGFx/IPC/cache/__cacheManagerBase.py
			MINIMUM_GROWTH_FACTOR -> src/jAGFx/IPC/cache/__cacheManagerBase.py
			MAXIMUM_GROWTH_CAP -> src/jAGFx/IPC/cache/__cacheManagerBase.py
			MINIMUM_GROWTH_CAP -> src/jAGFx/IPC/cache/__cacheManagerBase.py
			MAXIMUM_MEMORY_UTILIZATION_CAP -> src/jAGFx/IPC/cache/__cacheManagerBase.py
			MINIMUM_MEMORY_UTILIZATION_CAP -> src/jAGFx/IPC/cache/__cacheManagerBase.py
	__cacheSlotBase.py
		CLASSE(S):
			cacheSlotBase -> src/jAGFx/IPC/cache/__cacheSlotBase.py
	__init__.py

src/jAGFx/IPC/cache/cacheBytes:
	__bytesCacheManager.py
		CLASSE(S):
			BytesCacheManager -> src/jAGFx/IPC/cache/cacheBytes/__bytesCacheManager.py
	__bytesCacheSlot.py
		CLASSE(S):
			BytesCacheSlot -> src/jAGFx/IPC/cache/cacheBytes/__bytesCacheSlot.py
	__init__.py

src/jAGFx/IPC/cache/cacheNDArray:
	__NDArrayCacheManager.py
		CLASSE(S):
			NDArrayCacheManager -> src/jAGFx/IPC/cache/cacheNDArray/__NDArrayCacheManager.py
	__NDArrayCacheSlot.py
		CLASSE(S):
			NDArrayCacheSlot -> src/jAGFx/IPC/cache/cacheNDArray/__NDArrayCacheSlot.py
	__init__.py

src/jAGFx/IPC/cache/messages:
	__init__.py
	__slotStateChanged.py
		CLASSE(S):
			SlotStateChanged -> src/jAGFx/IPC/cache/messages/__slotStateChanged.py
	__slotTransport.py
		CLASSE(S):
			slotTransportBase -> src/jAGFx/IPC/cache/messages/__slotTransport.py
			SlotCreated -> src/jAGFx/IPC/cache/messages/__slotTransport.py
			SlotUpdated -> src/jAGFx/IPC/cache/messages/__slotTransport.py
			SlotStateChanged -> src/jAGFx/IPC/cache/messages/__slotTransport.py

src/jAGFx/IPC/message:
	__error.py
		Documentation: .docs/jAGFx/IPC/message/error.md
		CLASSE(S):
			ErrorPayload -> src/jAGFx/IPC/message/__error.py
			Error -> src/jAGFx/IPC/message/__error.py
		FUNCTION(S):
			errorPayloadFromException -> src/jAGFx/IPC/message/__error.py
	__handshake.py
		Documentation: .docs/jAGFx/IPC/message/handshake.md
		CLASSE(S):
			Handshake -> src/jAGFx/IPC/message/__handshake.py
	__heartBeat.py
		Documentation: .docs/jAGFx/IPC/message/heartBeat.md
		CLASSE(S):
			Heartbeat -> src/jAGFx/IPC/message/__heartBeat.py
		CONSTANTS(S)/GLOBAL(S):
			DEFAULT_HEARTBEAT_RATE -> src/jAGFx/IPC/message/__heartBeat.py
	__init__.py
	__initialized.py
		CLASSE(S):
			Initialized -> src/jAGFx/IPC/message/__initialized.py
	__message.py
		CLASSE(S):
			Message -> src/jAGFx/IPC/message/__message.py
	__receiverStarted.py
		CLASSE(S):
			ReceiverStarted -> src/jAGFx/IPC/message/__receiverStarted.py
	__receiverStopped.py
		CLASSE(S):
			ReceiverStopped -> src/jAGFx/IPC/message/__receiverStopped.py
	__started.py
		CLASSE(S):
			Started -> src/jAGFx/IPC/message/__started.py
	__stopped.py
		CLASSE(S):
			Stopped -> src/jAGFx/IPC/message/__stopped.py
	__terminate.py
		Documentation: .docs/jAGFx/IPC/message/terminate.md
		CLASSE(S):
			Terminate -> src/jAGFx/IPC/message/__terminate.py

src/jAGFx/IPC/relay:
	__client.py
		Documentation: .docs/jAGFx/IPC/relay/client.md
		CLASSE(S):
			Client -> src/jAGFx/IPC/relay/__client.py
		CONSTANTS(S)/GLOBAL(S):
			_TASK_BEAT -> src/jAGFx/IPC/relay/__client.py
	__init__.py
	__messageHandlers.py
		FUNCTION(S):
			_handshake -> src/jAGFx/IPC/relay/__messageHandlers.py
			_heartbeat -> src/jAGFx/IPC/relay/__messageHandlers.py
			setProxyHandler -> src/jAGFx/IPC/relay/__messageHandlers.py
			getProxyHandler -> src/jAGFx/IPC/relay/__messageHandlers.py
			clearProxyHandlers -> src/jAGFx/IPC/relay/__messageHandlers.py
		CONSTANTS(S)/GLOBAL(S):
			MESSAGE_HANDLER_MAP -> src/jAGFx/IPC/relay/__messageHandlers.py
			PROXY_HANDLER_MAP -> src/jAGFx/IPC/relay/__messageHandlers.py
	__proxy.py
		Documentation: .docs/jAGFx/IPC/relay/proxy.md
		CLASSE(S):
			Proxy -> src/jAGFx/IPC/relay/__proxy.py
		CONSTANTS(S)/GLOBAL(S):
			_PROBE_FLAG_ATTR_NAME -> src/jAGFx/IPC/relay/__proxy.py
	__relay.py
		Documentation: .docs/jAGFx/IPC/relay/relay.md
		CLASSE(S):
			Relay -> src/jAGFx/IPC/relay/__relay.py

src/jAGFx/collections:
	__init__.py
	__tsDictionary.py
		CLASSE(S):
			TSDictionary -> src/jAGFx/collections/__tsDictionary.py
	__tsList.py
		CLASSE(S):
			TSList -> src/jAGFx/collections/__tsList.py

src/jAGFx/configuration:
	__applicationConfig.py
		CLASSE(S):
			ApplicationConfiguration -> src/jAGFx/configuration/__applicationConfig.py
		CONSTANTS(S)/GLOBAL(S):
			CONFIG_PATH -> src/jAGFx/configuration/__applicationConfig.py
			CONFIG_FILENAME -> src/jAGFx/configuration/__applicationConfig.py
	__configuration.py
		CLASSE(S):
			Configuration -> src/jAGFx/configuration/__configuration.py
	__init__.py

src/jAGFx/dependencyInjection:
	__init__.py

src/jAGFx/dependencyInjection/Providers:
	__init__.py
	__provider.py
		CLASSE(S):
			_provider -> src/jAGFx/dependencyInjection/Providers/__provider.py
		CONSTANTS(S)/GLOBAL(S):
			Provider -> src/jAGFx/dependencyInjection/Providers/__provider.py

src/jAGFx/dependencyInjection/abstracts:
	__dependent.py
		CLASSE(S):
			Dependent -> src/jAGFx/dependencyInjection/abstracts/__dependent.py
	__init__.py

src/jAGFx/dependencyInjection/lifecycle:
	__factory.py
		CLASSE(S):
			Factory -> src/jAGFx/dependencyInjection/lifecycle/__factory.py
	__init__.py
	__lifecyclebase.py
		CLASSE(S):
			LifeCycleBase -> src/jAGFx/dependencyInjection/lifecycle/__lifecyclebase.py
		CONSTANTS(S)/GLOBAL(S):
			D -> src/jAGFx/dependencyInjection/lifecycle/__lifecyclebase.py
	__singleton.py
		CLASSE(S):
			Singleton -> src/jAGFx/dependencyInjection/lifecycle/__singleton.py
	__transient.py
		CLASSE(S):
			Transient -> src/jAGFx/dependencyInjection/lifecycle/__transient.py

src/jAGFx/exceptions:
	__init__.py
	__invalidArgumentException.py
		CLASSE(S):
			InvalidArgumentException -> src/jAGFx/exceptions/__invalidArgumentException.py
			WrongArgumentException -> src/jAGFx/exceptions/__invalidArgumentException.py

src/jAGFx/globals:
	ipc.py
		CONSTANTS(S)/GLOBAL(S):
			MESSAGE_QUEUE_SIZE -> src/jAGFx/globals/ipc.py
			CLIENT_BEAT_EXPIRY -> src/jAGFx/globals/ipc.py
			CLIENT_BEAT_MARGIN -> src/jAGFx/globals/ipc.py
	message.py
		CONSTANTS(S)/GLOBAL(S):
			MESSAGE_TIMEOUT -> src/jAGFx/globals/message.py
	others.py
		CONSTANTS(S)/GLOBAL(S):
			ENDSIGNAL -> src/jAGFx/globals/others.py
	serializer.py
		CONSTANTS(S)/GLOBAL(S):
			KNOWN_TYPES -> src/jAGFx/globals/serializer.py
	services.py
		CONSTANTS(S)/GLOBAL(S):
			C_DEFAULT_STOP_TIMEOUT -> src/jAGFx/globals/services.py
			LOG_LEVEL -> src/jAGFx/globals/services.py

src/jAGFx/logging:
	__init__.py
		CONSTANTS(S)/GLOBAL(S):
			LF -> src/jAGFx/logging/__init__.py
			TAB -> src/jAGFx/logging/__init__.py
	__log.py
		FUNCTION(S):
			_log -> src/jAGFx/logging/__log.py
			log -> src/jAGFx/logging/__log.py
		CONSTANTS(S)/GLOBAL(S):
			LF -> src/jAGFx/logging/__log.py
			TAB -> src/jAGFx/logging/__log.py
			LOGLOCK -> src/jAGFx/logging/__log.py
	__logging.py
		FUNCTION(S):
			_resolveErr -> src/jAGFx/logging/__logging.py
			trace -> src/jAGFx/logging/__logging.py
			verbose -> src/jAGFx/logging/__logging.py
			debug -> src/jAGFx/logging/__logging.py
			info -> src/jAGFx/logging/__logging.py
			warning -> src/jAGFx/logging/__logging.py
			error -> src/jAGFx/logging/__logging.py
			critical -> src/jAGFx/logging/__logging.py
			fatal -> src/jAGFx/logging/__logging.py
			_exitOnError -> src/jAGFx/logging/__logging.py
		CONSTANTS(S)/GLOBAL(S):
			TRACE -> src/jAGFx/logging/__logging.py
			VERBOSE -> src/jAGFx/logging/__logging.py
			EXITONERROR -> src/jAGFx/logging/__logging.py
	__utilities.py
		FUNCTION(S):
			_getConsoleLogger -> src/jAGFx/logging/__utilities.py
			_stopCurrentListener -> src/jAGFx/logging/__utilities.py
			_refreshQueueListener -> src/jAGFx/logging/__utilities.py
			setupLogging -> src/jAGFx/logging/__utilities.py
			addFileHandler -> src/jAGFx/logging/__utilities.py
			removeFileHandler -> src/jAGFx/logging/__utilities.py
			setNamespaceLevel -> src/jAGFx/logging/__utilities.py
			suppressedLogger -> src/jAGFx/logging/__utilities.py
			unsuppressedLogger -> src/jAGFx/logging/__utilities.py
			stopLogging -> src/jAGFx/logging/__utilities.py
			managedCall -> src/jAGFx/logging/__utilities.py
		CONSTANTS(S)/GLOBAL(S):
			DEF_FILE_HANDLER -> src/jAGFx/logging/__utilities.py
			DEF_FILE_FORMATTER -> src/jAGFx/logging/__utilities.py
			C_LOG_FORMAT -> src/jAGFx/logging/__utilities.py
			C_LOG_COLORS -> src/jAGFx/logging/__utilities.py
			C_SECONDARY_COLORS -> src/jAGFx/logging/__utilities.py
			EXITONERROR -> src/jAGFx/logging/__utilities.py
			fmtList -> src/jAGFx/logging/__utilities.py
			G_LOG_QUEUE -> src/jAGFx/logging/__utilities.py
			G_LOG_LISTENER -> src/jAGFx/logging/__utilities.py
			G_ACTIVE_HANDLERS -> src/jAGFx/logging/__utilities.py
			G_NAMESPACE_LEVELS -> src/jAGFx/logging/__utilities.py
			G_DEFAULT_LEVEL -> src/jAGFx/logging/__utilities.py

src/jAGFx/logging/data:
	__baseSourceInformation.py
		CLASSE(S):
			BaseSourceInformation -> src/jAGFx/logging/data/__baseSourceInformation.py
	__callerInformation.py
		CLASSE(S):
			CallerInformation -> src/jAGFx/logging/data/__callerInformation.py
	__init__.py

src/jAGFx/logging/filters:
	__init__.py
	__namespaceFilter.py
		CLASSE(S):
			NamespaceFilter -> src/jAGFx/logging/filters/__namespaceFilter.py

src/jAGFx/logging/formatters:
	__defaultFormatter.py
		Documentation: .docs/jAGFx/logging/formatters/defaultFormatter.md
		CLASSE(S):
			DefaultFormatter -> src/jAGFx/logging/formatters/__defaultFormatter.py
			FileFormatter -> src/jAGFx/logging/formatters/__defaultFormatter.py
		CONSTANTS(S)/GLOBAL(S):
			C_LOG_COLORS -> src/jAGFx/logging/formatters/__defaultFormatter.py
			C_SECONDARY_COLORS -> src/jAGFx/logging/formatters/__defaultFormatter.py
			G_LOG_FORMAT -> src/jAGFx/logging/formatters/__defaultFormatter.py
			G_LOG_FORMAT -> src/jAGFx/logging/formatters/__defaultFormatter.py
	__init__.py

src/jAGFx/logging/handlers:
	__dateRotatingFileHandler.py
		CLASSE(S):
			DateRotatingFileHandler -> src/jAGFx/logging/handlers/__dateRotatingFileHandler.py
	__dynamicQueueHandler.py
		CLASSE(S):
			DynamicQueueHandler -> src/jAGFx/logging/handlers/__dynamicQueueHandler.py
	__init__.py

src/jAGFx/names:
	__helpers.py
		FUNCTION(S):
			getRandomName -> src/jAGFx/names/__helpers.py
			resetNames -> src/jAGFx/names/__helpers.py
			name -> src/jAGFx/names/__helpers.py
	__init__.py
	__names.py
		CLASSE(S):
			_names -> src/jAGFx/names/__names.py

src/jAGFx/serializer:
	__exceptions.py
		CLASSE(S):
			SerializerException -> src/jAGFx/serializer/__exceptions.py
	__init__.py
	__serializable.py
		CLASSE(S):
			Serializable -> src/jAGFx/serializer/__serializable.py
	__utilities.py
		FUNCTION(S):
			_isSerializableType -> src/jAGFx/serializer/__utilities.py
			_decodeEnum -> src/jAGFx/serializer/__utilities.py
			_decodeSerializeable -> src/jAGFx/serializer/__utilities.py
			_decodeFunction -> src/jAGFx/serializer/__utilities.py
			_decodeCustomType -> src/jAGFx/serializer/__utilities.py
			jsonDecode -> src/jAGFx/serializer/__utilities.py
			importClass -> src/jAGFx/serializer/__utilities.py

src/jAGFx/services:
	__asyncProcess.py
		CLASSE(S):
			AsyncProcess -> src/jAGFx/services/__asyncProcess.py
		FUNCTION(S):
			processEntry -> src/jAGFx/services/__asyncProcess.py
			_noop -> src/jAGFx/services/__asyncProcess.py
	__asyncService.py
		Documentation: .docs/jAGFx/services/asyncService.md
		CLASSE(S):
			AsyncService -> src/jAGFx/services/__asyncService.py
	__init__.py
	__subscription.py
		CLASSE(S):
			Subscription -> src/jAGFx/services/__subscription.py

src/jAGFx/singleton:
	__init__.py
	__singleton.py
		CLASSE(S):
			SingletonM -> src/jAGFx/singleton/__singleton.py
		FUNCTION(S):
			SingletonF -> src/jAGFx/singleton/__singleton.py
			SingletonC -> src/jAGFx/singleton/__singleton.py
		CONSTANTS(S)/GLOBAL(S):
			_SINGLETONINSTANCES -> src/jAGFx/singleton/__singleton.py
			_INSTANCELOCK -> src/jAGFx/singleton/__singleton.py

src/jAGFx/types:
	__ANSIColors.py
		CLASSE(S):
			eAnsiColors -> src/jAGFx/types/__ANSIColors.py
	__color.py
		CLASSE(S):
			Color -> src/jAGFx/types/__color.py
	__eProxyState.py
		CLASSE(S):
			eProxyState -> src/jAGFx/types/__eProxyState.py
	__init__.py
	__sharedMemoryState.py
		CLASSE(S):
			eSharedMemoryState -> src/jAGFx/types/__sharedMemoryState.py

src/jAGFx/types/interface:
	__init__.py

src/jAGFx/types/interface/communication:
	__init__.py
	__relayManager.py
		CLASSE(S):
			iRelayManager -> src/jAGFx/types/interface/communication/__relayManager.py
		CONSTANTS(S)/GLOBAL(S):
			Handler -> src/jAGFx/types/interface/communication/__relayManager.py

src/jAGFx/types/interface/communication/buffer:
	__init__.py
	__sharedMemoryManager.py
		CLASSE(S):
			iSharedMemoryManager -> src/jAGFx/types/interface/communication/buffer/__sharedMemoryManager.py
	__sharedMemorySlot.py
		CLASSE(S):
			iSharedMemorySlot -> src/jAGFx/types/interface/communication/buffer/__sharedMemorySlot.py

src/jAGFx/types/interface/communication/messages:
	__init__.py
	__message.py
		CLASSE(S):
			iMessage -> src/jAGFx/types/interface/communication/messages/__message.py

src/jAGFx/types/interface/communication/relay:
	__client.py
		CLASSE(S):
			iClient -> src/jAGFx/types/interface/communication/relay/__client.py
	__init__.py
	__proxy.py
		CLASSE(S):
			iProxy -> src/jAGFx/types/interface/communication/relay/__proxy.py
	__relay.py
		CLASSE(S):
			iRelay -> src/jAGFx/types/interface/communication/relay/__relay.py

src/jAGFx/types/interface/configuration:
	__applicationConfiguration.py
		CLASSE(S):
			iApplicationConfiguration -> src/jAGFx/types/interface/configuration/__applicationConfiguration.py
	__configuration.py
		CLASSE(S):
			iConfiguration -> src/jAGFx/types/interface/configuration/__configuration.py
	__init__.py

src/jAGFx/types/interface/dependencyInjection:
	__dependency.py
		CLASSE(S):
			iDependency -> src/jAGFx/types/interface/dependencyInjection/__dependency.py
	__dependent.py
		CLASSE(S):
			iDependent -> src/jAGFx/types/interface/dependencyInjection/__dependent.py
	__init__.py
	__provider.py
		CLASSE(S):
			iProvider -> src/jAGFx/types/interface/dependencyInjection/__provider.py

src/jAGFx/types/interface/logger:
	__init__.py
	__sourceInformation.py
		CLASSE(S):
			iSourceInformation -> src/jAGFx/types/interface/logger/__sourceInformation.py

src/jAGFx/types/interface/serializer:
	__init__.py
	__serializable.py
		CLASSE(S):
			iSerializable -> src/jAGFx/types/interface/serializer/__serializable.py

src/jAGFx/types/interface/services:
	__init__.py
	__services.py
		CLASSE(S):
			iService -> src/jAGFx/types/interface/services/__services.py
	__subscription.py
		CLASSE(S):
			iSubscription -> src/jAGFx/types/interface/services/__subscription.py

src/jAGFx/workflow:
	__init__.py
	__workflow.py
		Documentation: .docs/jAGFx/workflow/workflow.md
		FUNCTION(S):
			_normalize_workflow_name -> src/jAGFx/workflow/__workflow.py
			_get_workflow_function -> src/jAGFx/workflow/__workflow.py
			workflowMethod -> src/jAGFx/workflow/__workflow.py
			_discover_workflows -> src/jAGFx/workflow/__workflow.py
			_run_workflow -> src/jAGFx/workflow/__workflow.py
			_wrap_init -> src/jAGFx/workflow/__workflow.py
			_prepare_subclass -> src/jAGFx/workflow/__workflow.py
			_install_subclass_hook -> src/jAGFx/workflow/__workflow.py
			workflow -> src/jAGFx/workflow/__workflow.py
			workflow -> src/jAGFx/workflow/__workflow.py
			workflow -> src/jAGFx/workflow/__workflow.py
		CONSTANTS(S)/GLOBAL(S):
			_T -> src/jAGFx/workflow/__workflow.py
			_SYNC_WF_PREFIX -> src/jAGFx/workflow/__workflow.py
			_ASYNC_WF_PREFIX -> src/jAGFx/workflow/__workflow.py
			_WORKFLOW_METHOD -> src/jAGFx/workflow/__workflow.py
			_WORKFLOW_METHOD_ASYNC -> src/jAGFx/workflow/__workflow.py
			_WORKFLOW_METADATA -> src/jAGFx/workflow/__workflow.py
			_WORKFLOW_ASYNC -> src/jAGFx/workflow/__workflow.py
			_WORKFLOW_GUARD -> src/jAGFx/workflow/__workflow.py
			_WORKFLOW_INIT_WRAPPED -> src/jAGFx/workflow/__workflow.py
			_WORKFLOW_SUBCLASS_WRAPPED -> src/jAGFx/workflow/__workflow.py

src/jAGQt/animations:
	__animationBase.py
		Documentation: .docs/jAGQt/animations/animationBase.md
		CLASSE(S):
			AnimationBase -> src/jAGQt/animations/__animationBase.py
		CONSTANTS(S)/GLOBAL(S):
			C_DEFAULT_DURATION_MS -> src/jAGQt/animations/__animationBase.py
	__init__.py
	__pixmapUtils.py
		FUNCTION(S):
			assertSetPixmap -> src/jAGQt/animations/__pixmapUtils.py
			toPixmap -> src/jAGQt/animations/__pixmapUtils.py
			grabWidget -> src/jAGQt/animations/__pixmapUtils.py
			scaleToTarget -> src/jAGQt/animations/__pixmapUtils.py
			applyPixmap -> src/jAGQt/animations/__pixmapUtils.py
		CONSTANTS(S)/GLOBAL(S):
			ImageLike -> src/jAGQt/animations/__pixmapUtils.py
	__sizeAnimationBase.py
		CLASSE(S):
			SizeAnimationBase -> src/jAGQt/animations/__sizeAnimationBase.py

src/jAGQt/animations/blinds:
	__blindsAnimationBase.py
		CLASSE(S):
			BlindsAnimationBase -> src/jAGQt/animations/blinds/__blindsAnimationBase.py
		CONSTANTS(S)/GLOBAL(S):
			C_DEFAULT_STRIPS -> src/jAGQt/animations/blinds/__blindsAnimationBase.py
	__blindsIn.py
		CLASSE(S):
			BlindsIn -> src/jAGQt/animations/blinds/__blindsIn.py
	__blindsOut.py
		CLASSE(S):
			BlindsOut -> src/jAGQt/animations/blinds/__blindsOut.py
	__blindsTransition.py
		CLASSE(S):
			BlindsTransition -> src/jAGQt/animations/blinds/__blindsTransition.py
	__eBlindsOrientation.py
		CLASSE(S):
			eBlindsOrientation -> src/jAGQt/animations/blinds/__eBlindsOrientation.py
	__init__.py

src/jAGQt/animations/drawer:
	__drawerAnimationBase.py
		CLASSE(S):
			DrawerAnimationBase -> src/jAGQt/animations/drawer/__drawerAnimationBase.py
	__drawerIn.py
		CLASSE(S):
			DrawerIn -> src/jAGQt/animations/drawer/__drawerIn.py
	__drawerOut.py
		CLASSE(S):
			DrawerOut -> src/jAGQt/animations/drawer/__drawerOut.py
	__drawerTransition.py
		CLASSE(S):
			DrawerTransition -> src/jAGQt/animations/drawer/__drawerTransition.py
	__eDrawerDirection.py
		CLASSE(S):
			eDrawerDirection -> src/jAGQt/animations/drawer/__eDrawerDirection.py
	__init__.py

src/jAGQt/animations/rubberband:
	__init__.py
	__rubberBand.py
		CLASSE(S):
			RubberBand -> src/jAGQt/animations/rubberband/__rubberBand.py
		FUNCTION(S):
			_elastic01 -> src/jAGQt/animations/rubberband/__rubberBand.py

src/jAGQt/animations/wipe:
	__eWipeMode.py
		CLASSE(S):
			eWipeMode -> src/jAGQt/animations/wipe/__eWipeMode.py
	__init__.py
	__wipeAnimationBase.py
		CLASSE(S):
			WipeAnimationBase -> src/jAGQt/animations/wipe/__wipeAnimationBase.py
		FUNCTION(S):
			_assertSetPixmap -> src/jAGQt/animations/wipe/__wipeAnimationBase.py
			_toPixmap -> src/jAGQt/animations/wipe/__wipeAnimationBase.py
		CONSTANTS(S)/GLOBAL(S):
			C_BLADE_WIDTH -> src/jAGQt/animations/wipe/__wipeAnimationBase.py
			C_BLADE_COLOR -> src/jAGQt/animations/wipe/__wipeAnimationBase.py
			ImageLike -> src/jAGQt/animations/wipe/__wipeAnimationBase.py
	__wipeIn.py
		CLASSE(S):
			WipeIn -> src/jAGQt/animations/wipe/__wipeIn.py
	__wipeOut.py
		CLASSE(S):
			WipeOut -> src/jAGQt/animations/wipe/__wipeOut.py
	__wipeTransition.py
		CLASSE(S):
			WipeTransition -> src/jAGQt/animations/wipe/__wipeTransition.py

src/jAGQt/options:
	__animationOptions.py
		Documentation: .docs/jAGQt/options/animationOptions.md
		CLASSE(S):
			AnimationOptions -> src/jAGQt/options/__animationOptions.py
		CONSTANTS(S)/GLOBAL(S):
			C_DEFAULT_DURATION_MS -> src/jAGQt/options/__animationOptions.py
			C_DEFAULT_NAME -> src/jAGQt/options/__animationOptions.py
	__init__.py
	__optionsBase.py
		Documentation: .docs/jAGQt/options/optionsBase.md
		CLASSE(S):
			OptionsBase -> src/jAGQt/options/__optionsBase.py
		CONSTANTS(S)/GLOBAL(S):
			C_OPTIONS_SUBDIR -> src/jAGQt/options/__optionsBase.py
			C_THEMES_SUBDIR -> src/jAGQt/options/__optionsBase.py
	__sideBarOptions.py
		Documentation: .docs/jAGQt/options/sideBarOptions.md
		CLASSE(S):
			SideBarOptions -> src/jAGQt/options/__sideBarOptions.py
		CONSTANTS(S)/GLOBAL(S):
			C_DEFAULT_EXPANDED_WIDTH -> src/jAGQt/options/__sideBarOptions.py
			C_DEFAULT_COLLAPSED_WIDTH -> src/jAGQt/options/__sideBarOptions.py
			C_DEFAULT_NAME -> src/jAGQt/options/__sideBarOptions.py
			C_DEFAULT_MENU_ICON_SIZE -> src/jAGQt/options/__sideBarOptions.py
			C_DEFAULT_MENU_CHILD_ICON_SIZE -> src/jAGQt/options/__sideBarOptions.py
			C_DEFAULT_MENU_FONT_PT -> src/jAGQt/options/__sideBarOptions.py
			C_DEFAULT_MENU_CHILD_FONT_PT -> src/jAGQt/options/__sideBarOptions.py
			C_DEFAULT_MENU_ITEM_MARGIN -> src/jAGQt/options/__sideBarOptions.py
			C_DEFAULT_MENU_CHILD_INDENT -> src/jAGQt/options/__sideBarOptions.py

src/jAGQt/types:
	__eFitMode.py
		CLASSE(S):
			eCanvasFitMode -> src/jAGQt/types/__eFitMode.py
	__init__.py

src/jAGQt/types/interface/animations:
	__animation.py
		CLASSE(S):
			iAnimation -> src/jAGQt/types/interface/animations/__animation.py
	__init__.py

src/jAGQt/types/interface/components:
	__componentBase.py
		CLASSE(S):
			iComponentBase -> src/jAGQt/types/interface/components/__componentBase.py
	__init__.py

src/jAGQt/types/interface/qt:
	__init__.py
	__qwindow.py
		CLASSE(S):
			iQMainWindow -> src/jAGQt/types/interface/qt/__qwindow.py

src/jAGQt/types/interface/widgets:
	__page.py
		CLASSE(S):
			Page -> src/jAGQt/types/interface/widgets/__page.py
		CONSTANTS(S)/GLOBAL(S):
			Policy -> src/jAGQt/types/interface/widgets/__page.py

src/jAGQt/types/interface/widgets/commandBar:
	__commandBar.py
		CLASSE(S):
			iCommandBar -> src/jAGQt/types/interface/widgets/commandBar/__commandBar.py
	__commandBarButton.py
		CLASSE(S):
			iCommandBarButton -> src/jAGQt/types/interface/widgets/commandBar/__commandBarButton.py
	__commandBarGroup.py
		CLASSE(S):
			iCommandBarGroup -> src/jAGQt/types/interface/widgets/commandBar/__commandBarGroup.py
	__init__.py

src/jAGQt/types/interface/window:
	__init__.py
	__mainWindowBase.py
		CLASSE(S):
			iMainWindowBase -> src/jAGQt/types/interface/window/__mainWindowBase.py

src/jAGQt/types/interface/window/windowBase:
	__init__.py
	__windowBase.py
		CLASSE(S):
			iWindowBase -> src/jAGQt/types/interface/window/windowBase/__windowBase.py

src/jAGQt/utilities:
	__animation.py
		CLASSE(S):
			AnimationError -> src/jAGQt/utilities/__animation.py
		FUNCTION(S):
			ValidateAnimationTarget -> src/jAGQt/utilities/__animation.py
			ValidateAnimationRange -> src/jAGQt/utilities/__animation.py
			CreatePropertyAnimation -> src/jAGQt/utilities/__animation.py
			AnimateProperty -> src/jAGQt/utilities/__animation.py
	__init__.py
	__layout.py
		FUNCTION(S):
			newLayout -> src/jAGQt/utilities/__layout.py
			newLayout -> src/jAGQt/utilities/__layout.py
			newLayout -> src/jAGQt/utilities/__layout.py
			contentMargins -> src/jAGQt/utilities/__layout.py
			_findLayoutParent -> src/jAGQt/utilities/__layout.py
			_replaceNestedLayout -> src/jAGQt/utilities/__layout.py
			replaceLayout -> src/jAGQt/utilities/__layout.py
	__pushButton.py
		CLASSE(S):
			_pushButton -> src/jAGQt/utilities/__pushButton.py
		FUNCTION(S):
			createButton -> src/jAGQt/utilities/__pushButton.py
		CONSTANTS(S)/GLOBAL(S):
			EMPTY -> src/jAGQt/utilities/__pushButton.py

src/jAGQt/widgets:
	__init__.py

src/jAGQt/widgets/canvas:
	__canvas.py
		CLASSE(S):
			Canvas -> src/jAGQt/widgets/canvas/__canvas.py
	__canvasBase.py
		CLASSE(S):
			CanvasBase -> src/jAGQt/widgets/canvas/__canvasBase.py
		CONSTANTS(S)/GLOBAL(S):
			BACKGROUND_COLOR -> src/jAGQt/widgets/canvas/__canvasBase.py
	__glCanvas.py
		CLASSE(S):
			GLCanvas -> src/jAGQt/widgets/canvas/__glCanvas.py
	__init__.py

src/jAGQt/widgets/commandBar:
	__base.py
		CLASSE(S):
			_commandBarBase -> src/jAGQt/widgets/commandBar/__base.py
		CONSTANTS(S)/GLOBAL(S):
			QtPolicy -> src/jAGQt/widgets/commandBar/__base.py
	__commandBar.py
		CLASSE(S):
			CommandBar -> src/jAGQt/widgets/commandBar/__commandBar.py
		CONSTANTS(S)/GLOBAL(S):
			QtPolicy -> src/jAGQt/widgets/commandBar/__commandBar.py
	__commandBarGroup.py
		CLASSE(S):
			CommandBarGroup -> src/jAGQt/widgets/commandBar/__commandBarGroup.py
	__init__.py

src/jAGQt/widgets/commandBar/commandBarButton:
	__commandBarButton.py
		CLASSE(S):
			CommandBarButton -> src/jAGQt/widgets/commandBar/commandBarButton/__commandBarButton.py
	__init__.py

src/jAGQt/widgets/components:
	__componentBase.py
		CLASSE(S):
			ComponentBase -> src/jAGQt/widgets/components/__componentBase.py
	__init__.py
	__objectName.py
		CLASSE(S):
			ObjectName -> src/jAGQt/widgets/components/__objectName.py
		CONSTANTS(S)/GLOBAL(S):
			QSPolicy -> src/jAGQt/widgets/components/__objectName.py
			StyleBackground -> src/jAGQt/widgets/components/__objectName.py

src/jAGQt/widgets/header:
	__header.py
		Documentation: .docs/jAGQt/widgets/header/header.md
		CLASSE(S):
			Header -> src/jAGQt/widgets/header/__header.py
		CONSTANTS(S)/GLOBAL(S):
			QBoxDirection -> src/jAGQt/widgets/header/__header.py
			QPolicy -> src/jAGQt/widgets/header/__header.py
	__iconPosition.py
		CLASSE(S):
			IconPosition -> src/jAGQt/widgets/header/__iconPosition.py
	__init__.py

src/jAGQt/widgets/icon:
	__icon.py
		CLASSE(S):
			Icon -> src/jAGQt/widgets/icon/__icon.py
	__init__.py
	__stateFullIcon.py
		CLASSE(S):
			StatefullIcon -> src/jAGQt/widgets/icon/__stateFullIcon.py
		CONSTANTS(S)/GLOBAL(S):
			C_DEFAULT_WIPE_MS -> src/jAGQt/widgets/icon/__stateFullIcon.py

src/jAGQt/widgets/page:
	__init__.py
	__page.py
		Documentation: .docs/jAGQt/widgets/page/page.md
		CLASSE(S):
			Page -> src/jAGQt/widgets/page/__page.py

src/jAGQt/widgets/sideBar:
	__eSideBarState.py
		Documentation: .docs/jAGQt/widgets/sideBar/eSideBarState.md
		CLASSE(S):
			eSideBarState -> src/jAGQt/widgets/sideBar/__eSideBarState.py
	__init__.py
	__sideBar.py
		Documentation: .docs/jAGQt/widgets/sideBar/sideBar.md
		CLASSE(S):
			SideBar -> src/jAGQt/widgets/sideBar/__sideBar.py
		CONSTANTS(S)/GLOBAL(S):
			C_EXPANDED_WIDTH -> src/jAGQt/widgets/sideBar/__sideBar.py
			C_COLLAPSED_WIDTH -> src/jAGQt/widgets/sideBar/__sideBar.py
			C_STATE_ANIM_MS -> src/jAGQt/widgets/sideBar/__sideBar.py
			C_WIDTH_TOLERANCE -> src/jAGQt/widgets/sideBar/__sideBar.py
			QSPolicy -> src/jAGQt/widgets/sideBar/__sideBar.py

src/jAGQt/widgets/sideBar/components:
	__init__.py
	__sideBarHeader.py
		Documentation: .docs/jAGQt/widgets/sideBar/components/sideBarHeader.md
		CLASSE(S):
			SideBarHeader -> src/jAGQt/widgets/sideBar/components/__sideBarHeader.py
		CONSTANTS(S)/GLOBAL(S):
			C_ICON_SIZE -> src/jAGQt/widgets/sideBar/components/__sideBarHeader.py
			C_COLLAPSED_WIDTH -> src/jAGQt/widgets/sideBar/components/__sideBarHeader.py
			QSPolicy -> src/jAGQt/widgets/sideBar/components/__sideBarHeader.py
	__sideBarItem.py
		Documentation: .docs/jAGQt/widgets/sideBar/components/sideBarItem.md
		CLASSE(S):
			SideBarItem -> src/jAGQt/widgets/sideBar/components/__sideBarItem.py
		CONSTANTS(S)/GLOBAL(S):
			QSPolicy -> src/jAGQt/widgets/sideBar/components/__sideBarItem.py
			StyleBackground -> src/jAGQt/widgets/sideBar/components/__sideBarItem.py

src/jAGQt/widgets/sideBar/menu:
	__eSideBarMenuRole.py
		CLASSE(S):
			eSideBarMenuRole -> src/jAGQt/widgets/sideBar/menu/__eSideBarMenuRole.py
	__init__.py
	__sideBarMenu.py
		Documentation: .docs/jAGQt/widgets/sideBar/menu/sideBarMenu.md
		CLASSE(S):
			SideBarMenu -> src/jAGQt/widgets/sideBar/menu/__sideBarMenu.py
		CONSTANTS(S)/GLOBAL(S):
			QSPolicy -> src/jAGQt/widgets/sideBar/menu/__sideBarMenu.py
			StyleBackground -> src/jAGQt/widgets/sideBar/menu/__sideBarMenu.py
	__sideBarMenuItem.py
		CLASSE(S):
			SideBarMenuItem -> src/jAGQt/widgets/sideBar/menu/__sideBarMenuItem.py
		CONSTANTS(S)/GLOBAL(S):
			C_ROOT_ICON_SIZE -> src/jAGQt/widgets/sideBar/menu/__sideBarMenuItem.py
			C_CHILD_ICON_SIZE -> src/jAGQt/widgets/sideBar/menu/__sideBarMenuItem.py
			C_ROOT_FONT_PT -> src/jAGQt/widgets/sideBar/menu/__sideBarMenuItem.py
			C_CHILD_FONT_PT -> src/jAGQt/widgets/sideBar/menu/__sideBarMenuItem.py
			C_ITEM_MARGIN -> src/jAGQt/widgets/sideBar/menu/__sideBarMenuItem.py
			C_CHILD_INDENT -> src/jAGQt/widgets/sideBar/menu/__sideBarMenuItem.py
			C_COLLAPSED_WIDTH -> src/jAGQt/widgets/sideBar/menu/__sideBarMenuItem.py
			C_DEFAULT_ICON -> src/jAGQt/widgets/sideBar/menu/__sideBarMenuItem.py
			QSPolicy -> src/jAGQt/widgets/sideBar/menu/__sideBarMenuItem.py

src/jAGQt/widgets/text:
	__description.py
		CLASSE(S):
			Description -> src/jAGQt/widgets/text/__description.py
		CONSTANTS(S)/GLOBAL(S):
			QPolicy -> src/jAGQt/widgets/text/__description.py
	__init__.py
	__text.py
		CLASSE(S):
			Text -> src/jAGQt/widgets/text/__text.py
		CONSTANTS(S)/GLOBAL(S):
			C_MIN_ELIDE_WIDTH -> src/jAGQt/widgets/text/__text.py
			EMode -> src/jAGQt/widgets/text/__text.py
			QPolicy -> src/jAGQt/widgets/text/__text.py
	__title.py
		CLASSE(S):
			Title -> src/jAGQt/widgets/text/__title.py
		CONSTANTS(S)/GLOBAL(S):
			QPolicy -> src/jAGQt/widgets/text/__title.py

src/jAGQt/window:
	__init__.py
	__mainWindowBase.py
		CLASSE(S):
			MainWindowBase -> src/jAGQt/window/__mainWindowBase.py

src/jAGQt/window/windowBase:
	__init__.py
	__windowBase.py
		CLASSE(S):
			WindowBase -> src/jAGQt/window/windowBase/__windowBase.py

src/utilities:
	__asyncio.py
		FUNCTION(S):
			getRunningLoop -> src/utilities/__asyncio.py
			getEventLoop -> src/utilities/__asyncio.py
			_getCoroutine -> src/utilities/__asyncio.py
			logTaskException -> src/utilities/__asyncio.py
			createTask -> src/utilities/__asyncio.py
	__bitOperation.py
		FUNCTION(S):
			findNextBitFlag -> src/utilities/__bitOperation.py
			findNextBitIndex -> src/utilities/__bitOperation.py
			removeBitFlag -> src/utilities/__bitOperation.py
	__cacheClean.py
		FUNCTION(S):
			PyCacheClean -> src/utilities/__cacheClean.py
		CONSTANTS(S)/GLOBAL(S):
			CLEARNER_TARGET -> src/utilities/__cacheClean.py
	__frame.py
		FUNCTION(S):
			getCallersFrame -> src/utilities/__frame.py
			FormatFrame -> src/utilities/__frame.py
			getFrameInfo -> src/utilities/__frame.py
			getCallableFromFrame -> src/utilities/__frame.py
			formatTrace -> src/utilities/__frame.py
		CONSTANTS(S)/GLOBAL(S):
			IGNORE_MODULES -> src/utilities/__frame.py
	__helpers.py
		FUNCTION(S):
			StripAnsi -> src/utilities/__helpers.py
			cap -> src/utilities/__helpers.py
		CONSTANTS(S)/GLOBAL(S):
			ANSI_RE -> src/utilities/__helpers.py
			THIRD_PARTY_LOG_LEVEL -> src/utilities/__helpers.py
			THIRD_PARTY_LOGGERS -> src/utilities/__helpers.py
	__init__.py
	__sysArguments.py
		FUNCTION(S):
			RebuildArguments -> src/utilities/__sysArguments.py
			ProcessArguments -> src/utilities/__sysArguments.py
	__time.py
		FUNCTION(S):
			fromNanoSeconds -> src/utilities/__time.py

src/utilities/asyncADB:
	__asyncADB.py
		FUNCTION(S):
			ADBDevice -> src/utilities/asyncADB/__asyncADB.py
			dirInfo -> src/utilities/asyncADB/__asyncADB.py
			pushFile -> src/utilities/asyncADB/__asyncADB.py
			ADBDevices -> src/utilities/asyncADB/__asyncADB.py
			ADBShell -> src/utilities/asyncADB/__asyncADB.py
			Devices -> src/utilities/asyncADB/__asyncADB.py
	__init__.py

src/utilities/generic:
	__generic.py
		FUNCTION(S):
			isAnInstance -> src/utilities/generic/__generic.py
			getGenericType -> src/utilities/generic/__generic.py
	__init__.py

src/utilities/image:
	__converter.py
		FUNCTION(S):
			toPNG -> src/utilities/image/__converter.py
			compareImage -> src/utilities/image/__converter.py
		CONSTANTS(S)/GLOBAL(S):
			PNG_MODE -> src/utilities/image/__converter.py
	__init__.py

src/utilities/io:
	__filesAndDirectory.py
		FUNCTION(S):
			discoverFiles -> src/utilities/io/__filesAndDirectory.py
			discoverFiles -> src/utilities/io/__filesAndDirectory.py
			discoverFiles -> src/utilities/io/__filesAndDirectory.py
			validateDirectory -> src/utilities/io/__filesAndDirectory.py
			flattenDirectory -> src/utilities/io/__filesAndDirectory.py
			flattenDirectory -> src/utilities/io/__filesAndDirectory.py
			flattenDirectory -> src/utilities/io/__filesAndDirectory.py
			flattenDirectory -> src/utilities/io/__filesAndDirectory.py
	__init__.py
	__io.py
		FUNCTION(S):
			getAssetPath -> src/utilities/io/__io.py
			getStylePath -> src/utilities/io/__io.py
			getFontPath -> src/utilities/io/__io.py
			getICONPath -> src/utilities/io/__io.py
			getConfigPath -> src/utilities/io/__io.py
			getStyleSheet -> src/utilities/io/__io.py
			LoadCFG -> src/utilities/io/__io.py
			SaveCFG -> src/utilities/io/__io.py
		CONSTANTS(S)/GLOBAL(S):
			ASSETSDIR -> src/utilities/io/__io.py
			CONFIGDIR -> src/utilities/io/__io.py
			FONTDIR -> src/utilities/io/__io.py
			STYLEDIR -> src/utilities/io/__io.py
			ICONDIR -> src/utilities/io/__io.py

src/utilities/math:
	__init__.py
	__minimum.py
		FUNCTION(S):
			minimumFloorDivisble -> src/utilities/math/__minimum.py

src/utilities/module:
	__init__.py
	__module.py
		CLASSE(S):
			launchModule -> src/utilities/module/__module.py
		FUNCTION(S):
			resolveClass -> src/utilities/module/__module.py

src/utilities/page:
	__contents.py
		FUNCTION(S):
			newRow -> src/utilities/page/__contents.py
	__defsAndConsts.py
		CONSTANTS(S)/GLOBAL(S):
			DEF_ROW_MARGINS -> src/utilities/page/__defsAndConsts.py
			DEF_LAYOUT_SPACING -> src/utilities/page/__defsAndConsts.py
			ROW_HEIGHT -> src/utilities/page/__defsAndConsts.py
	__init__.py

src/utilities/pyav:
	__init__.py
	__pyAV.py
		FUNCTION(S):
			getGPUDevices -> src/utilities/pyav/__pyAV.py
			getCUDADevices -> src/utilities/pyav/__pyAV.py
			createCodecContext -> src/utilities/pyav/__pyAV.py

src/utilities/types/qt:
	__init__.py
	__qt.py
		CONSTANTS(S)/GLOBAL(S):
			ROWTYPE -> src/utilities/types/qt/__qt.py
			LAYOUTDIRECTION -> src/utilities/types/qt/__qt.py
			POLICY -> src/utilities/types/qt/__qt.py
			ALIGNMENT -> src/utilities/types/qt/__qt.py
			ICONTYPE -> src/utilities/types/qt/__qt.py

src/utilities/types/typeCheck:
	__init__.py
	__typeChecks.py
		FUNCTION(S):
			isJSON -> src/utilities/types/typeCheck/__typeChecks.py
			isPathLike -> src/utilities/types/typeCheck/__typeChecks.py
			isNoOpMethod -> src/utilities/types/typeCheck/__typeChecks.py
			isUnion -> src/utilities/types/typeCheck/__typeChecks.py
			isAny -> src/utilities/types/typeCheck/__typeChecks.py
			isNone -> src/utilities/types/typeCheck/__typeChecks.py
			isListOfT -> src/utilities/types/typeCheck/__typeChecks.py
			_isStandardType -> src/utilities/types/typeCheck/__typeChecks.py
			_isGenericType -> src/utilities/types/typeCheck/__typeChecks.py
			Is -> src/utilities/types/typeCheck/__typeChecks.py

```
