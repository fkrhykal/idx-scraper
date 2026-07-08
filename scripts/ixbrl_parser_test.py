from pathlib import Path
from ixbrl_parser import IXBRLReport, ReportType, parse1000000, parse_1210000

def test_report_type():
    dei_enum = ReportType.DEI
    assert ReportType.is_contains(dei_enum.value)

    dei_string = "1000000"
    assert ReportType.is_contains(dei_string)

    missmatch = "9999999"
    assert not ReportType.is_contains(missmatch)


def test_IXBRL_report_from_path():
    ixbrl_filepath = Path("data") / "reports" / "ADRO_2025_Audit_rdf.zip"

    ixbrl_report = IXBRLReport.from_zip(ixbrl_filepath)

    assert ixbrl_report.get_raw_bytes(ReportType.DEI) is not None


def test_parse_1000000():
    ixbrl_filepath = Path("data") / "reports" / "ADRO_2025_Audit_rdf.zip"
    ixbrl_report = IXBRLReport.from_zip(ixbrl_filepath)
    dei = ixbrl_report.get_raw_bytes(ReportType.DEI)

    assert dei is not None

    rows = parse1000000(dei)

    for row in rows:
        props = vars(row).values()
        assert len(props) > 0

def test_parse_1210000():
    ixbrl_filepath = Path("data") / "reports" / "ADRO_2025_Audit_rdf.zip"
    ixbrl_report = IXBRLReport.from_zip(ixbrl_filepath)
    sfp_cn = ixbrl_report.get_raw_bytes(ReportType.G_SFP_CN)
    
    assert sfp_cn is not None

    rows = parse_1210000(sfp_cn)

    for row in rows:
        print(row, '\n')