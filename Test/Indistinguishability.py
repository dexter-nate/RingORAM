from RingBridge import RingBridge
from random import randint
from time import sleep
from collections import defaultdict
import re
from scipy.stats import chisquare
import numpy as np
from matplotlib.ticker import MaxNLocator
import matplotlib.pyplot as plt
from Config import *


def test_indistinguishability(level):
    oram = RingBridge()
    if level == 1:
        path_number = LEAVES_NUMBER * 10
    elif level == 2:
        path_number = LEAVES_NUMBER * 100
    else:
        path_number = LEAVES_NUMBER * 1000

    block_idx = 0
    for p in range(path_number):
        oram.access(block_idx, 'R', None)

    path_counter = defaultdict(int)
    pattern = re.compile(r'CURRENT READ PATH: (\d+)')

    log_file = '../Log/oram_client.log'
    with open(log_file, 'r') as file:
        for line in file:
            match = pattern.search(line)
            if match:
                path_value = int(match.group(1))
                path_counter[path_value] += 1  # Count occurrences of each read path

    total_accesses = sum(path_counter.values())
    relative_frequencies = {path_value: count / total_accesses for path_value, count in path_counter.items()}

    observed_frequencies = list(path_counter.values())
    expected_frequencies = [total_accesses / len(path_counter)] * len(path_counter)

    chi2_stat, p_value = chisquare(observed_frequencies, f_exp=expected_frequencies)
    std_dev = np.std(list(relative_frequencies.values()))

    # Plot the relative frequencies
    plt.bar(relative_frequencies.keys(), relative_frequencies.values())
    plt.xlabel('Read Path')
    plt.ylabel('Relative Frequency')
    plt.title('Distribution of Relative Frequencies')

    # Ensure x-axis has integer ticks
    ax = plt.gca()
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    plt.show()

    print("\nRelative frequencies of READ PATHS:")
    for path_value, relative_frequency in relative_frequencies.items():
        print(f'{path_value}: {relative_frequency:.4f}')

    '''
    1. Standard Deviation of Relative Frequencies:
        A low standard deviation of relative frequencies indicates that the frequencies are similar to each other.
    2. Chi-Square (χ²) Goodness-of-Fit Test:
        The chi-square test compares observed frequencies with expected frequencies under the assumption of uniform distribution of data.
        The p-value is crucial in interpreting statistical tests such as the chi-square test.
    '''
    print(f"  Standard Deviation: {std_dev:.4f}")  # of Relative Frequencies
    print(f"Chi-square Statistic: {chi2_stat:.4f}")
    print(f"             P-value: {p_value:.4f}")

    if p_value > 0.05:
        green = '\033[92m'
        print(green + "The relative frequencies indicate a uniform distribution (cannot reject the null hypothesis).")
        print("[SUCCESS] TEST PASSED")
    else:
        red = '\033[91m'
        print(red + "The relative frequencies do not indicate a uniform distribution (can reject the null hypothesis).")
        print("[FAILURE] TEST FAILED")


n = randint(1, 3)
print(f'... TEST LEVEL {n} STARTS ...')
sleep(1)
test_indistinguishability(n)
