from cloudscraper import CloudScraper
from typing import TypedDict, List, Literal

class Emiten(TypedDict):
    Alamat: str
    BAE: str
    DataID: str
    Divisi: str
    EfekEmiten_EBA: bool
    EfekEmiten_ETF: bool
    EfekEmiten_Obligasi: bool
    EfekEmiten_Saham: bool
    EfekEmiten_SPEI: bool
    Industri: str
    SubIndustri: str
    Email: str
    Fax: str
    id: int
    JenisEmiten: str
    KegiatanUsahaUtama: str
    KodeDivisi: str
    KodeEmiten: str
    NPKP: str
    NPWP: str
    PapanPencatatan: str
    Sektor: str
    SubSektor: str
    TanggalPencatatan: str
    Telepon: str
    Website: str
    Status: int
    Logo: str

class GetEmitensResponse(TypedDict):
    draw: int
    recordsFiltered: int
    recordsTotal: int
    data: List[Emiten]

type EmitenType = Literal["os", "s", "o"]

type Language = Literal["id", "en"]

def get_emitens(
        emiten_type: EmitenType = "s",
        start: int = 0,
        length: int = 10,
        lang: Language = "en",
        cloudscraper: CloudScraper = CloudScraper(),
    ) -> GetEmitensResponse:
    url = f"https://www.idx.co.id/primary/ListedCompany/GetCompanyProfiles?emitenType={emiten_type}&start={start}&length={length}&lang={lang}"
    response = cloudscraper.get(url)
    if response.status_code != 200:
        raise Exception(
            f"failed to get {url} status code {response.status_code}", response
        )
    return GetEmitensResponse(response.json())