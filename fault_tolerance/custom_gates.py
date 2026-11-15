from surface_sim.layouts.layout import Layout
from aux import get_qubits_H, get_stabilizers_H, get_qubits_S, get_stabilizers_S, get_S_gates, get_qubits_HSH, get_stabilizers_HSH, get_HSH_gates, r, s, tau_0

def construct_set_h(correspondences: dict, tau: tuple):
    swap_pairs_out = get_qubits_H(tau)
    map_stabs_H_out = get_stabilizers_H(correspondences, tau)

    def set_fold_trans_h(layout: Layout) -> None:      
        if layout.code != "small_stellated_dodecahedron_code":
            raise ValueError(
                "This function is for small stellated dodecahedron codes, "
                f"but a layout for the code {layout.code} was given."
            )

        data_qubits = layout.data_qubits
        anc_qubits = layout.anc_qubits
        gate_label = "log_fold_trans_h"

        # these dictionaries have been precomputed
        swap_pairs = swap_pairs_out
        map_stabs_H = map_stabs_H_out

        # Store logical gate information to the data qubits
        for qubit in data_qubits:
            layout.set_param(gate_label, qubit, {"local": "H", "swap": swap_pairs[qubit]})

        # Store new stabilizer generators to the ancilla qubits
        for anc_qubit in anc_qubits:
            layout.set_param(
                gate_label,
                anc_qubit,
                {
                    "new_stab_gen": list(map_stabs_H[anc_qubit]),
                    "new_stab_gen_inv": list(map_stabs_H[anc_qubit]),
                },
            )

        return
    
    return set_fold_trans_h

def construct_set_s(correspondences: dict, dualities: list, index: int):
    tau = dualities[index]
    s_gates_out, s_dag_gates_out = get_S_gates(tau)
    cz_pairs_out = get_qubits_S(tau)
    map_stabs_S_out = get_stabilizers_S(correspondences, tau)

    def set_fold_trans_s(layout: Layout, index: int) -> None:
        if layout.code != "small_stellated_dodecahedron_code":
            raise ValueError(
                "This function is for small stellated dodecahedron codes, "
                f"but a layout for the code {layout.code} was given."
            )

        data_qubits = layout.data_qubits
        anc_qubits = layout.anc_qubits
        gate_label = f"log_fold_trans_s{index}"

        # these dictionaries have been precomputed
        s_gates, s_dag_gates = s_gates_out, s_dag_gates_out
        cz_pairs = cz_pairs_out
        map_stabs_S = map_stabs_S_out

        # Store logical gate information to the data qubits
        for qubit in data_qubits:
            gates: dict[str, str | None] = {"local": None, "cz": None}
            if qubit in s_gates:
                gates["local"] = "S"
            if qubit in s_dag_gates:
                gates["local"] = "S_DAG"
            if qubit in cz_pairs:
                gates["cz"] = cz_pairs[qubit]
            layout.set_param(gate_label, qubit, gates)

        # Store new stabilizer generators to the ancilla qubits
        for anc_qubit in anc_qubits:
            layout.set_param(
                gate_label,
                anc_qubit,
                {
                    "new_stab_gen": list(map_stabs_S[anc_qubit]),
                    "new_stab_gen_inv": list(map_stabs_S[anc_qubit]),
                },
            )
        return
    return set_fold_trans_s


def construct_set_hs(correspondences: dict, dualities: list, index: int):
    tau = dualities[index]
    s_gates_out, s_dag_gates_out = get_HSH_gates(tau)
    cz_pairs_out = get_qubits_HSH(tau)
    map_stabs_HSH_out = get_stabilizers_HSH(correspondences, tau)

    def set_fold_trans_hs(layout: Layout, index: int) -> None:
        if layout.code != "small_stellated_dodecahedron_code":
            raise ValueError(
                "This function is for small stellated dodecahedron codes, "
                f"but a layout for the code {layout.code} was given."
            )

        data_qubits = layout.data_qubits
        anc_qubits = layout.anc_qubits
        gate_label = f"log_fold_trans_hs{index}"

        # these dictionaries have been precomputed
        s_gates, s_dag_gates = s_gates_out, s_dag_gates_out
        cz_pairs = cz_pairs_out
        map_stabs_HSH = map_stabs_HSH_out

        # Store logical gate information to the data qubits
        for qubit in data_qubits:
            gates: dict[str, str | None] = {"local": None, "cz": None, "h_gate": None}
            gates["h_gate"] = "H"
            if qubit in s_gates:
                gates["local"] = "S"
            if qubit in s_dag_gates:
                gates["local"] = "S_DAG"
            if qubit in cz_pairs:
                gates["cz"] = cz_pairs[qubit]
            layout.set_param(gate_label, qubit, gates)

        # Store new stabilizer generators to the ancilla qubits
        for anc_qubit in anc_qubits:
            layout.set_param(
                gate_label,
                anc_qubit,
                {
                    "new_stab_gen": list(map_stabs_HSH[anc_qubit]),
                    "new_stab_gen_inv": list(map_stabs_HSH[anc_qubit]),
                },
            )
        return
    return set_fold_trans_hs
