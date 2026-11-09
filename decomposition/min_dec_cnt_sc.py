from results.min_decomposition_sc import decompositions_sc

if __name__ == "__main__":
    for dec in decompositions_sc:
        cnt = 0
        for gate in dec:
            if gate < 5 or gate >= 15:
                cnt += 1
        with open("results/cnt_sc.txt", "a") as file:
            file.write(str(cnt))
            file.write("\n")