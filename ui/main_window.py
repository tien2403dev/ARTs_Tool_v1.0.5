## SƯA DE HET SCROLL BAR TUNG HANDLER
from PyQt5.QtWidgets import (
    QWidget,
    QPushButton,
    QFileDialog,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QTableView,
    QMessageBox,
    QProgressBar,
    QTabWidget,
    QComboBox,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QScrollArea,
    QHeaderView,
    QFormLayout,

)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PyQt5.QtWidgets import QSizePolicy
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QLabel
from workers.import_worker import (
    ImportWorker
)

from services.sqlite_service import (
    SQLiteService
)

from ui.table_model import (
    TableModel
)


class MainWindow(QWidget):

    def __init__(self):

        super().__init__()

        self.db = SQLiteService()
        self.loading_filters = False

        self.init_ui()
        self._scrap_codes_cache = None

    def init_ui(self):

        self.resize(
            1400,
            800
        )

        self.setWindowTitle(
            "ARTs App"
        )

        self.btn_load = QPushButton(
            "Load Excel Files"
        )

        self.progress = QProgressBar()
        #BO LOC
        # =====================

        self.cmb_eqp = QComboBox()
        self.cmb_handler = QComboBox()
        self.cmb_zone = QComboBox()
        self.cmb_slot = QComboBox()
        self.cmb_model = QComboBox()
        self.cmb_date = QComboBox()
        #bộ lọc mã lỗi
        self.scrap_filter = QListWidget()
        self.scrap_filter.setMaximumWidth(180)
        self.scrap_filter.setMinimumWidth(150)
        self.scrap_filter.setFixedHeight(80)


        for combo in [
            self.cmb_eqp,
            self.cmb_handler,
            self.cmb_zone,
            self.cmb_slot,
            self.cmb_model,
            self.cmb_date
        ]:
            combo.setMinimumHeight(28)
            combo.setMinimumWidth(200)
            combo.addItem("All")
        #TẠO LAYOUT CHO BỘ LỌC
        filter_layout = QGridLayout()

        filter_layout.addWidget(
            QLabel("EQP"),
            0,
            0
        )

        filter_layout.addWidget(
            self.cmb_eqp,
            0,
            1
        )

        filter_layout.addWidget(
            QLabel("Handler"),
            0,
            2
        )

        filter_layout.addWidget(
            self.cmb_handler,
            0,
            3
        )

        filter_layout.addWidget(
            QLabel("Zone"),
            0,
            4
        )

        filter_layout.addWidget(
            self.cmb_zone,
            0,
            5
        )

        filter_layout.addWidget(
            QLabel("Slot"),
            1,
            0
        )

        filter_layout.addWidget(
            self.cmb_slot,
            1,
            1
        )

        filter_layout.addWidget(
            QLabel("Model"),
            1,
            2
        )

        filter_layout.addWidget(
            self.cmb_model,
            1,
            3
        )

        filter_layout.addWidget(
            QLabel("Date"),
            1,
            4
        )

        filter_layout.addWidget(
            self.cmb_date,
            1,
            5
        )
        ##ERROR CODE
        filter_layout.addWidget(
            QLabel("Error Code"),
            0,
            6
        )

        filter_layout.addWidget(
            self.scrap_filter,
            0,
            7,
            3,
            1
        )

        filter_layout.setHorizontalSpacing(
            15
        )

        filter_layout.setVerticalSpacing(
            20
        )

        self.tabs = QTabWidget()
        # =====================
        # TABS
        # =====================

        self.input_table = QTableView()

        self.summary_title = QLabel()

        self.summary_table = QTableView()
        self.ppm_title = QLabel()
        self.ppm_title.setStyleSheet(
            """
            font-weight: bold;
            font-size: 12px;
            """
        )
        self.ppm_table = QTableView()

        # self.analyze_table = QTableView()

        # self.analyze_page = QWidget()
        #
        # self.analyze_title = QLabel(
        #     "> Yield ARTs machine on month"
        # )
        #
        # self.analyze_title.setStyleSheet(
        #     """
        #     font-weight: bold;
        #     font-size: 14px;
        #     """
        # )
        #
        # self.analyze_table = QTableView()
        #
        # analyze_layout = QVBoxLayout()
        #
        # analyze_layout.addWidget(
        #     self.analyze_title
        # )
        #
        # analyze_layout.addWidget(
        #     self.analyze_table
        # )
        #
        # self.analyze_page.setLayout(
        #     analyze_layout
        # )
        # self.tabs.addTab(
        #     self.analyze_page,
        #     "Analyze"
        # )
        # ==========================
        # ANALYZE TAB
        # ==========================

        self.analyze_page = QWidget()

        self.analyze_layout = QVBoxLayout()

        # Yield ARTs table

        self.analyze_title = QLabel(
            "Yield ARTs machine on month"
        )

        self.analyze_title.setStyleSheet(
            """
            font-size: 14px;
            font-weight: bold;
            """
        )

        self.analyze_table = QTableView()

        self.analyze_layout.addWidget(
            self.analyze_title
        )
        from widgets.yield_chart import YieldChart

        self.chart = YieldChart()

        # row_layout = QHBoxLayout()
        #
        # row_layout.addWidget(
        #     self.analyze_table,
        #     1
        # )
        #
        # row_layout.addWidget(
        #     self.chart,
        #     3
        # )
        #
        # self.analyze_layout.addLayout(
        #     row_layout
        # )
        row_layout = QHBoxLayout()

        row_layout.addWidget(
            self.chart,
            4
        )
        row_layout.addWidget(
            self.analyze_table,
            2
        )

        self.analyze_row_widget = QWidget()
        self.analyze_row_widget.setLayout(
            row_layout
        )

        self.analyze_layout.addWidget(
            self.analyze_row_widget
        )
        self.analyze_layout.addStretch()
        # khoảng cách để sau này thêm bảng mới

        self.analyze_layout.addSpacing(
            20
        )

        self.analyze_page.setLayout(
            self.analyze_layout
        )

        # Scroll giống tab Handler

        self.analyze_scroll = QScrollArea()

        self.analyze_scroll.setWidgetResizable(
            True
        )

        self.analyze_scroll.setWidget(
            self.analyze_page
        )
        self.analyze_table.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Fixed
        )

        self.chart.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Fixed
        )

        self.tabs.addTab(
            self.analyze_scroll,
            "Analyze"
        )



        self.tabs.addTab(
            self.input_table,
            "Input"
        )

        ##thay để add được nhiều widget
        self.handler_page = QWidget()

        handler_layout = QVBoxLayout()
        #them nhieu bang cho tabhandler
        self.handler_groups = []

        for handler_no in range(1, 5):
            monthly_title = QLabel()

            daily_title = QLabel()
            monthly_table = QTableView()
            daily_table = QTableView()

            monthly_table.setVerticalScrollBarPolicy(
                Qt.ScrollBarAlwaysOff
            )

            daily_table.setVerticalScrollBarPolicy(
                Qt.ScrollBarAlwaysOff
            )
            monthly_title.setStyleSheet(
                """
                font-weight: bold;
                font-size: 12px;
                """
            )

            daily_title.setStyleSheet(
                """
                font-weight: bold;
                font-size: 12px;
                """
            )
            monthly_layout = QVBoxLayout()

            monthly_layout.addWidget(
                monthly_title
            )

            monthly_layout.addWidget(
                monthly_table
            )
            daily_layout = QVBoxLayout()

            daily_layout.addWidget(
                daily_title
            )

            daily_layout.addWidget(
                daily_table
            )

            row_layout = QHBoxLayout()

            row_layout.addLayout(
                monthly_layout,
                1
            )

            row_layout.addLayout(
                daily_layout,
                1
            )
            self.handler_groups.append(
                {
                    "monthly_title": monthly_title,
                    "monthly_table": monthly_table,

                    "daily_title": daily_title,
                    "daily_table": daily_table
                }
            )
            handler_layout.addLayout(
                row_layout
            )
            handler_layout.addSpacing(20)

        self.handler_page.setLayout(
            handler_layout
        )

        # ==========================
        # Scroll Area cho Handler
        # ==========================

        self.handler_scroll = QScrollArea()

        self.handler_scroll.setWidget(
            self.handler_page
        )

        self.handler_scroll.setWidgetResizable(
            True
        )

        self.tabs.addTab(
            self.handler_scroll,
            "Handler"
        )
        ###summary
        self.summary_page = QWidget()

        summary_layout = QVBoxLayout()

        self.summary_title.setStyleSheet(
            """
            font-weight: bold;
            font-size: 12px;
            """
        )

        summary_layout.addWidget(
            self.summary_title
        )

        summary_layout.addWidget(
            self.summary_table
        )

        summary_layout.addWidget(
            self.ppm_title
        )

        summary_layout.addWidget(
            self.ppm_table
        )
        ####HIEN THI YEILD VA PPM CHO 4 HANDLER
        self.handler_summary_groups = []
        for handler_no in range(1, 5):
            handler_title = QLabel(
                f"Handler {handler_no}"
            )

            handler_title.setStyleSheet(
                """
                font-size: 14px;
                font-weight: bold;
                """
            )

            error_title = QLabel()
            error_title.setStyleSheet(
                """
                font-weight: bold;
                font-size: 12px;
                """
            )

            ppm_title = QLabel()
            ppm_title.setStyleSheet(
                """
                font-weight: bold;
                font-size: 12px;
                """
            )

            error_table = QTableView()

            ppm_table = QTableView()

            summary_layout.addWidget(
                handler_title
            )

            summary_layout.addWidget(
                error_title
            )

            summary_layout.addWidget(
                error_table
            )

            summary_layout.addWidget(
                ppm_title
            )

            summary_layout.addWidget(
                ppm_table
            )

            summary_layout.addSpacing(
                20
            )

            self.handler_summary_groups.append(
                {
                    "error_title": error_title,
                    "error_table": error_table,
                    "ppm_title": ppm_title,
                    "ppm_table": ppm_table
                }
            )

        self.summary_page.setLayout(
            summary_layout
        )
        scroll = QScrollArea()

        scroll.setWidgetResizable(
            True
        )

        scroll.setWidget(
            self.summary_page
        )

        self.tabs.addTab(
            scroll,
            "Summary"
        )

        layout = QVBoxLayout()

        layout.addWidget(
            self.btn_load
        )

        layout.addWidget(
            self.progress
        )

        layout.addLayout(
            filter_layout
        )

        layout.addWidget(
            self.tabs
        )

        self.setLayout(layout)

        self.btn_load.clicked.connect(
            self.load_files
        )
        ####THAY DOI DU LIEU CHO HANDLER KHI LOC EQP (TAB HANDLER)
        self.cmb_eqp.currentIndexChanged.connect(
            self.load_handler_table
        )
        self.cmb_date.currentIndexChanged.connect(
            self.load_handler_table
        )
        ####THAY DOI DU LIEU CHO HANDLER KHI LOC EQP (TAB SUMMARY)
        self.cmb_eqp.currentIndexChanged.connect(
            self.load_summary_table
        )
        self.cmb_eqp.currentIndexChanged.connect(
            self.load_handler_summary_tables
        )
        ##tab analyze
        # self.cmb_eqp.currentIndexChanged.connect(
        #     self.load_analyze_table
        # )

    def load_files(self):

        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Select Excel Files",
            "",
            "Excel Files (*.xlsx *.xls)"
        )

        if not files:
            return

        self.worker = ImportWorker(
            files
        )

        self.worker.progress.connect(
            self.progress.setValue
        )

        self.worker.finished.connect(
            self.load_table
        )

        self.worker.error.connect(
            self.show_error
        )

        self.worker.start()

    def load_table(self):

        ##khong hien thi len input nua
        data = self.db.get_all_data()

        headers = self.db.get_headers()

        model = TableModel(
            data,
            headers
        )

        self.input_table.setModel(model)

        self.loading_filters = True

        self.load_filter_values()

        self.load_scrap_filter()

        self.loading_filters = False
        self.load_handler_table()
        ##tab analyze
        self.load_analyze_table()
        # self.load_analyze_table()


        QMessageBox.information(
            self,
            "Done",
            "Import Success"
        )

    ####LOAD DỮ LIỆU CHO BỘ LỌC
    def load_filter_values(self):

        self.cmb_eqp.blockSignals(True)
        self.cmb_eqp.clear()
        self.cmb_handler.clear()
        self.cmb_zone.clear()
        self.cmb_slot.clear()
        self.cmb_model.clear()
        self.cmb_date.clear()

        self.cmb_eqp.addItem("Chọn EQP")
        self.cmb_handler.addItem("Chọn Handler")
        self.cmb_zone.addItem("Chọn Zone")
        self.cmb_slot.addItem("Chọn Slot")
        self.cmb_model.addItem("Chọn Model")
        self.cmb_date.addItem("Chọn ngày")

        self.cmb_eqp.addItems(
            self.db.get_distinct_values(
                "EQP"
            )
        )

        self.cmb_handler.addItems(
            self.db.get_distinct_values(
                "Handler"
            )
        )

        self.cmb_zone.addItems(
            self.db.get_distinct_values(
                "ZONE"
            )
        )

        self.cmb_slot.addItems(
            self.db.get_distinct_values(
                "SLOT"
            )
        )

        self.cmb_model.addItems(
            self.db.get_distinct_values(
                "Model"
            )
        )

        self.cmb_date.addItems(
            self.db.get_distinct_values(
                "File_Date"
            )
        )
        self.cmb_eqp.blockSignals(False)
    ##LOAD dữ liệu cho mã lỗi
    def load_scrap_filter(self):

        self.scrap_filter.clear()

        codes = self.db.get_scrap_codes()

        for code in codes:
            item = QListWidgetItem(code)

            item.setCheckState(
                0
            )

            self.scrap_filter.addItem(
                item
            )

    def show_error(
        self,
        msg
    ):

        QMessageBox.critical(
            self,
            "Error",
            msg
        )

    ########LOAD DU LIEU CHO HANDLER (TAB HANDLER)
    def load_handler_table(self):

        if self.loading_filters:
            return

        eqp = self.cmb_eqp.currentText()

        date = self.cmb_date.currentText()

        if eqp in ["", "Chọn EQP"]:

            headers = [
                "Zone",
                "In",
                "Pass",
                "Fail",
                "Yield"
            ]

            for group in self.handler_groups:
                group["monthly_table"].setModel(
                    TableModel([], headers)
                )

                group["daily_table"].setModel(
                    TableModel([], headers)
                )

                group["monthly_title"].setText("")
                group["daily_title"].setText("")

            return

        headers = [
            "Zone",
            "In",
            "Pass",
            "Fail",
            "Yield"
        ]

        for handler_no in range(1, 5):

            group = self.handler_groups[
                handler_no - 1
                ]

            group[
                "monthly_title"
            ].setText(
                f"Handler {handler_no} Monthly Yield by Zone | EQP: {eqp}"
            )

            if date in ["", "Chọn ngày"]:

                group[
                    "daily_title"
                ].setText(
                    f"Handler {handler_no} Daily Yield by Zone | EQP: {eqp}"
                )

            else:

                group[
                    "daily_title"
                ].setText(
                    f"Handler {handler_no} Daily Yield by Zone | EQP: {eqp} & Date: {date}"
                )

            monthly_data = (
                self.db.get_handler_monthly_summary(
                    eqp,
                    handler_no
                )
            )

            group[
                "monthly_table"
            ].setModel(
                TableModel(
                    monthly_data,
                    headers
                )
            )
            group[
                "monthly_table"
            ].resizeColumnsToContents()

            group["monthly_table"].resizeRowsToContents()
            monthly_table = group["monthly_table"]

            monthly_height  = (
                    monthly_table.horizontalHeader().height()
                    + monthly_table.horizontalHeader().height()
                    # + 10
            )

            for row in range(monthly_table.model().rowCount()):
                monthly_height  += monthly_table.rowHeight(row)

            monthly_table.setFixedHeight(monthly_height )
            monthly_table.verticalHeader().setSectionResizeMode(
                QHeaderView.Stretch
            )


            if date in [
                "",
                "Chọn ngày"
            ]:

                daily_data = []

            else:

                daily_data = (
                    self.db.get_handler_daily_summary(
                        eqp,
                        handler_no,
                        date
                    )
                )

            group[
                "daily_table"
            ].setModel(
                TableModel(
                    daily_data,
                    headers
                )
            )
            group[
                "daily_table"
            ].resizeColumnsToContents()

            group["daily_table"].resizeRowsToContents()
            daily_table = group["daily_table"]

            daily_table.setFixedHeight(monthly_height)
            daily_table.verticalHeader().setSectionResizeMode(
                QHeaderView.Stretch
            )

    ####LOAD DU LIEU TAB SUMMARY (TAT CA)
    def load_summary_table(self):

        eqp = self.cmb_eqp.currentText()
        # if eqp in ["", "Chọn EQP"]:
        #     self.summary_title.setText(
        #         "Daily Yield & Error Summary by EQP"
        #     )
        #
        #     return
        if eqp in ["", "Chọn EQP"]:
            self.summary_title.setText(
                "Daily Yield & Error Summary by EQP"
            )

            self.ppm_title.setText(
                "Daily Error PPM Summary by EQP"
            )

            empty_headers = [
                "Date",
                "In",
                "Out",
                "Fail",
                "Cum Yield"
            ]

            self.summary_table.setModel(
                TableModel(
                    [],
                    empty_headers
                )
            )

            self.ppm_table.setModel(
                TableModel(
                    [],
                    empty_headers
                )
            )

            self.summary_table.setFixedHeight(400)

            self.ppm_table.setFixedHeight(400)

            return

        self.summary_title.setText(
            f"Daily Yield & Error Summary by EQP | EQP = {eqp}"
        )

        if eqp in [
            "",
            "Chọn EQP"
        ]:
            return

        headers = self.db.get_summary_headers()

        data = self.db.get_summary_data(
            eqp
        )

        model = TableModel(
            data,
            headers,
            highlight_errors=True
        )

        self.summary_table.setModel(
            model
        )
        self.summary_table.resizeRowsToContents()

        height = (
                self.summary_table.horizontalHeader().height()
                +
                self.summary_table.rowHeight(0)
                * len(data)
                + 5
        )

        self.summary_table.setFixedHeight(
            height
        )

        self.summary_table.resizeColumnsToContents()
        self.summary_table.verticalHeader().setDefaultSectionSize(
            18
        )
        self.summary_table.setVerticalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        self.summary_table.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        ####PPM
        self.ppm_title.setText(
            f"Daily Error PPM Summary by EQP | EQP = {eqp}"
        )
        ppm_headers = self.db.get_ppm_headers()

        ppm_data = self.db.get_ppm_summary_data(
            data
        )

        self.ppm_table.setModel(
            TableModel(
                ppm_data,
                ppm_headers,
                highlight_errors=True
            )
        )

        self.ppm_table.resizeColumnsToContents()
        self.ppm_table.verticalHeader().setDefaultSectionSize(
            18
        )
        self.ppm_table.setVerticalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        self.ppm_table.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )
        self.ppm_table.resizeRowsToContents()

        height = (
                self.ppm_table.horizontalHeader().height()
                +
                self.ppm_table.rowHeight(0)
                * len(ppm_data)
                + 5
        )

        self.ppm_table.setFixedHeight(
            height
        )
    ####LOAD DU LIEU TAB SUMMARY (4 HANDLER)
    def load_handler_summary_tables(self):

        eqp = self.cmb_eqp.currentText()

        # if eqp in ["", "Chọn EQP"]:
        #     return
        if eqp in ["", "Chọn EQP"]:

            headers = [
                "Date",
                "In",
                "Out",
                "Fail",
                "Cum Yield"
            ]

            for handler_no in range(1, 5):
                group = self.handler_summary_groups[
                    handler_no - 1
                    ]

                group["error_title"].setText("")
                group["ppm_title"].setText("")

                group["error_table"].setModel(
                    TableModel(
                        [],
                        headers
                    )
                )

                group["ppm_table"].setModel(
                    TableModel(
                        [],
                        headers
                    )
                )

                group["error_table"].setFixedHeight(400)
                group["ppm_table"].setFixedHeight(400)

            return

        headers = self.db.get_summary_headers()

        for handler_no in range(1, 5):
            group = self.handler_summary_groups[
                handler_no - 1
                ]

            group["error_title"].setText(
                f"Handler {handler_no} Daily Error Summary | EQP = {eqp}"
            )

            error_data = self.db.get_handler_summary_data(
                eqp,
                handler_no
            )

            ppm_data = self.db.get_handler_ppm_summary_data(
                error_data
            )

            group["error_table"].setModel(
                TableModel(
                    error_data,
                    headers,
                    highlight_errors=True
                )
            )

            group["error_table"].resizeColumnsToContents()
            group["error_table"].resizeRowsToContents()

            error_height = (
                    group["error_table"].horizontalHeader().height()
                    +
                    group["error_table"].rowHeight(0)
                    * len(error_data)
                    + 5
            )

            group["error_table"].setFixedHeight(
                error_height
            )

            group["ppm_title"].setText(
                f"Handler {handler_no} Daily PPM Summary | EQP = {eqp}"
            )

            group["ppm_table"].setModel(
                TableModel(
                    ppm_data,
                    headers,
                    highlight_errors=True

                )
            )

            group["ppm_table"].resizeColumnsToContents()
            group["ppm_table"].resizeRowsToContents()

            ppm_height = (
                    group["ppm_table"].horizontalHeader().height()
                    +
                    group["ppm_table"].rowHeight(0)
                    * len(ppm_data)
                    + 5
            )

            group["ppm_table"].setFixedHeight(
                ppm_height
            )
    ###load summary analyze
    def load_analyze_table(self):

        self.analyze_title.setText(
            "Yield ARTs machine on month"
        )

        headers = self.db.get_monthly_eqp_headers()

        data = self.db.get_monthly_eqp_summary()

        self.analyze_table.setModel(
            TableModel(
                data,
                headers
            )
        )
        self.analyze_table.resizeRowsToContents()

        # height = self.analyze_table.horizontalHeader().height()
        #
        # for row in range(
        #         self.analyze_table.model().rowCount()
        # ):
        #     height += self.analyze_table.rowHeight(row)
        #
        # height += 5
        # self.analyze_table.setFixedHeight(height)
        #
        # self.chart.setMinimumHeight(height)
        # self.chart.setMaximumHeight(height)

        # self.analyze_row_widget.setFixedHeight(height + 10)

        self.chart.plot_data(data)
        self.analyze_table.setFixedHeight(550)

        self.chart.setMinimumHeight(550)
        self.chart.setMaximumHeight(550)

        self.analyze_row_widget.setFixedHeight(550)