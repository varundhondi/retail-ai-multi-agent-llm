import pandas as pd

from analytics.statistics import StatisticsAnalyzer


def test_statistics_analyzer_handles_empty_and_mixed_data() -> None:
    dataframe = pd.DataFrame(
        {
            "numeric": [1.0, 2.0, None, 4.0],
            "category": ["a", "a", None, "b"],
            "flag": [True, False, True, False],
            "empty": [None, None, None, None],
        }
    )

    analyzer = StatisticsAnalyzer()
    report = analyzer.analyze(dataframe)

    assert report["dataset_statistics"]["total_rows"] == 4
    assert report["dataset_statistics"]["total_columns"] == 4
    assert report["dataset_statistics"]["numerical_columns"] == 1
    assert report["dataset_statistics"]["categorical_columns"] == 2
    assert report["dataset_statistics"]["boolean_columns"] == 1
    assert report["dataset_statistics"]["datetime_columns"] == 0

    numeric_stats = report["numerical_columns"]["numeric"]
    assert numeric_stats["count"] == 3
    assert numeric_stats["mean"] == 2.3333333333333335
    assert numeric_stats["median"] == 2.0
    assert numeric_stats["min"] == 1.0
    assert numeric_stats["max"] == 4.0
    assert numeric_stats["range"] == 3.0

    categorical_stats = report["categorical_columns"]["category"]
    assert categorical_stats["unique_values"] == 2
    assert categorical_stats["missing_value_count"] == 1
    assert categorical_stats["missing_value_percentage"] == 25.0
