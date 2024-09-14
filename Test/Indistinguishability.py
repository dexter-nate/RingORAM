import random
import re
from time import sleep
from collections import defaultdict
from scipy.stats import chisquare
import numpy as np
from matplotlib.ticker import MaxNLocator
import matplotlib.pyplot as plt
from Main.RingBridge import RingBridge
from Main.Config import *


def test_indistinguishability():
    # Initialize the ORAM (Oblivious RAM) system.
    oram = RingBridge()
    path_number = LEAVES_NUMBER * 500

    # Perform multiple read operations to simulate accesses to the ORAM.
    for p in range(path_number):
        block_idx = random.randint(0, REAL_BLOCKS_NUMBER - 1)  # Randomly select a block ID.
        oram.access(block_idx, 'R', None)  # Perform a read operation.

    # Initialize a counter to track the frequency of each read path.
    path_counter = defaultdict(int)
    pattern = re.compile(r'CURRENT READ PATH: (\d+)')

    # Read the log file and count occurrences of each read path.
    log_file = '../Log/oram_client.log'
    with open(log_file, 'r') as file:
        for line in file:
            match = pattern.search(line)
            if match:
                path_value = int(match.group(1))
                path_counter[path_value] += 1  # Count occurrences of each read path.

    # Calculate the total number of accesses and the relative frequencies.
    total_accesses = sum(path_counter.values())
    relative_frequencies = {path_value: count / total_accesses for path_value, count in path_counter.items()}

    # Prepare data for the chi-square test.
    observed_frequencies = list(path_counter.values())
    expected_frequencies = [total_accesses // len(path_counter)] * len(path_counter)

    # Print the expected and observed frequencies for debugging.
    print(f'\nExpected Frequencies: {expected_frequencies}')
    print(f'Observed Frequencies: {observed_frequencies}')

    # Perform the chi-square goodness-of-fit test to check uniformity of the distribution.
    chi2_stat, p_value = chisquare(observed_frequencies, f_exp=expected_frequencies)
    std_dev = np.std(list(relative_frequencies.values()))

    # Plot the relative frequencies of the read paths.
    plt.bar(relative_frequencies.keys(), relative_frequencies.values())
    plt.xlabel('Read Path')
    plt.ylabel('Relative Frequency')
    plt.title('Distribution of Relative Frequencies')

    # Ensure the x-axis has integer ticks for clarity.
    ax = plt.gca()
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    plt.show()

    # Print the relative frequencies for each read path.
    print("\nRelative Frequencies of READ PATHS:")
    for path_value, relative_frequency in relative_frequencies.items():
        print(f'{path_value}: {relative_frequency:.4f}')

    '''
    1. Standard Deviation of Relative Frequencies:
        A low standard deviation of relative frequencies indicates that the frequencies are similar to each other.
    2. Chi-Square (χ²) Goodness-of-Fit Test:
        The chi-square test compares observed frequencies with expected frequencies under the assumption of uniform distribution of data.
        The p-value is crucial in interpreting statistical tests such as the chi-square test.
    '''
    print(f"\n  Standard Deviation: {std_dev:.4f}")
    print(f"Chi-square Statistic: {chi2_stat:.4f}")
    print(f"             P-value: {p_value:.4f}\n")

    # Interpret the result of the chi-square test.
    if p_value > 0.05:
        green = '\033[92m'
        print(green + "The relative frequencies indicate a uniform distribution (cannot reject the null hypothesis).")
        print("[SUCCESS] TEST PASSED")
    else:
        red = '\033[91m'
        print(red + "The relative frequencies do not indicate a uniform distribution (can reject the null hypothesis).")
        print("[FAILURE] TEST FAILED")


# Start the indistinguishability test.
print(f'... TEST STARTS ...')
sleep(1)
test_indistinguishability()
