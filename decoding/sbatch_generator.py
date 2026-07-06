start_index = 0
stop_index = 10

code = f"""#!/bin/bash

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
    for i in range (0, 500, 10):
        j = i + 10
        start_index = i
        stop_index = j
        with open(f"runs_ssd/run_{i}_{j}.sh", "w") as file:
            file.write(code)