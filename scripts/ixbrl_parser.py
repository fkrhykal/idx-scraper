from zipfile import ZipFile
from typing import IO, Dict, Any
from pathlib import Path
from enum import Enum, unique
from bs4 import BeautifulSoup
@unique
class ReportType(Enum):
    DEI = "1000000"

    G_SFP_CN = "1210000" # General > Statement of Financial Position > Curent and Non-current
    G_SFP_L = "1220000"  # General > Statement of Financial Position > Liquidity
    G_SCI_BF_AT = "1311000"
    G_SCI_BF_BT = "1321000"
    # G_SCI_BN_AT = "1321000"
    # G_SCI_BN_BT = "1322000"
    # G_SCE = "1410000"
    # G_SCF_DM = "1510000"
    
    @classmethod
    def is_contains(cls, item: Any) -> bool:
        return item in cls._value2member_map_

class IXBRLReport:
    def __init__(self, reports: Dict[ReportType, bytes]):
        self._reports: Dict[ReportType, bytes] = reports
    
    @staticmethod
    def from_zip(ixbrl: IO[bytes] | Path):
        with ZipFile(file = ixbrl, mode="r") as zip_file:
            reports: Dict[ReportType, bytes] = {}

            for i in zip_file.filelist:
                ixbrl_file = i.filename.replace(".html", "")
                if ReportType.is_contains(ixbrl_file):
                    report_type = ReportType(ixbrl_file)
                    reports[report_type] = zip_file.read(i.filename)

            return IXBRLReport(reports)
        
    def get_raw_bytes(self, report_type: ReportType) -> bytes | None:
        return self._reports.get(report_type)

VALUE_CELL = {"valueCell"}

ROW_HEADER_ENGLISH = {"rowHeaderRight"}
ROW_HEADER_INDONESIA = {"rowHeaderLeft"}

TITLE_INDONESIA = {"titleLeft"}
TITLE_ENGLISH = {"titleRight"}

HEADER = {"colHeader01"}

def contains(class_attr: str, match: set[str])-> bool:
    return any(cls in match for cls in class_attr.split())

def is_value_cell(class_attr: str) -> bool:
    return contains(class_attr, VALUE_CELL)

def is_row_header_id(class_attr: str) -> bool:
    return contains(class_attr, ROW_HEADER_INDONESIA)

def is_row_header_en(class_attr: str) -> bool:
    return contains(class_attr, ROW_HEADER_ENGLISH)

def is_header(class_attr: str) -> bool:
    return contains(class_attr, HEADER)

def is_title_id(class_attr: str) -> bool:
    return contains(class_attr, TITLE_INDONESIA)

def is_title_en(class_attr: str) -> bool:
    return contains(class_attr, TITLE_ENGLISH)

class Row:
    def __init__(self):
        self.ix: str
        self.name: str
        self.context_ref: str
        self.value: str
        self.label_id: str
        self.label_en: str
        self.level: int
        self.title_id: str
        self.title_en: str
        self.header: str

def parse1000000(bytes: bytes) -> list[Row]:
    soup = BeautifulSoup(bytes, features="xml")
    rows: list[Row] = []
    for tr in soup.find_all('tr'):
        row = Row()
        for td in tr.find_all("td"):
            class_attr = td.get("class")
            if class_attr is None:
                continue
            class_attr_str = str(class_attr)
            if is_row_header_id(class_attr_str):
                row.label_id = td.text
                continue
            if is_value_cell(class_attr_str):
                row.value = td.text
                for ix in td.find_all(recursive=False):
                    row.ix = ix.name
                    row.value = ix.text
                    name = ix.attrs.get('name')
                    if name is not None:
                        row.name = str(name)
                    context_ref = ix.get('contextRef')
                    if context_ref is not None:
                        row.context_ref = str(context_ref)
                continue
            if is_row_header_en(class_attr_str):
                row.label_en = td.text
                continue
            if is_header(class_attr_str):
                row.header = td.text
            if is_title_id(class_attr_str):
                row.title_id = td.text
            if is_title_en(class_attr_str):
                row.title_en = td.text
        rows.append(row)
    return rows

def parse_1210000(bytes: bytes)-> list[Row]:
    soup = BeautifulSoup(bytes, features="xml")
    rows: list[Row] = []

    for tr in soup.find_all("tr"):
        print(tr)

    return rows