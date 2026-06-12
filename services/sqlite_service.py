import sqlite3
import sys
import os
from pathlib import Path



def get_app_dir():
    """
    Trả về thư mục gốc của ứng dụng.

    - Khi chạy bằng Python:
        ARTs_App/

    - Khi chạy bằng EXE:
        Thư mục chứa file exe
    """

    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent

    return Path(__file__).resolve().parent.parent


APP_DIR = get_app_dir()

# DB_DIR = APP_DIR / "database" db lưu trực tiếp trên project làm ảnh hưởng khi có nhiều người dùng
##update db lưu trên máy của từng người để không làm ảnh hương khi có nhiều nguowif dùng cùng lúc
DB_DIR = (
    Path(os.getenv("LOCALAPPDATA"))
    / "ARTs_App"
    / "database"
)

DB_PATH = DB_DIR / "app.db"


class SQLiteService:

    def __init__(self):

        DB_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        self.conn = sqlite3.connect(
            DB_PATH,
            check_same_thread=False
        )
        # CACHE
        self._scrap_codes_cache = None

        self.create_table()

    def create_table(self):

        cursor = self.conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

           
           
            File_Date TEXT,
           
            EQPID TEXT,
            LOTID TEXT,
            ZONE TEXT,
            SLOT TEXT,
            FULLSITE TEXT,
            BIN TEXT,
            SCRAP TEXT,
            QTY TEXT,
            BCODE TEXT,

            Fail INTEGER,
            Handler TEXT,
            EQP TEXT,
            Model TEXT
        )
        """)

        self.conn.commit()

    def clear_table(self):

        self._scrap_codes_cache = None
        cursor = self.conn.cursor()
        cursor.execute(
            "DROP TABLE IF EXISTS data"
        )

        self.conn.commit()

        self.create_table()

        self.create_indexes()

    def insert_dataframe(self, df):


        df.to_sql(
            "data",
            self.conn,
            if_exists="append",
            index=False,
            chunksize=50000
        )
        self._scrap_codes_cache = None

        self.create_indexes()

    def create_indexes(self):

        cursor = self.conn.cursor()

        cursor.execute("""
                       CREATE INDEX IF NOT EXISTS idx_eqp
                           ON data (EQP)
                       """)

        cursor.execute("""
                       CREATE INDEX IF NOT EXISTS idx_model
                           ON data (Model)
                       """)

        cursor.execute("""
                       CREATE INDEX IF NOT EXISTS idx_handler
                           ON data (Handler)
                       """)

        # mới
        cursor.execute("""
                       CREATE INDEX IF NOT EXISTS idx_eqp_handler_date
                           ON data (EQP, Handler, File_Date)
                       """)

        cursor.execute("""
                       CREATE INDEX IF NOT EXISTS idx_eqp_date
                           ON data (EQP, File_Date)
                       """)

        self.conn.commit()

    def get_all_data(self):

        cursor = self.conn.cursor()

        cursor.execute(
            "SELECT * FROM data"
        )

        return cursor.fetchall()

    def get_headers(self):

        cursor = self.conn.cursor()

        cursor.execute(
            "PRAGMA table_info(data)"
        )

        return [
            row[1]
            for row in cursor.fetchall()
        ]

    def close(self):

        if self.conn:
            self.conn.close()
    ##### LOẠI BỎ DỮ LIỆU TRÙNG LẶP CHO BỘ LỌC
    def get_distinct_values(
            self,
            column_name
    ):

        cursor = self.conn.cursor()

        if column_name == "SLOT":

            query = f"""
            SELECT DISTINCT {column_name}
            FROM data
            WHERE {column_name} IS NOT NULL
              AND {column_name} != ''
            ORDER BY CAST({column_name} AS INTEGER)
            """

        else:

            query = f"""
            SELECT DISTINCT {column_name}
            FROM data
            WHERE {column_name} IS NOT NULL
              AND {column_name} != ''
            ORDER BY {column_name}
            """

        cursor.execute(query)

        return [
            str(row[0])
            for row in cursor.fetchall()
        ]

    ####LẤY SCRAP CODE CHO BỘ LỌC
    # def get_scrap_codes(self):
    #
    #     cursor = self.conn.cursor()
    #
    #     cursor.execute("""
    #                    SELECT SCRAP
    #                    FROM data
    #                    WHERE SCRAP IS NOT NULL
    #                      AND SCRAP != ''
    #           AND SCRAP != '-'
    #                    """)
    #
    #     scrap_codes = set()
    #
    #     for row in cursor.fetchall():
    #
    #         scrap_text = str(row[0]).strip()
    #
    #         if (
    #                 not scrap_text
    #                 or scrap_text == "-"
    #         ):
    #             continue
    #
    #         for item in scrap_text.split(","):
    #
    #             item = item.strip()
    #
    #             if not item:
    #                 continue
    #
    #             code = item.split(":")[0].strip()
    #
    #             if code == "0":
    #                 code = "0000"
    #
    #             if (
    #                     code.isdigit()
    #                     and len(code) == 4
    #             ):
    #                 scrap_codes.add(code)
    #
    #     return sorted(
    #         scrap_codes,
    #         key=int
    #     )

    ##SU DUNG CACHE
    # def get_scrap_codes(self):
    #
    #     if self._scrap_codes_cache is not None:
    #         return self._scrap_codes_cache
    #
    #     cursor = self.conn.cursor()
    #
    #     cursor.execute("""
    #                    SELECT SCRAP
    #                    FROM data
    #                    WHERE SCRAP IS NOT NULL
    #                      AND SCRAP != ''
    #           AND SCRAP != '-'
    #                    """)
    #
    #     scrap_codes = set()
    #
    #     for row in cursor.fetchall():
    #
    #         scrap_text = str(row[0]).strip()
    #
    #         if not scrap_text:
    #             continue
    #
    #         for item in scrap_text.split(","):
    #
    #             item = item.strip()
    #
    #             if not item:
    #                 continue
    #
    #             code = item.split(":")[0].strip()
    #
    #             if code == "0":
    #                 code = "0000"
    #
    #             if (
    #                     code.isdigit()
    #                     and len(code) == 4
    #             ):
    #                 scrap_codes.add(code)
    #
    #     self._scrap_codes_cache = sorted(
    #         scrap_codes,
    #         key=int
    #     )
    #
    #     return self._scrap_codes_cache
    def get_scrap_codes(self):

        if self._scrap_codes_cache is not None:
            return self._scrap_codes_cache

        cursor = self.conn.cursor()

        cursor.execute("""
                       SELECT SCRAP
                       FROM data
                       WHERE SCRAP IS NOT NULL
                         AND SCRAP != ''
              AND SCRAP != '-'
                       """)

        scrap_codes = set()

        for row in cursor.fetchall():

            scrap_text = str(row[0]).strip()

            for item in scrap_text.split(","):

                item = item.strip()

                if not item:
                    continue

                code = item.split(":")[0].strip()

                if code == "0":
                    code = "0000"

                if (
                        code.isdigit()
                        and len(code) == 4
                ):
                    scrap_codes.add(code)

        self._scrap_codes_cache = sorted(
            scrap_codes,
            key=int
        )

        return self._scrap_codes_cache


    ####THOONGS KE DU LIEUU CHO HANDLER

    def get_handler_monthly_summary(
            self,
            eqp,
            handler
    ):

        cursor = self.conn.cursor()

        zones = [
            "A",
            "B",
            "C",
            "D",
            "E",
            "F"
        ]

        result = []

        for zone in zones:
            cursor.execute(
                """
                SELECT COALESCE(
                               SUM(
                                       CAST(QTY AS INTEGER)
                               ),
                               0
                       ),
                       COALESCE(
                               SUM(
                                       CAST(Fail AS INTEGER)
                               ),
                               0
                       )
                FROM data
                WHERE EQP = ?
                  AND Handler = ?
                  AND ZONE = ?
                """,
                (
                    eqp,
                    str(handler),
                    zone
                )
            )

            qty, fail = cursor.fetchone()

            qty = int(qty or 0)

            fail = int(fail or 0)

            passed = qty - fail

            yield_rate = (
                round(
                    passed * 100 / qty,
                    2
                )
                if qty > 0
                else 0
            )

            result.append(
                (
                    zone,
                    qty,
                    passed,
                    fail,
                    f"{yield_rate:.2f}%"
                )
            )

        return result

    ###daily summary

    def get_handler_daily_summary(
            self,
            eqp,
            handler,
            file_date
    ):

        cursor = self.conn.cursor()

        zones = ["A", "B", "C", "D", "E", "F"]

        result = []

        for zone in zones:

            cursor.execute(
                """
                SELECT COALESCE(
                               SUM(
                                       CAST(QTY AS INTEGER)
                               ),
                               0
                       ),
                       COALESCE(
                               SUM(
                                       CAST(Fail AS INTEGER)
                               ),
                               0
                       )
                FROM data
                WHERE EQP = ?
                  AND Handler = ?
                  AND File_Date = ?
                  AND ZONE = ?
                """,
                (
                    eqp,
                    str(handler),
                    file_date,
                    zone
                )
            )

            row = cursor.fetchone()

            if row is None:

                qty = 0
                fail = 0

            else:

                qty, fail = row

            qty = int(qty or 0)

            fail = int(fail or 0)

            passed = qty - fail

            yield_rate = (
                round(
                    passed * 100 / qty,
                    2
                )
                if qty > 0
                else 0
            )

            result.append(
                (
                    zone,
                    qty,
                    passed,
                    fail,
                    f"{yield_rate:.2f}%"
                )
            )

        return result

    ####LAY DU LIEU CHO TAB SUMMARY
    def get_summary_data(self, eqp):

        cursor = self.conn.cursor()

        error_codes = self.get_scrap_codes()

        cursor.execute(
            """
            SELECT File_Date,
                   QTY,
                   Fail,
                   SCRAP
            FROM data
            WHERE EQP = ?
            """,
            (eqp,)
        )

        daily_summary = {}

        for file_date, qty, fail, scrap_text in cursor:

            if file_date not in daily_summary:
                daily_summary[file_date] = {
                    "qty": 0,
                    "fail": 0,
                    "codes": {
                        code: 0
                        for code in error_codes
                    }
                }

            qty = int(qty or 0)
            fail = int(fail or 0)

            daily_summary[file_date]["qty"] += qty
            daily_summary[file_date]["fail"] += fail

            if scrap_text:

                scrap_text = str(scrap_text).strip()

                if scrap_text != "-":

                    for item in scrap_text.split(","):

                        item = item.strip()

                        if not item:
                            continue

                        code = item.split(":")[0].strip()

                        if code == "0":
                            code = "0000"

                        if code in daily_summary[file_date]["codes"]:
                            daily_summary[file_date]["codes"][code] += 1

        result = []

        for file_date in sorted(daily_summary.keys()):

            qty = daily_summary[file_date]["qty"]

            fail = daily_summary[file_date]["fail"]

            out = qty - fail

            yield_rate = (
                round(out * 100 / qty, 2)
                if qty > 0
                else 0
            )

            row = [
                file_date,
                qty,
                out,
                fail,
                f"{yield_rate:.2f}%"
            ]

            for code in error_codes:
                count = daily_summary[file_date]["codes"][code]

                row.append("" if count == 0 else count)

            result.append(row)

        return result
    ###toi uu lay tat 1 lan
    # def get_summary_data(
    #         self,
    #         eqp
    # ):
    #
    #     cursor = self.conn.cursor()
    #
    #     error_codes = self.get_scrap_codes()
    #
    #     cursor.execute("""
    #                    SELECT File_Date,
    #                           QTY,
    #                           Fail,
    #                           SCRAP
    #                    FROM data
    #                    WHERE EQP = ?
    #                    """, (eqp,))
    #
    #     summary = {}
    #
    #     for file_date, qty, fail, scrap_text in cursor.fetchall():
    #
    #         if file_date not in summary:
    #             summary[file_date] = {
    #                 "qty": 0,
    #                 "fail": 0,
    #                 "codes": {
    #                     code: 0
    #                     for code in error_codes
    #                 }
    #             }
    #
    #         qty = int(qty or 0)
    #         fail = int(fail or 0)
    #
    #         summary[file_date]["qty"] += qty
    #         summary[file_date]["fail"] += fail
    #
    #         if scrap_text:
    #
    #             scrap_text = str(scrap_text).strip()
    #
    #             if scrap_text != "-":
    #
    #                 for item in scrap_text.split(","):
    #
    #                     item = item.strip()
    #
    #                     if not item:
    #                         continue
    #
    #                     code = item.split(":")[0]
    #
    #                     if code == "0":
    #                         code = "0000"
    #
    #                     if code in summary[file_date]["codes"]:
    #                         summary[file_date]["codes"][code] += 1
    #
    #     result = []
    #
    #     for file_date in sorted(summary.keys()):
    #
    #         qty = summary[file_date]["qty"]
    #
    #         fail = summary[file_date]["fail"]
    #
    #         out = qty - fail
    #
    #         yield_rate = (
    #             round(out * 100 / qty, 2)
    #             if qty > 0
    #             else 0
    #         )
    #
    #         row = [
    #             file_date,
    #             qty,
    #             out,
    #             fail,
    #             f"{yield_rate:.2f}%"
    #         ]
    #
    #         for code in error_codes:
    #             count = summary[file_date]["codes"][code]
    #
    #             row.append(
    #                 "" if count == 0 else count
    #             )
    #
    #         result.append(row)
    #
    #     return result
    ####LAY DU LIEU CHO 4 HANDLER
    def get_handler_summary_data(
            self,
            eqp,
            handler
    ):

        cursor = self.conn.cursor()

        error_codes = self.get_scrap_codes()

        cursor.execute(
            """
            SELECT File_Date,
                   QTY,
                   Fail,
                   SCRAP
            FROM data
            WHERE EQP = ?
              AND Handler = ?
            """,
            (
                eqp,
                str(handler)
            )
        )

        daily_summary = {}

        for file_date, qty, fail, scrap_text in cursor:

            if file_date not in daily_summary:
                daily_summary[file_date] = {
                    "qty": 0,
                    "fail": 0,
                    "codes": {
                        code: 0
                        for code in error_codes
                    }
                }

            qty = int(qty or 0)

            fail = int(fail or 0)

            daily_summary[file_date]["qty"] += qty

            daily_summary[file_date]["fail"] += fail

            if scrap_text:

                scrap_text = str(scrap_text).strip()

                if scrap_text != "-":

                    for item in scrap_text.split(","):

                        item = item.strip()

                        if not item:
                            continue

                        code = item.split(":")[0].strip()

                        if code == "0":
                            code = "0000"

                        if code in daily_summary[file_date]["codes"]:
                            daily_summary[file_date]["codes"][code] += 1

        result = []

        for file_date in sorted(daily_summary.keys()):

            qty = daily_summary[file_date]["qty"]

            fail = daily_summary[file_date]["fail"]

            out = qty - fail

            yield_rate = (
                round(out * 100 / qty, 2)
                if qty > 0
                else 0
            )

            row = [
                file_date,
                qty,
                out,
                fail,
                f"{yield_rate:.2f}%"
            ]

            for code in error_codes:
                count = daily_summary[file_date]["codes"][code]

                row.append("" if count == 0 else count)

            result.append(row)

        return result
    ####DU LIEU PPM
    def get_handler_ppm_summary_data(
            self,
            summary_data
    ):

        result = []

        for row in summary_data:

            qty = int(row[1] or 0)

            ppm_row = row[:5]

            for value in row[5:]:
                error_qty = (
                    int(value)
                    if value != ""
                    else 0
                )

                ppm = (
                    round(
                        error_qty * 1000000 / qty,
                        0
                    )
                    if qty > 0
                    else 0
                )

                ppm_row.append(
                    "" if ppm == 0 else int(ppm)
                )

            result.append(ppm_row)

        return result
    ##toi uu lay tat 1 lan
    # def get_handler_summary_data(
    #         self,
    #         eqp,
    #         handler
    # ):
    #
    #     cursor = self.conn.cursor()
    #
    #     error_codes = self.get_scrap_codes()
    #
    #     cursor.execute("""
    #                    SELECT File_Date,
    #                           QTY,
    #                           Fail,
    #                           SCRAP
    #                    FROM data
    #                    WHERE EQP = ?
    #                      AND Handler = ?
    #                    """, (
    #                        eqp,
    #                        str(handler)
    #                    ))
    #
    #     summary = {}
    #
    #     for file_date, qty, fail, scrap_text in cursor.fetchall():
    #
    #         if file_date not in summary:
    #             summary[file_date] = {
    #                 "qty": 0,
    #                 "fail": 0,
    #                 "codes": {
    #                     code: 0
    #                     for code in error_codes
    #                 }
    #             }
    #
    #         qty = int(qty or 0)
    #         fail = int(fail or 0)
    #
    #         summary[file_date]["qty"] += qty
    #         summary[file_date]["fail"] += fail
    #
    #         if scrap_text:
    #
    #             scrap_text = str(scrap_text).strip()
    #
    #             if scrap_text != "-":
    #
    #                 for item in scrap_text.split(","):
    #
    #                     item = item.strip()
    #
    #                     if not item:
    #                         continue
    #
    #                     code = item.split(":")[0]
    #
    #                     if code == "0":
    #                         code = "0000"
    #
    #                     if code in summary[file_date]["codes"]:
    #                         summary[file_date]["codes"][code] += 1
    #
    #     result = []
    #
    #     for file_date in sorted(summary.keys()):
    #
    #         qty = summary[file_date]["qty"]
    #
    #         fail = summary[file_date]["fail"]
    #
    #         out = qty - fail
    #
    #         yield_rate = (
    #             round(out * 100 / qty, 2)
    #             if qty > 0
    #             else 0
    #         )
    #
    #         row = [
    #             file_date,
    #             qty,
    #             out,
    #             fail,
    #             f"{yield_rate:.2f}%"
    #         ]
    #
    #         for code in error_codes:
    #             count = summary[file_date]["codes"][code]
    #
    #             row.append(
    #                 "" if count == 0 else count
    #             )
    #
    #         result.append(row)
    #
    #     return result

    def get_summary_headers(self):

        return [
            "Date",
            "In",
            "Out",
            "Fail",
            "Cum Yield"
        ] + self.get_scrap_codes()
    ####PPM SUMMARY
    def get_ppm_summary_data(
            self,
            summary_data
    ):

        result = []

        for row in summary_data:

            file_date = row[0]

            qty = int(row[1] or 0)

            out = row[2]

            fail = row[3]

            yield_rate = row[4]

            ppm_row = [
                file_date,
                qty,
                out,
                fail,
                yield_rate
            ]

            for value in row[5:]:
                error_qty = (
                    int(value)
                    if value != ""
                    else 0
                )

                ppm = (
                    round(
                        error_qty * 1000000 / qty,
                        0
                    )
                    if qty > 0
                    else 0
                )

                ppm_row.append(
                    "" if ppm == 0 else int(ppm)
                )

            result.append(
                ppm_row
            )

        return result

    def get_ppm_headers(self):

        return [
            "Date",
            "In",
            "Out",
            "Fail",
            "Cum Yield"
        ] + self.get_scrap_codes()

    ##tong hop theo tung thiet bi trong thang
    def get_monthly_eqp_summary(self):

        cursor = self.conn.cursor()

        cursor.execute("""
                       SELECT EQP,
                              COALESCE(
                                      SUM(CAST(QTY AS INTEGER)),
                                      0
                              ),
                              COALESCE(
                                      SUM(CAST(Fail AS INTEGER)),
                                      0
                              )
                       FROM data
                       GROUP BY EQP
                       ORDER BY EQP
                       """)

        result = []

        total_in = 0
        total_fail = 0

        for eqp, qty, fail in cursor.fetchall():
            qty = int(qty or 0)

            fail = int(fail or 0)

            out = qty - fail

            ppm = (
                round(
                    fail * 1000000 / qty,
                    1
                )
                if qty > 0
                else 0
            )

            yield_rate = (
                round(
                    out * 100 / qty,
                    2
                )
                if qty > 0
                else 0
            )

            result.append(
                [
                    eqp,
                    qty,
                    out,
                    fail,
                    ppm,
                    f"{yield_rate:.2f}%"
                ]
            )

            total_in += qty
            total_fail += fail

        total_out = total_in - total_fail

        total_ppm = (
            round(
                total_fail * 1000000 / total_in,
                1
            )
            if total_in > 0
            else 0
        )

        total_yield = (
            round(
                total_out * 100 / total_in,
                2
            )
            if total_in > 0
            else 0
        )

        result.append(
            [
                "Total",
                total_in,
                total_out,
                total_fail,
                total_ppm,
                f"{total_yield:.2f}%"
            ]
        )

        return result

    def get_monthly_eqp_headers(self):

        return [
            "EQP ID",
            "In",
            "Out",
            "Fail Qty",
            "Fail PPM",
            "Yield"
        ]