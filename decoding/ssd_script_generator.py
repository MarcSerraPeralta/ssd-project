def generate_script(start_index: int, stop_index: int) -> str:
    return f"""
import stim
from stimbposd import detector_error_model_to_check_matrices
import time
from ldpc import BpOsdDecoder

start_index = {start_index}
stop_index = {stop_index}

probs = [0.000001, 0.000005, 0.00001, 0.00005, 0.0001, 0.0005, 0.001]
# shot_cnts = [1000000000, 100000000, 100000000, 1000000, 1000000, 10000, 10000]
shot_cnts = [10000000, 10000000, 10000000, 1000000, 100000, 10000, 10000]


def find_best_gamma(dem):
    mats = detector_error_model_to_check_matrices(dem)
    check_matrix = mats.check_matrix
    observables_matrix = mats.observables_matrix

    best_gamma = 0.0
    best_err_cnt = 1e10

    for gamma in range(50, 100, 5):
        gamma = gamma / 1000
        decoder = BpOsdDecoder(
            pcm=mats.check_matrix, 
            error_channel=list(mats.priors),
            max_iter=500,
            schedule="serial_horizontal",
            gamma=gamma,
            ms_scaling_factor=0.0,
            bp_method="ms",
            osd_order=0,
        )

        cnt = 0
        err = [0 for _ in range(check_matrix.shape[1])]
        for i in range(check_matrix.shape[1]):
            err[i] = 1

            syndrome = check_matrix @ err
            corr = decoder.decode(syndrome)
            residual_err = (err + corr) % 2
            err_on_observables = (observables_matrix @ residual_err) % 2

            if any(err_on_observables):
                cnt += 1
            
            err[i] = 0
        
        if cnt < best_err_cnt:
            best_err_cnt = cnt
            best_gamma = gamma
    
    return best_gamma, best_err_cnt


def simulate_log_op_from_circuit(code: str, circuit_index: int, prob: float):
    circuit = stim.Circuit.from_file(f"/home/idraganescu/../../scratch/idraganescu/thesis/ssd-project-copy/decomposition/circuits/{{code}}/gate_{{circuit_index}}_prob_{{prob}}.txt")

    start_time = time.time()

    sampler = circuit.compile_detector_sampler()
    detectors, observables = sampler.sample(
        shots=shot_cnts[probs.index(prob)],
        separate_observables=True
    )

    dem = circuit.detector_error_model(decompose_errors=False)
    mats = detector_error_model_to_check_matrices(dem)
    check_matrix = mats.check_matrix
    observables_matrix = mats.observables_matrix

    gamma, undecodable_weight1_error_cnt = find_best_gamma(dem)

    decoder = BpOsdDecoder(
        pcm=check_matrix, 
        error_channel=list(mats.priors),
        max_iter=500,
        schedule="serial_horizontal",
        gamma=gamma,
        ms_scaling_factor=0.0,
        bp_method="ms",
        osd_method="osd_e",
        osd_order=0,
    )

    cnt = 0
    for i in range(len(detectors)):
        syndrome = detectors[i]
        actual_observables = observables[i]

        predicted_error = decoder.decode(syndrome)
        predicted_observables = (observables_matrix @ predicted_error) % 2

        logical_errors = predicted_observables ^ actual_observables
        if 1 in logical_errors[:4]:
            cnt += 1

    end_time = time.time()

    with open(f"/home/idraganescu/../../scratch/idraganescu/thesis/ssd-project-copy/decoding/results/{{code}}/{{start_index}}_{{stop_index}}_circuits_decoded.txt", "a") as file:
        file.write(f"({{circuit_index}}, {{prob}}, {{gamma}}, {{undecodable_weight1_error_cnt}}, {{end_time - start_time}}, {{cnt}}, {{len(detectors)}}),\\n")
    



if __name__ == "__main__":
    for i in range(start_index, stop_index):
        for prob in probs:
            simulate_log_op_from_circuit("ssd", i, prob)
"""

if __name__ == "__main__":
    for start_index in range (0, 20, 10):
        stop_index = start_index + 10
        with open(f"scripts_ssd/decoding_{start_index}_{stop_index}.py", "w") as file:
            file.write(generate_script(start_index, stop_index))

# 2 changes for sc -> change "ssd" to "sc" in the text code; change scripts_ssd to scripts_sc