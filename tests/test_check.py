from pathlib import Path

from cap_actionability_toolkit.check import check_cap_file, main

ROOT = Path(__file__).resolve().parents[1]


def component_status(path: str) -> dict[str, bool]:
    report = check_cap_file(ROOT / "examples" / path)
    return {component.component: component.passed for component in report.components}


def test_conformant_example_passes_all_components():
    report = check_cap_file(ROOT / "examples" / "conformant.xml")
    assert report.passed
    assert all(component.passed for component in report.components)


def test_missing_language_fails_language_component():
    status = component_status("missing-language.xml")
    assert not status["language_explicit"]
    assert status["cap_xml_parseable"]


def test_missing_geometry_fails_area_component():
    status = component_status("missing-geometry.xml")
    assert not status["area_actionable"]
    assert status["temporal_coherent"]


def test_incoherent_temporal_fails_temporal_component():
    status = component_status("incoherent-temporal.xml")
    assert not status["temporal_coherent"]
    assert status["area_actionable"]


def test_url_input_is_rejected():
    report = check_cap_file(Path("https://example.invalid/cap.xml"))
    assert not report.passed
    assert report.components[0].component == "local_file_only"


def test_cli_exit_codes():
    assert main(["check", str(ROOT / "examples" / "conformant.xml")]) == 0
    assert main(["check", str(ROOT / "examples" / "missing-language.xml")]) == 1
