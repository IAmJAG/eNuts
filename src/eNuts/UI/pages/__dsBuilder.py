# ==================================================================================
import os
from asyncio import Task
from pathlib import Path

# ==================================================================================
from PySide6.QtWidgets import (
    QBoxLayout,
    QComboBox,
    QFrame,
    QGroupBox,
    QLabel,
    QPushButton,
    QRadioButton,
    QSizePolicy,
)

# ==================================================================================
from jAGFx.logging import error, trace
from jAGFx.workflow import workflowMethod
from jAGQt.widgets.commandBar import CommandBarButton
from jAGQt.widgets.page import Page

# ==================================================================================
from ...types import ICON_TYPE
from .__const import DATA_ROOT, ROW_HEIGHT
from .__dsBuilderCore import DSBuilder


# ==================================================================================
class DSBuilder(Page):
    def __init__(
        self, title: str, description: str = "",
        icon: ICON_TYPE | None = None, commandBarOn: bool = False,
        id: str | None = None, *args, **kwargs,
    ) -> None:
        super().__init__(
            title=title, description=description, icon=icon,
            commandBarOn=commandBarOn, id=id, *args, **kwargs,  
        )
        self._progressBar = None
        self._activityLabel = None

    # ==============================================================================
    @workflowMethod
    def InitializeUI(self) -> None:
        super().InitializeUI()

        self.Layout.setDirection(QBoxLayout.Direction.TopToBottom)        
        self.Layout.setContentsMargins(8, 8, 8, 4)
        self.Layout.setSpacing(4)

        grpModel: QGroupBox = QGroupBox("Models")  # row 1
        layModel: QBoxLayout = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        layModel.setContentsMargins(4, 0, 0, 0)
        layModel.setSpacing(16)

        rbClassifier: QRadioButton = QRadioButton("Classifier")
        rbDetector: QRadioButton = QRadioButton("Detector")
        rbClassifier.setChecked(True)

        layModel.addWidget(rbClassifier)
        layModel.addWidget(rbDetector)
        layModel.addStretch()
        grpModel.setLayout(layModel)

        frmDataset: QFrame = QFrame()
        frmDataset.setFixedHeight(60)
        frmDataset.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        frameLayout: QBoxLayout = QBoxLayout(QBoxLayout.Direction.TopToBottom)
        frameLayout.setContentsMargins(0, 0, 0, 0)
        frameLayout.setSpacing(4)
        frameLayout.addWidget(grpModel)
        frame.setLayout(frameLayout)

        dsDirectory: Path = Path("assets/dataset")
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

        # progress + activity (Phase 8)
        from PySide6.QtWidgets import QProgressBar
        self._progressBar = QProgressBar()
        self._progressBar.setRange(0, 100)
        self._progressBar.setValue(0)
        self._activityLabel = QLabel("Idle")

        progressFrame = QFrame()
        pfLayout = QBoxLayout(QBoxLayout.Direction.TopToBottom)
        pfLayout.setContentsMargins(0, 0, 0, 0)
        pfLayout.setSpacing(2)
        pfLayout.addWidget(self._progressBar)
        pfLayout.addWidget(self._activityLabel)
        progressFrame.setLayout(pfLayout)

        btnGenerate: QPushButton | CommandBarButton = CommandBarButton("Generate")

        def _generate():
            def _afterGenerate(task: Task):
                btnGenerate.setEnabled(True)

            async def _generate(_model: str):
                datasetPath = cboDataset.currentData()
                dataset = Path(datasetPath).name if datasetPath else ""
                
                if not dataset: raise ValueError("No dataset selected")

                builder = DSBuilder(dataRoot=DATA_ROOT, datasetName=dataset)

                def onActivity(msg: str) -> None:
                    self._activityLabel.setText(msg)

                def onProgress(completed: int, total: int) -> None:
                    if total > 0:
                        self._progressBar.setValue(int(completed / total * 100))

                    else:
                        self._progressBar.setValue(0)

                if _model == "classifier":
                    try:
                        await builder.generate("", "",
                            onActivity=onActivity,
                            onProgress=onProgress,
                        )
                        trace("Classifier dataset generation complete")
                        self._activityLabel.setText("Build completed successfully.")
                        self._progressBar.setValue(100)
                    except Exception as ex:
                        error(f"Classifier dataset generation failed: {ex}")
                        self._activityLabel.setText(f"Build failed: {ex}")
                elif _model == "detector":
                    raise NotImplementedError("Detector dataset generation is not implemented")
                else:
                    raise ValueError(f"Unsupported model: {_model}")

            model: str = "classifier" if rbClassifier.isChecked() else "detector"

            btnGenerate.setEnabled(False)
            self._progressBar.setValue(0)
            self._activityLabel.setText("Starting build...")
            task: Task = createTask(_generate, model)
            task.add_done_callback(_afterGenerate)

        btnGenerate.clicked.connect(_generate)

        self.addWidget(frame)
        self.addWidget(dsFrame)
        self.addWidget(progressFrame)
        self.addSpacer()

        self.addCommand(btnGenerate, "base")
        self.addCommandStretch()

    # ==============================================================================
    @staticmethod
    def _parseYoloAnnotation(annPath: Path) -> list[dict]:
        from .__dsBuilderCore import DSBuilder
        return DSBuilder.parseAnnotation(annPath)
