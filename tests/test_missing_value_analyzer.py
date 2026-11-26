import pandas as pd

from analytics.missing_values import MissingValueAnalyzer


def test_missing_value_analyzer_reports_expected_summary() -> None:
    dataframe = pd.DataFrame(
        {
            "a": [1.0, 2.0, None, 4.0],
            "b": ["x", None, None, "y"],
            "c": [None, None, None, None],
        }
    )

    analyzer = MissingValueAnalyzer()
    report = analyzer.analyze(dataframe)

    assert report["summary"]["total_missing_values"] == 7
    assert report["summary"]["rows_with_missing_values"] == 4
    assert report["summary"]["columns_with_no_missing_values"] == ["a"]
    assert report["summary"]["columns_with_over_25_percent_missing"] == ["b"]
    assert report["summary"]["columns_with_over_50_percent_missing"] == ["b", "c"]
    assert report["summary"]["columns_with_over_75_percent_missing"] == ["c"]
    assert report["column_reports"]["b"]["recommendation"] == "Impute"
    assert report["column_reports"]["c"]["recommendation"] == "Drop"
    assert report["summary"]["missing_data_score"] >= 0.0
