def generate_script(start_index: int, stop_index: int) -> str:
    return f"""#!/bin/bash

#SBATCH --job-name="gate_ssd"
#SBATCH --time=30:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --partition=memory
#SBATCH --mem-per-cpu=15GB
#SBATCH --account=education-as-msc-qist
module load 2025
module load openmpi
module load py-mpi4py
source ../venv/bin/activate

srun python ../decoding/scripts_ssd/decoding_{start_index}_{stop_index}.py --export=ALL
"""


if __name__ == "__main__":
    for start_index in range (0, 20, 10):
        stop_index = start_index + 10
        with open(f"runs_ssd/run_{start_index}_{stop_index}.sh", "w") as file:
            file.write(generate_script(start_index, stop_index))

# 2 changes for sc -> change "scripts_ssd" to "scripts_sc" in the text code; change runs_ssd to runs_sc