# ====================================================================================================
import os

# ====================================================================================================
from asyncio import Task
from pathlib import Path

# ====================================================================================================
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QBoxLayout,
    QComboBox,
    QFrame,
    QGroupBox,
    QLabel,
    QProgressBar,
    QPushButton,
    QRadioButton,
)

# ====================================================================================================
from jAGFx.logging import error, trace
from jAGFx.workflow import workflowMethod
from jAGQt.widgets.commandBar import CommandBarButton
from jAGQt.widgets.page import Page
from utilities.page import newRow
from utilities.types.qt import ALIGNMENT, LAYOUTDIRECTION, POLICY

# ====================================================================================================
from ...types import ICON_TYPE
from .__const import (
    PTH_DATASET,
)
from .__dsBuilderCore import DSBuilder


# ====================================================================================================
class DSBuilder(Page):
    _onGenClicked: Signal = Signal(QPushButton, str, str)
    def __init__(
        self, title: str, description: str = "", icon: ICON_TYPE | None = None,
        commandBarOn: bool = False, id: str | None = None, *args, **kwargs,        
    ) -> None:
        super().__init__(
            title=title, description=description, icon=icon,
            commandBarOn=commandBarOn, id=id, *args, **kwargs,  
        )
        self._model: str = self.Parent.setTabletTracking

    

    def _poplulateDSCombo(self) -> QComboBox:
        cbo: QComboBox = QComboBox()
        os.makedirs(PTH_DATASET, exist_ok=True)        
        for path in sorted(PTH_DATASET.iterdir()):
            if path.is_dir():
                cbo.addItem(path.name, str(path))                
        return cbo

    # ================================================================================================
    @workflowMethod
    def InitializeUI(self) -> None:
        super().InitializeUI()
        self.Layout.setDirection(QBoxLayout.Direction.TopToBottom)        
        self.Layout.setContentsMargins(8, 8, 8, 4)
        self.Layout.setSpacing(4)

        grpModel: QGroupBox = newRow(QGroupBox, "Models")
        layModel: QBoxLayout = grpModel.layout()
        layModel.setSpacing(16)        

        def _onRadClicked():
            ...
        
        radClassifier: QRadioButton = QRadioButton("Classifier")
        radDetector: QRadioButton = QRadioButton("Detector")

        layModel.addWidget(radClassifier)
        layModel.addWidget(radDetector)
        layModel.addStretch()

        grpModel.setLayout(layModel)  # ==============================================================

        frmDataset: QFrame = newRow(QFrame)
        layDataset: QBoxLayout = QBoxLayout(QBoxLayout.Direction.TopToBottom)
        layDataset.setContentsMargins(4, 0, 0, 0)
        layDataset.setSpacing(16)

        layDataset.addWidget(grpModel)
        frmDataset.setLayout(layDataset)  # ==========================================================
        
        cboDataset: QComboBox = self._poplulateDSCombo()        
        
        frmDataset: QFrame = newRow(QFrame)                
        dsLayout: QBoxLayout = frmDataset.layout()
        dsLayout.addWidget(QLabel("Dataset: "))
        dsLayout.addWidget(cboDataset)
        dsLayout.addStretch()
        
        frmDataset.setLayout(dsLayout)

        lblActivity: QLabel = QLabel("test")
        lblActivity.setAlignment(ALIGNMENT.AlignLeft  | ALIGNMENT.AlignTop)
        progressBar: QProgressBar = QProgressBar()
        progressBar.setRange(0, 100)
        progressBar.setValue(0)

        progFrame: QFrame = newRow(QFrame, vPolicy=POLICY.Expanding, direction=LAYOUTDIRECTION.TopToBottom)
        progFrame.setFixedHeight(16777215)
        progLayout = progFrame.layout()
        progLayout.addWidget(lblActivity, 1)
        progLayout.addWidget(progressBar)
        progFrame.setLayout(progLayout)

        self.addWidget(grpModel)
        self.addWidget(frmDataset)
        self.addWidget(progFrame)
        self.addSpacer()

        def _onGenClicked():
            model: str = "CLASSIFIER" if radClassifier.isChecked() else "DETECTOR"            
            dataset: str = cboDataset.currentData()
            self._onGenClicked.emit(btnGenerate, model, dataset)

        btnGenerate: QPushButton | CommandBarButton = CommandBarButton("Generate")        
        btnGenerate.clicked.connect(_onGenClicked)        
        
        self.addCommand(btnGenerate, "base")
        self.addCommandStretch()

    def _generate(self):
        ...
        
    #     async def _generate(_model: str):
    #         datasetPath = cboDataset.currentData()
    #         dataset = Path(datasetPath).name if datasetPath else ""
            
    #         if not dataset: raise ValueError("No dataset selected")

    #         builder = DSBuilder(dataRoot=DATA_ROOT, datasetName=dataset)

    #         def onActivity(msg: str) -> None:
    #             self._activityLabel.setText(msg)

    #         def onProgress(completed: int, total: int) -> None:
    #             if total > 0:
    #                 self._progressBar.setValue(int(completed / total * 100))

    #             else:
    #                 self._progressBar.setValue(0)

    #         if _model == "classifier":
    #             try:
    #                 await builder.generate("", "",
    #                     onActivity=onActivity,
    #                     onProgress=onProgress,
    #                 )
    #                 trace("Classifier dataset generation complete")
    #                 self._activityLabel.setText("Build completed successfully.")
    #                 self._progressBar.setValue(100)
    #             except Exception as ex:
    #                 error(f"Classifier dataset generation failed: {ex}")
    #                 self._activityLabel.setText(f"Build failed: {ex}")
    #         elif _model == "detector":
    #             raise NotImplementedError("Detector dataset generation is not implemented")
    #         else:
    #             raise ValueError(f"Unsupported model: {_model}")

    #     model: str = "classifier" if rbClassifier.isChecked() else "detector"

    #     btnGenerate.setEnabled(False)
    #     self._progressBar.setValue(0)
    #     self._activityLabel.setText("Starting build...")
    #     task: Task = createTask(_generate, model)
    #     task.add_done_callback(_afterGenerate)


    # # ====================================================================================================
    # @staticmethod
    # def _parseYoloAnnotation(annPath: Path) -> list[dict]:
    #     from .__dsBuilderCore import DSBuilder
    #     return DSBuilder.parseAnnotation(annPath)
