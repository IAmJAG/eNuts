# ==================================================================================
import asyncio
import json
import os
import shutil

# ==================================================================================
from asyncio import Task
from pathlib import Path

# ==================================================================================
from PySide6.QtCore import QObject, Signal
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
    final = Signal(dict)


class Training(Page):
    def __init__(
        self, title: str, description: str = "", icon: ICON_TYPE | None = None,
        commandBarOn: bool = False, id: str | None = None, *args, **kwargs,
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
        self._bridge.final.connect(self._onFinal)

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
                        def _progress(info):
                            t = info.get("type")
                            if t == "start":
                                self._bridge.started.emit(info)

                            elif t == "final":
                                self._bridge.final.emit(info)

                            else:
                                self._bridge.epoch.emit(info)

                        await self._train(cboDataset.currentData(), spnEpochs.value(), _progress)
                        trace("Classifier training complete")

                    except Exception as ex:
                        error(f"Classifier training failed: {ex}")

                elif _model == "detector":
                    raise NotImplementedError("Detector training is not implemented")

                else:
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
        self._samplesLabel.setFixedHeight(30)
        self.addWidget(self._samplesLabel)

        self._perClassLabel: QLabel = QLabel("Per class: -")
        self._perClassLabel.setFixedHeight(30)
        self.addWidget(self._perClassLabel)

        self._trainAccLabel: QLabel = QLabel("Training accuracy: -")
        self._trainAccLabel.setFixedHeight(30)
        self.addWidget(self._trainAccLabel)

        self._valAccLabel: QLabel = QLabel("Validation accuracy: -")
        self._valAccLabel.setFixedHeight(30)
        self.addWidget(self._valAccLabel)

        self._epochLabel: QLabel = QLabel("Current epoch: 0")
        self._epochLabel.setFixedHeight(30)
        self.addWidget(self._epochLabel)

        self._logBox: QPlainTextEdit = QPlainTextEdit()
        self._logBox.setReadOnly(True)
        self._logBox.setMinimumHeight(120)
        self.addWidget(self._logBox, 1)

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

        trace(f"Classifier training complete: {checkpointPath} ({epochs} epochs)")

    def _onStart(self, info: dict) -> None:
        total = info.get("total_samples", 0)
        ot = info.get("original_train_samples", 0)
        ov = info.get("original_validation_samples", 0)
        bt = info.get("balanced_train_samples", 0)
        self._samplesLabel.setText(
            f"Total: {total} | Original train: {ot:0.003f} | Validation: {ov:0.003f} | Balanced train: {bt:0.003f}"
        )
        pc = info.get("per_class", {})
        self._perClassLabel.setText("Per class: " + ", ".join(f"{k}:{v}" for k, v in pc.items()))
        self._epochLabel.setText(f"Current epoch: {0:02d}/{info.get('epochs', 0)}")

    def _onEpoch(self, info: dict) -> None:
        if info.get("type") != "epoch": return
        epoch = int(info.get("epoch", 0))
        epochs = int(info.get("epochs", 0))
        self._epochLabel.setText(f"Current epoch: {epoch:02d}/{epochs}")
        self._trainAccLabel.setText(f"Training accuracy: {info.get('train_accuracy', 0):.2%}")
        self._valAccLabel.setText(f"Validation accuracy: {info.get('validation_accuracy', 0):.2%}")
        line = (
            f"Epoch {epoch:02d}/{epochs} | "
            f"train acc {info.get('train_accuracy', 0):.2%} loss {info.get('train_loss', 0):.4f} | "
            f"valid acc {info.get('validation_accuracy', 0):.2%} loss {info.get('validation_loss', 0):.4f}"
        )
        self._logBox.appendPlainText(line)

    def _onFinal(self, info: dict) -> None:
        acc = info.get("validation_accuracy", 0)
        self._valAccLabel.setText(f"Final validation accuracy: {acc:.2%}")
        pc = info.get("per_class", {})
        for name, d in pc.items():
            c = d.get("correct", 0)
            t = d.get("total", 0)
            a = d.get("accuracy", 0)
            self._logBox.appendPlainText(f"{name}: {c}/{t} ({a:.2%})")

        cm = info.get("confusion_matrix", [])
        classes = info.get("class_names", [])
        self._logBox.appendPlainText("Confusion matrix (rows=true, cols=pred):")
        self._logBox.appendPlainText(" " + " ".join(classes))
        for i, row in enumerate(cm):
            self._logBox.appendPlainText(f"{classes[i]} " + " ".join(str(x) for x in row))

