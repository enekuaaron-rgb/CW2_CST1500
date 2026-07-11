import streamlit as st
import pandas as pd


def round_robin_scheduling(processes, arrival_times, burst_times, quantum):
    n = len(processes)

    remaining_burst = burst_times[:]

    completion_time = [0] * n

    ready_queue = []

    added_to_queue = [False] * n

    current_time = 0
    completed_processes = 0

    order = sorted(range(n), key=lambda i: (arrival_times[i], i))

    # Start with all processes that arrive at time 0
    for i in order:
        if arrival_times[i] <= current_time:
            ready_queue.append(i)
            added_to_queue[i] = True

    while completed_processes < n:
        if not ready_queue:
            future_arrivals = [arrival_times[i] for i in range(n)
                                if not added_to_queue[i]]
            if future_arrivals:
                current_time = min(future_arrivals)
                for i in order:
                    if not added_to_queue[i] and arrival_times[i] <= current_time:
                        ready_queue.append(i)
                        added_to_queue[i] = True
            else:
                break
            continue

        current_process = ready_queue.pop(0)

        time_slice = min(quantum, remaining_burst[current_process])
        current_time += time_slice
        remaining_burst[current_process] -= time_slice

        for i in order:
            if not added_to_queue[i] and arrival_times[i] <= current_time:
                ready_queue.append(i)
                added_to_queue[i] = True

        if remaining_burst[current_process] > 0:
            ready_queue.append(current_process)
        else:
            completion_time[current_process] = current_time
            completed_processes += 1

    results = []
    total_waiting = 0
    total_turnaround = 0

    for i in range(n):
        turnaround = completion_time[i] - arrival_times[i]
        waiting = turnaround - burst_times[i]
        total_turnaround += turnaround
        total_waiting += waiting

        results.append({
            "process": processes[i],
            "arrival": arrival_times[i],
            "burst": burst_times[i],
            "completion": completion_time[i],
            "turnaround": turnaround,
            "waiting": waiting,
        })

    avg_waiting = total_waiting / n
    avg_turnaround = total_turnaround / n

    return results, avg_waiting, avg_turnaround


def validate_inputs(quantum_text, rows):
    """Validate the raw string inputs coming from the Streamlit widgets.
    Mirrors the validation logic from the original Tkinter app."""

    quantum_text = quantum_text.strip()
    if not quantum_text:
        raise ValueError("Time Quantum cannot be empty.")
    try:
        quantum = int(quantum_text)
    except ValueError:
        raise ValueError("Time Quantum must be a whole number.")
    if quantum <= 0:
        raise ValueError("Time Quantum must be greater than zero.")

    processes = []
    arrival_times = []
    burst_times = []

    for index, (burst_text, arrival_text) in enumerate(rows, start=1):
        burst_text = str(burst_text).strip()
        arrival_text = str(arrival_text).strip()

        if not burst_text or not arrival_text:
            raise ValueError(f"Process {index}: Burst Time and Arrival Time "
                              f"cannot be left empty.")

        try:
            burst = int(burst_text)
        except ValueError:
            raise ValueError(f"Process {index}: Burst Time must be a whole number.")

        try:
            arrival = int(arrival_text)
        except ValueError:
            raise ValueError(f"Process {index}: Arrival Time must be a whole number.")

        if burst <= 0:
            raise ValueError(f"Process {index}: Burst Time must be greater than zero.")
        if arrival < 0:
            raise ValueError(f"Process {index}: Arrival Time cannot be negative.")

        processes.append(index)
        arrival_times.append(arrival)
        burst_times.append(burst)

    return processes, arrival_times, burst_times, quantum


def main():
    st.set_page_config(page_title="Round Robin CPU Scheduler", layout="centered")

    st.title("Round Robin CPU Scheduling")

    # --- Top controls: number of processes + quantum ---
    top_col1, top_col2, top_col3 = st.columns([2, 1, 2])

    with top_col1:
        num_processes = st.number_input(
            "Number of Processes:", min_value=1, max_value=10,
            value=st.session_state.get("num_processes", 4), step=1,
            key="num_proc_input"
        )

    with top_col3:
        quantum_text = st.text_input("Time Quantum:", value="2", key="quantum_input")

    st.session_state["num_processes"] = num_processes

    st.divider()

    # --- Process input table ---
    default_bursts = [5, 3, 7, 2]

    st.subheader("Process Details")
    header_cols = st.columns([1, 1, 1])
    header_cols[0].markdown("**Process**")
    header_cols[1].markdown("**Burst Time**")
    header_cols[2].markdown("**Arrival Time**")

    rows = []
    for i in range(int(num_processes)):
        row_cols = st.columns([1, 1, 1])
        row_cols[0].markdown(f"P{i + 1}")

        default_burst = str(default_bursts[i]) if i < len(default_bursts) else ""
        burst_val = row_cols[1].text_input(
            f"Burst Time P{i + 1}", value=default_burst,
            key=f"burst_{i}", label_visibility="collapsed"
        )
        arrival_val = row_cols[2].text_input(
            f"Arrival Time P{i + 1}", value="0",
            key=f"arrival_{i}", label_visibility="collapsed"
        )
        rows.append((burst_val, arrival_val))

    st.divider()

    # --- Run button ---
    run_clicked = st.button("Run Scheduling", type="primary")

    status_placeholder = st.empty()
    results_placeholder = st.empty()
    averages_placeholder = st.empty()

    if run_clicked:
        try:
            processes, arrival_times, burst_times, quantum = validate_inputs(
                quantum_text, rows
            )
        except ValueError as e:
            status_placeholder.error(str(e))
            return

        status_placeholder.info("Calculating Round Robin schedule...")

        try:
            results, avg_waiting, avg_turnaround = round_robin_scheduling(
                processes, arrival_times, burst_times, quantum
            )
        except Exception as e:
            status_placeholder.error(f"An error occurred: {e}")
            return

        df = pd.DataFrame(results)
        df = df.rename(columns={
            "process": "Process",
            "arrival": "Arrival",
            "burst": "Burst",
            "completion": "Completion",
            "turnaround": "Turnaround",
            "waiting": "Waiting",
        })

        results_placeholder.dataframe(df, use_container_width=True, hide_index=True)

        averages_placeholder.markdown(
            f"**Average Waiting Time:** {avg_waiting:.2f}  &nbsp;&nbsp;&nbsp;"
            f"**Average Turnaround Time:** {avg_turnaround:.2f}"
        )

        status_placeholder.success("Calculation complete.")


if __name__ == "__main__":
    main()

