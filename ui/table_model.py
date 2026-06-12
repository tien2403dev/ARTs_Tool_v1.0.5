from PyQt5.QtCore import (
    Qt,
    QAbstractTableModel
)
from PyQt5.QtGui import QColor


class TableModel(
    QAbstractTableModel
):

    def __init__(
        self,
        data,
        headers,
        highlight_errors=False
    ):

        super().__init__()

        self._data = data

        self._headers = headers
        self.highlight_errors = highlight_errors

    def rowCount(
        self,
        parent=None
    ):
        return len(self._data)

    def columnCount(
        self,
        parent=None
    ):
        return len(self._headers)

    # def data(
    #     self,
    #     index,
    #     role
    # ):
    #
    #     if role == Qt.DisplayRole:
    #
    #         return str(
    #             self._data[
    #                 index.row()
    #             ][
    #                 index.column()
    #             ]
    #         )
    #
    #     return None
    def data(
            self,
            index,
            role
    ):

        value = self._data[
            index.row()
        ][
            index.column()
        ]

        if role == Qt.DisplayRole:
            return str(value)

        if role == Qt.TextAlignmentRole:
            return (
                    Qt.AlignCenter
                    | Qt.AlignVCenter
            )

        if (
                self.highlight_errors
                and role == Qt.BackgroundRole
        ):

            if index.column() >= 5:

                try:

                    if value != "" and int(value) > 0:
                        return QColor(
                            "#FFC7CE"
                        )

                except:
                    pass

        return None

    def headerData(
        self,
        section,
        orientation,
        role
    ):

        if (
            role == Qt.DisplayRole
        ):

            if orientation == Qt.Horizontal:

                return self._headers[
                    section
                ]

        return None