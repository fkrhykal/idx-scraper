from report_scraper import get_financial_reports, download_ixbrl, get_ixbrl_attachment, IXBRLStorage, FileSystemIXBRLStorage
from cloudscraper import CloudScraper
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
from io import BytesIO

class MemoryIXBLStorage(IXBRLStorage):
    def store(self, emiten_code: str, report_year: str, report_type: str, report_periode: str, content: bytes) -> str:
        self.emiten_code = emiten_code
        self.report_year = report_year
        self.report_type = report_type
        self.report_periode = report_periode
        self.content = content
        return f'{emiten_code}_{report_year}_{report_periode}_{report_type}'

def test_get_financial_reports():
    res = get_financial_reports("BBCA")

    assert res['ResultCount'] == 1

def test_download_xbrl():
    cloudscaper = CloudScraper()

    res = get_financial_reports("BBCA", cloudscaper=cloudscaper)

    ixbrl_attachment = get_ixbrl_attachment(res["Results"][0]['Attachments'])

    assert ixbrl_attachment != None

    storage = MemoryIXBLStorage()
    download_ixbrl(ixbrl_attachment, storage=storage, cloudscraper=cloudscaper)

    assert len(storage.content) > 0

def create_zipfile() -> bytes:
    with BytesIO() as memory_buffer:
        with ZipFile(memory_buffer, "w", ZIP_DEFLATED) as zipf:
            zipf.writestr("random.txt", "Ini adalah teks pertama di dalam memori.")
        return memory_buffer.getvalue()
    
def test_fs_ixbrl_storage():
    zip = create_zipfile()
    storage = FileSystemIXBRLStorage(path=Path.cwd())

    filepath = Path(storage.store( "ABC", "2012", "rt", "rp", zip))

    assert filepath.exists()

    filepath.unlink(missing_ok=True)