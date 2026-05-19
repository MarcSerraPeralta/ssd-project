import matplotlib.pyplot as plt

def generate_histogram(code: str):
    filename = f"cnt_{code}.txt"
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

    # 2. Create the histogram
    plt.hist(numbers, bins='auto', color='skyblue', edgecolor='black')
    
    # 3. Add labels and title
    plt.title('Histogram of Values from numbers.txt', fontsize=14)
    plt.xlabel('Value', fontsize=12)
    plt.ylabel('Frequency', fontsize=12)
    
    # Add a grid for better readability
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    
    # Adjust layout to prevent label truncation
    plt.tight_layout()
    
    # 4. Save and display
    plt.savefig(f"histogram_{code}.png")
    plt.show()

# Run the function
generate_histogram('sc')