import matplotlib
matplotlib.use('Agg')
import numpy as np
import matplotlib.pyplot as plt

def generate_histogram(code: str):
    filename = f"cnt_{code}.txt"
    # print("first print ---------------------------------------------------------")
    # 1. Read the numbers from the file
    try:
        with open(filename, 'r') as file:
            # Convert each line to a float, ignoring empty lines
            numbers = [float(line.strip()) for line in file if line.strip()]
    except FileNotFoundError:
        print(f"Error: The file '{filename}' was not found.")
        return
    except ValueError:
        print("Error: The file contains non-numeric data.")
        return

    # print("second print ---------------------------------------------------------")
    # 2. Create the histogram
    plt.hist(numbers, bins=np.arange(min(numbers), max(numbers) + 1) - 0.5, color='skyblue', edgecolor='black')
    
    # print("third print ---------------------------------------------------------")
    # 3. Add labels and title
    plt.title(f'Count of circuits of a specific depth for the {"surface code" if code == "sc" else "ssd"} ', fontsize=14)
    plt.xlabel('Depth', fontsize=12)
    plt.ylabel('Count', fontsize=12)
    
    # Add a grid for better readability
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    
    # Adjust layout to prevent label truncation
    plt.tight_layout()
    
    # print("third print ---------------------------------------------------------")
    # 4. Save and display
    plt.savefig(f"histogram_{code}.png")
    plt.show()

if __name__ == "__main__":
    # Run the function
    generate_histogram('sc')