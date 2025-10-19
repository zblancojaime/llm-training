def calculate_summary_statistics(data):
    """
    Calculate summary statistics for the given dataset.

    Parameters:
    data (DataFrame): The dataset for which to calculate statistics.

    Returns:
    dict: A dictionary containing mean, median, mode, and standard deviation.
    """
    summary_stats = {
        'mean': data.mean(),
        'median': data.median(),
        'mode': data.mode().iloc[0],
        'std_dev': data.std()
    }
    return summary_stats


def perform_hypothesis_testing(data, column, null_hypothesis_value):
    """
    Perform a t-test to compare the mean of a column to a null hypothesis value.

    Parameters:
    data (DataFrame): The dataset containing the column to test.
    column (str): The column name to test.
    null_hypothesis_value (float): The value to compare the mean against.

    Returns:
    dict: A dictionary containing the t-statistic and p-value.
    """
    from scipy import stats

    t_statistic, p_value = stats.ttest_1samp(data[column], null_hypothesis_value)
    return {
        't_statistic': t_statistic,
        'p_value': p_value
    }