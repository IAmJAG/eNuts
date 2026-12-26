# ==================================================================================
import asyncio
import json
import os
import shutil

# ==================================================================================
from asyncio import Task
from pathlib import Path

# ==================================================================================
from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QBoxLayout,
    QComboBox,
    QFrame,
    QGroupBox,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QRadioButton,
    QSizePolicy,
    QSpinBox,
)

# ==================================================================================
from jAGFx.logging import error, trace
from jAGFx.workflow import workflowMethod
from jAGQt.types.interface.widgets.commandBar import iCommandBarButton
from jAGQt.widgets.commandBar import CommandBarButton
from jAGQt.widgets.page import Page
from utilities import createTask

# ==================================================================================
from ...types import ICON_TYPE


# ==================================================================================
class _ProgressBridge(QObject):
    started = Signal(dict)
    epoch = Signal(dict)


class Training(Page):
    def __init__(
        self,
        title: str,
        description: str = "",
        icon: ICON_TYPE | None = None,
        commandBarOn: bool = False,
        id: str | None = None,
        *args,
        **kwargs,
    ) -> None:
        super().__init__(
            title=title, description=description, icon=icon, commandBarOn=commandBarOn,
            id=id, *args, **kwargs,
        )

    # ==============================================================================
    @workflowMethod
    def InitializeUI(self) -> None:
        super().InitializeUI()
        self.Layout.setDirection(QBoxLayout.Direction.TopToBottom)
        self.Layout.setSpacing(8)
        self.Layout.setContentsMargins(8, 16, 8, 16)

        group: QGroupBox = QGroupBox("Models")
        groupLayout: QBoxLayout = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        groupLayout.setContentsMargins(4, 0, 0, 0)
        groupLayout.setSpacing(8)

        rbClassifier: QRadioButton = QRadioButton("Screen Classifier")
        rbDetector: QRadioButton = QRadioButton("Image detector")
        rbClassifier.setChecked(True)

        groupLayout.addWidget(rbClassifier)
        groupLayout.addWidget(rbDetector)
        groupLayout.addStretch()
        group.setLayout(groupLayout)

        frame: QFrame = QFrame()
        frame.setFixedHeight(60)
        frame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        frameLayout: QBoxLayout = QBoxLayout(QBoxLayout.Direction.TopToBottom)
        frameLayout.setContentsMargins(0, 0, 0, 0)
        frameLayout.setSpacing(4)
        frameLayout.addWidget(group)
        frame.setLayout(frameLayout)

        # --- Dataset folder combo ---------------------------------------------
        dsDirectory: Path = Path("assets/dataset/classifier")
        os.makedirs(dsDirectory, exist_ok=True)

        cboDataset: QComboBox = QComboBox()
        for path in sorted(dsDirectory.iterdir()):
            if path.is_dir():
                cboDataset.addItem(path.name, str(path))

        dsLayout: QBoxLayout = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        dsLayout.setContentsMargins(0, 0, 0, 0)
        dsLayout.setSpacing(5)

        dsLayout.addWidget(QLabel("Dataset: "))
        dsLayout.addWidget(cboDataset)
        dsLayout.addStretch()

        dsFrame: QFrame = QFrame()
        dsFrame.setFixedHeight(30)
        dsFrame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        dsFrame.setLayout(dsLayout)

        # --- Epoch count -------------------------------------------------------
        spnEpochs: QSpinBox = QSpinBox()
        spnEpochs.setRange(1, 10000)
        spnEpochs.setValue(30)

        epochLayout: QBoxLayout = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        epochLayout.setContentsMargins(0, 0, 0, 0)
        epochLayout.setSpacing(5)

        epochLayout.addWidget(QLabel("Epochs: "))
        epochLayout.addWidget(spnEpochs)
        epochLayout.addStretch()

        epochFrame: QFrame = QFrame()
        epochFrame.setFixedHeight(30)
        epochFrame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        epochFrame.setLayout(epochLayout)

        btnTrain: QPushButton | CommandBarButton = CommandBarButton("Train")

        self._bridge: _ProgressBridge = _ProgressBridge()
        self._bridge.started.connect(self._onStart)
        self._bridge.epoch.connect(self._onEpoch)

        def _train():
            def _afterTrain(task: Task):
                btnTrain.setEnabled(True)
                group.setEnabled(True)
                cboDataset.setEnabled(True)
                spnEpochs.setEnabled(True)

            async def _train(_model: str):
                loop = asyncio.get_running_loop()
                if _model == "classifier":
                    try:
                        self._statusLabel.setText("Training...")

                        def _progress(info):
                            if info.get("type") == "start":
                                self._bridge.started.emit(info)
                            else:
                                self._bridge.epoch.emit(info)

                        await self._train(cboDataset.currentData(), spnEpochs.value(), _progress)

                        self._statusLabel.setText("Done")
                        trace("Classifier training complete")

                    except Exception as ex:
                        self._statusLabel.setText("Error")
                        error(f"Classifier training failed: {ex}")

                elif _model == "detector":
                    self._statusLabel.setText("Error")
                    raise NotImplementedError("Detector training is not implemented")

                else:
                    self._statusLabel.setText("Error")
                    raise ValueError(f"Unsupported model: {_model}")

            model: str = "classifier" if rbClassifier.isChecked() else "detector"

            btnTrain.setEnabled(False)
            group.setEnabled(False)
            cboDataset.setEnabled(False)
            spnEpochs.setEnabled(False)
            task: Task = createTask(_train, model)
            task.add_done_callback(_afterTrain)

        btnTrain.clicked.connect(_train)

        self.addWidget(frame)
        self.addWidget(dsFrame)
        self.addWidget(epochFrame)

        self._samplesLabel: QLabel = QLabel("Total samples: 0")
        self.addWidget(self._samplesLabel)

        self._perClassLabel: QLabel = QLabel("Per class: -")
        self.addWidget(self._perClassLabel)

        self._epochLabel: QLabel = QLabel("Current epoch: 0")
        self.addWidget(self._epochLabel)

        self._logBox: QPlainTextEdit = QPlainTextEdit()
        self._logBox.setReadOnly(True)
        self._logBox.setMinimumHeight(120)
        self.addWidget(self._logBox)

        self._statusLabel: QLabel = QLabel("Idle")
        self._statusLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.addWidget(self._statusLabel)

        self.addSpacer()

        self.addCommand(btnTrain, "base")
        self.addCommandStretch()

    async def _train(self, datasetPath: str, epochs: int = 30, progressCallback=None) -> None:
        dataset = Path(datasetPath)
        if not dataset.is_dir():
            raise FileNotFoundError(f"Dataset directory not found: {dataset}")

        from fluxCore.policy.classifier import Trainer

        modelsDir = Path("assets/models/classifier")
        modelsDir.mkdir(parents=True, exist_ok=True)
        checkpointPath = modelsDir / f"{dataset.name}.pt"

        loop = asyncio.get_running_loop()
        trainer = Trainer(dataset, checkpointPath, device="cpu")

        def _run() -> list[dict]:
            return trainer.train(epochs=epochs, progressCallback=progressCallback)

        history = await loop.run_in_executor(None, _run)

        trace(f"Classifier training complete: {checkpointPath} ({len(history)} epochs)")

    def _onStart(self, info: dict) -> None:
        self._samplesLabel.setText(f"Total samples: {info.get('total_samples', 0)}")
        pc = info.get("per_class", {})
        self._perClassLabel.setText("Per class: " + ", ".join(f"{k}:{v}" for k, v in pc.items()))
        self._epochLabel.setText(f"Current epoch: 0/{info.get('epochs', 0)}")

    def _onEpoch(self, info: dict) -> None:
        epoch = int(info.get("epoch", 0))
        epochs = int(info.get("epochs", 0))
        self._epochLabel.setText(f"Current epoch: {epoch}/{epochs}")
        line = (
            f"Epoch {epoch}/{epochs} | "
            f"train acc {info.get('train_accuracy', 0):.2%} loss {info.get('train_loss', 0):.4f} | "
            f"val acc {info.get('validation_accuracy', 0):.2%} loss {info.get('validation_loss', 0):.4f}"
        )
        self._logBox.appendPlainText(line)