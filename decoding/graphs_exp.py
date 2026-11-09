import ast
from pathlib import Path
import matplotlib.pyplot as plt
from scipy.stats import norm
import numpy as np
import pandas as pd

from min_decomposition_sc import decompositions_sc
from min_decomposition_ssd import decompositions_ssd


CONFIDENCE = 0.99

probs = [0.000001, 0.000005, 0.00001, 0.00005, 0.0001, 0.0005, 0.001]
shot_cnt_sc = [1000000, 1000000, 1000000, 1000000, 100000, 10000, 10000]
shot_cnt_ssd = [10000000, 10000000, 10000000, 1000000, 100000, 10000, 10000]


def get_data(code: str):
    result = []

    folder_path = Path(f"results/{code}")

    for file_path in folder_path.iterdir():
        if file_path.is_file():
            with open(file_path, "r", encoding="utf-8") as file:
                file_contents = [
                    ast.literal_eval(line.strip().rstrip(","))
                    for line in file if line.strip()
                ]
                result += file_contents
    
    return result


def process_data_log_err(data: list) -> list:
    processed_data = list()

    for prob in probs:
        n_flips = 0
        n_shots = 0
        for element in data:
            if element[1] != prob:
                continue
            n_flips += element[5]
            n_shots += element[6]

        alpha = 1 - CONFIDENCE
        z = norm.ppf(1 - alpha / 2)

        log_err = n_flips / n_shots

        middle = (n_flips + z**2 / 2) / (n_shots + z**2)
        diff = z/(n_shots + z**2) * np.sqrt(n_flips * (n_shots - n_flips) / n_shots + z**2 / 4)
        lower_p = middle - diff
        upper_p = middle + diff

        processed_data.append((prob, log_err, log_err - lower_p, upper_p - log_err))

    return processed_data

def find_difference(ssd_data: list, sc_data: list):
    x1, log_err1, _, _ = zip(*(process_data_log_err(ssd_data)))
    x2, log_err2, _, _ = zip(*(process_data_log_err(sc_data)))

    for i in range(len(x1)):
        print(x1[i], log_err1[i] / log_err2[i])

    x1 = np.log10(x1)
    log_err1 = np.log10(log_err1)
    x2 = np.log10(x2)
    log_err2 = np.log10(log_err2)

    a1, b1 = np.polyfit(x1, log_err1, 1)
    a2, b2 = np.polyfit(x2, log_err2, 1)

    print(a1, b1)
    print(a2, b2)

    print(b1 - b2)
    print(10**(b1 - b2))



def plot_log_err(ssd_data: list, sc_data: list):
    x1, log_err1, lower1, upper1 = zip(*(process_data_log_err(ssd_data)))
    x2, log_err2, lower2, upper2 = zip(*(process_data_log_err(sc_data)))

    plt.errorbar(x1, log_err1, yerr=[lower1, upper1], fmt='rs-', capsize=3, label='SSD')
    plt.errorbar(x2, log_err2, yerr=[lower2, upper2], fmt='g^--', capsize=3, label='SC')

    plt.xscale('log')
    plt.yscale('log')

    plt.xlabel('Physical error rate')
    plt.ylabel('Logical error rate')
    plt.title('Physical vs. logical error rate')
    plt.legend()  
    plt.grid(True)  

    plt.tight_layout()
    plt.savefig('graphs_ssd_sc/log_vs_phys_error.png')
    plt.close()



def process_data_dec_time(data: list, code: str) -> list:
    processed_data = list()

    for prob in probs:
        times = []
        for element in data:
            if element[1] != prob:
                continue
            times.append(element[4] / element[6])
            

        df = pd.DataFrame({"time": times})
        mean = df["time"].mean()
        std_dev = df["time"].std()

        processed_data.append((prob, mean, std_dev, std_dev))

    return processed_data

def plot_dec_time(ssd_data: list, sc_data: list):
    x1, log_err1, lower1, upper1 = zip(*(process_data_dec_time(ssd_data, "ssd")))
    x2, log_err2, lower2, upper2 = zip(*(process_data_dec_time(sc_data, "sc")))

    plt.errorbar(x1, log_err1, yerr=[lower1, upper1], fmt='rs-', capsize=3, label='SSD')
    plt.errorbar(x2, log_err2, yerr=[lower2, upper2], fmt='g^--', capsize=3, label='SC')

    plt.xscale('log')
    plt.yscale('log')

    plt.xlabel('Physical error rate')
    plt.ylabel('Decoding time (s)')
    plt.title('Decoding time vs. physical error rate')
    plt.legend()  
    plt.grid(True)  

    plt.tight_layout()
    plt.savefig('graphs_ssd_sc/dec_time_vs_phys_error.png')
    plt.close()



def process_data_log_err_no_w1_err(data: list) -> list:
    processed_data = list()

    for prob in probs:
        n_flips = 0
        n_shots = 0
        for element in data:
            if element[1] != prob or element[3] != 0:
                continue
            n_flips += element[5]
            n_shots += element[6]

        alpha = 1 - CONFIDENCE
        z = norm.ppf(1 - alpha / 2)

        if n_shots == 0:
            processed_data.append((prob, 0, 0, 0))
            continue

        log_err = n_flips / n_shots

        middle = (n_flips + z**2 / 2) / (n_shots + z**2)
        diff = z/(n_shots + z**2) * np.sqrt(n_flips * (n_shots - n_flips) / n_shots + z**2 / 4)
        lower_p = middle - diff
        upper_p = middle + diff

        processed_data.append((prob, log_err, log_err - lower_p, upper_p - log_err))

    return processed_data

def plot_log_err_no_w1_err(ssd_data: list, sc_data: list):
    x1, log_err1, lower1, upper1 = zip(*(process_data_log_err_no_w1_err(ssd_data)))
    x2, log_err2, lower2, upper2 = zip(*(process_data_log_err_no_w1_err(sc_data)))

    plt.errorbar(x1, log_err1, yerr=[lower1, upper1], fmt='rs-', capsize=3, label='SSD')
    plt.errorbar(x2, log_err2, yerr=[lower2, upper2], fmt='g^--', capsize=3, label='SC')

    plt.xscale('log')
    plt.yscale('log')

    plt.xlabel('Physical error rate')
    plt.ylabel('Logical error rate')
    plt.title('Physical vs. logical error rate excluding uncorrectable weight-1 errors')
    plt.legend()  
    plt.grid(True)  

    plt.tight_layout()
    plt.savefig('graphs_ssd_sc/log_vs_phys_error_no_w1_err.png')
    plt.close()



def process_data_w1_err_cnt(data: list) -> list:
    processed_data = list()

    for prob in probs:
        w1_errs = []
        for element in data:
            if element[1] != prob:
                continue
            w1_errs.append(element[3])

        df = pd.DataFrame({"w1_errs": w1_errs})
        mean = df["w1_errs"].mean()
        std_dev = df["w1_errs"].std()

        processed_data.append((prob, mean, std_dev, std_dev))

    return processed_data

def plot_w1_err_cnt(ssd_data: list, sc_data: list):
    x1, log_err1, lower1, upper1 = zip(*(process_data_w1_err_cnt(ssd_data)))
    x2, log_err2, lower2, upper2 = zip(*(process_data_w1_err_cnt(sc_data)))

    plt.errorbar(x1, log_err1, yerr=[lower1, upper1], fmt='rs-', capsize=3, label='SSD')
    plt.errorbar(x2, log_err2, yerr=[lower2, upper2], fmt='g^--', capsize=3, label='SC')

    plt.xscale('log')
    plt.yscale('log')

    plt.xlabel('Physical error rate')
    plt.ylabel('Number of uncorrectable weight-1 errors')
    plt.title('Number of uncorrectable weight-1 errors vs. physical error rate')
    plt.legend()  
    plt.grid(True)  

    plt.tight_layout()
    plt.savefig('graphs_ssd_sc/w1_err_cnt_vs_phys_error.png')
    plt.close()



def process_data_gate_depth(data: list, prob: float) -> list:
    processed_data = list()

    depths = range(8, 23)

    for depth in depths:
        n_flips = 0
        n_shots = 0
        for element in data:
            if element[1] != prob or len(decompositions_ssd[element[0]]) != depth:
                continue
            n_flips += element[5]
            n_shots += element[6]

        if n_shots == 0:
            processed_data.append((depth, 0, 0, 0))
            continue

        alpha = 1 - CONFIDENCE
        z = norm.ppf(1 - alpha / 2)

        log_err = n_flips / n_shots

        middle = (n_flips + z**2 / 2) / (n_shots + z**2)
        diff = z/(n_shots + z**2) * np.sqrt(n_flips * (n_shots - n_flips) / n_shots + z**2 / 4)
        lower_p = middle - diff
        upper_p = middle + diff

        if log_err - lower_p < 0 or upper_p - log_err < 0:
            continue
        processed_data.append((depth, log_err, log_err - lower_p, upper_p - log_err))

    return processed_data

def plot_w1_gate_depth(ssd_data: list):
    x1, log_err1, lower1, upper1 = zip(*(process_data_gate_depth(ssd_data, 1e-6)))
    x2, log_err2, lower2, upper2 = zip(*(process_data_gate_depth(ssd_data, 1e-5)))
    x3, log_err3, lower3, upper3 = zip(*(process_data_gate_depth(ssd_data, 1e-4)))
    x4, log_err4, lower4, upper4 = zip(*(process_data_gate_depth(ssd_data, 1e-3)))

    plt.errorbar(x4, log_err4, yerr=[lower4, upper4], fmt='c8-.', capsize=3, label='p = 1e-3')
    plt.errorbar(x3, log_err3, yerr=[lower3, upper3], fmt='bo:', capsize=3, label='p = 1e-4')
    plt.errorbar(x2, log_err2, yerr=[lower2, upper2], fmt='g^--', capsize=3, label='p = 1e-5')
    plt.errorbar(x1, log_err1, yerr=[lower1, upper1], fmt='rs-', capsize=3, label='p = 1e-6')

    # plt.xscale('log')
    # plt.yscale('log')

    plt.xlabel('Gate depth')
    plt.ylabel('Logical error rate')
    plt.title('Logical error rate vs. logical gate depth for the SSD code')
    # plt.legend()
    plt.legend(bbox_to_anchor=(1.05, 0.95), loc='upper right')
    plt.grid(True)  

    plt.tight_layout()
    plt.savefig('graphs_ssd_sc/log_err_vs_depth.png')
    plt.close()



if __name__ == "__main__":
    ssd_data = get_data("ssd")
    sc_data = get_data("sc")

    new_ssd_data = list()
    for elem in ssd_data:
        gate = elem[0]
        complete_gate = True
        for prob in probs:
            if (gate, prob) not in [elem2[:2] for elem2 in ssd_data]:
                complete_gate = False
        if complete_gate:
            new_ssd_data.append(elem)
    ssd_data = new_ssd_data

    new_sc_data = list()
    for elem in sc_data:
        gate = elem[0]
        complete_gate = True
        for prob in probs:
            if (gate, prob) not in [elem2[:2] for elem2 in sc_data]:
                complete_gate = False
        if complete_gate:
            new_sc_data.append(elem)
    sc_data = new_sc_data

    ssd_data = [elem_ssd for elem_ssd in ssd_data if elem_ssd[:2] in [elem_sc[:2] for elem_sc in sc_data]]
    sc_data = [elem_sc for elem_sc in sc_data if elem_sc[:2] in [elem_ssd[:2] for elem_ssd in ssd_data]]

    cnt = sum(1 for elem in ssd_data if elem[3] != 0)
    print(cnt, len(ssd_data), cnt / len(ssd_data))

    # find_difference(ssd_data, sc_data)

    # plot_log_err(ssd_data, sc_data)
    # plot_dec_time(ssd_data, sc_data)
    # plot_log_err_no_w1_err(ssd_data, sc_data)
    # plot_w1_err_cnt(ssd_data, sc_data)
    # plot_w1_gate_depth(ssd_data)
