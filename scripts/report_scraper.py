from cloudscraper import CloudScraper
from typing import Literal,List, TypedDict
from abc import ABC, abstractmethod
from pathlib import Path

type ReportType = Literal["ds", "rdf"]

type EmitenType = Literal["o", "s", "os"]

type Periode = Literal["tw1", "tw2", "tw3", "audit"]

class Search(TypedDict):
    ReportType: ReportType
    KodeEmiten: str
    Year: int
    SortColumn: str
    SortOrder: str
    EmitenType: str
    Periode: Periode
    indexFrom: int
    pageSize: int

class Attachment(TypedDict):
    Emiten_Code: str
    File_ID: str
    File_Modified: str
    File_Name: str
    File_Path: str
    File_Size: int
    File_Type: str
    Report_Type: ReportType
    Report_Year: str
    Report_Period: str
    NamaEmiten: str

class Result(TypedDict):
    KodeEmiten: str
    File_Modified: str
    Report_Period: str
    Report_Year: int
    NamaEmiten: str
    Attachments: List[Attachment]

class GetFinancialReportsResponse(TypedDict):
    Search: Search
    ResultCount: int
    Results: List[Result]

class IXBRLStorage(ABC):
    @abstractmethod
    def store(
        self,
        emiten_code: str,
        report_year: str,
        report_type: str,
        report_periode: str,
        content: bytes
    ) -> str:
        pass

class FileSystemIXBRLStorage(IXBRLStorage):
    def __init__(self, path: Path):
        super().__init__()
        self.path = path

    def store(
        self,
        emiten_code: str,
        report_year: str,
        report_type: str,
        report_periode: str,
        content: bytes
    ) -> str:
        filename = f"{emiten_code}_{report_year}_{report_periode}_{report_type}.zip"
        if not self.path.is_dir():
            raise Exception("path is not a directory", self.path.name)
        filepath = Path.joinpath(self.path, filename)
        with open(filepath, "wb") as zipfile:
            zipfile.write(content)
        return filepath.name

def get_financial_reports(
        emiten_code: str,
        index_from: int = 1,
        page_size: int  =1,
        year: int = 2022,
        report_type: ReportType = "rdf",
        emiten_type: EmitenType = "s",
        periode: Periode = "audit",
        sort_column: str = "KodeEmiten",
        sort_order: str = "asc",
        cloudscaper: CloudScraper = CloudScraper(),
    ):
    url = f"https://www.idx.co.id/primary/ListedCompany/GetFinancialReport?indexFrom={index_from}&pageSize={page_size}&year={year}&reportType={report_type}&EmitenType={emiten_type}&periode={periode}&kodeEmiten={emiten_code}&SortColumn={sort_column}&SortOrder={sort_order}"
    res = cloudscaper.get(url)
    if res.status_code != 200:
        raise Exception(f"failed to get financial reports", res.reason)
    return GetFinancialReportsResponse(res.json())

def is_xbrl(attachment: Attachment) -> bool:
    return attachment['File_Name'] == "inlineXBRL.zip"

def get_ixbrl_attachment(attachments: List[Attachment]) -> Attachment | None:
    for attachment in attachments:
        if is_xbrl(attachment):
            return attachment
    
def download_ixbrl(attachment: Attachment, storage: IXBRLStorage, cloudscraper: CloudScraper = CloudScraper()):
    if not is_xbrl(attachment):
        raise Exception("attachment is not inlineXBRL file")
    url = f'https://www.idx.co.id/{attachment["File_Path"]}'
    res = cloudscraper.get(url)
    if res.status_code != 200:
        raise Exception("failed to download ixbrl file", res.reason)
    return storage.store(
        emiten_code = attachment['Emiten_Code'],
        report_year = attachment['Report_Year'],
        report_type = attachment['Report_Type'],
        report_periode = attachment['Report_Period'],
        content = res.content
    )