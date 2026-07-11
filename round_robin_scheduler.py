import threading
import tkinter as tk
from tkinter import ttk, messagebox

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


class RoundRobinApp:


    def __init__(self, root):
        self.root = root
        self.root.title("Round Robin CPU Scheduler ")
        self.root.geometry("650x520")
        self.root.resizable(False, False)

        self.num_processes = 4
        self.entry_rows = []  
        self.build_widgets()


    def build_widgets(self):

        title = tk.Label(self.root, text="Round Robin CPU Scheduling",
                          font=("Arial", 16, "bold"))
        title.pack(pady=10)

    
        top_frame = tk.Frame(self.root)
        top_frame.pack(pady=5)

        tk.Label(top_frame, text="Number of Processes:").grid(row=0, column=0, padx=5)
        self.num_proc_entry = tk.Entry(top_frame, width=5)
        self.num_proc_entry.insert(0, str(self.num_processes))
        self.num_proc_entry.grid(row=0, column=1, padx=5)

        tk.Button(top_frame, text="Set", command=self.rebuild_process_table
                  ).grid(row=0, column=2, padx=5)

        tk.Label(top_frame, text="Time Quantum:").grid(row=0, column=3, padx=(20, 5))
        self.quantum_entry = tk.Entry(top_frame, width=5)
        self.quantum_entry.insert(0, "2")  # default quantum per brief
        self.quantum_entry.grid(row=0, column=4, padx=5)

    
        self.table_frame = tk.Frame(self.root)
        self.table_frame.pack(pady=10)

        self.rebuild_process_table()

    
        self.run_button = tk.Button(self.root, text="Run Scheduling",
                                     bg="#4CAF50", fg="white",
                                     font=("Arial", 11, "bold"),
                                     command=self.on_run_clicked)
        self.run_button.pack(pady=10)

    
        self.status_label = tk.Label(self.root, text="", fg="blue")
        self.status_label.pack()

        columns = ("process", "arrival", "burst", "completion", "turnaround", "waiting")
        headings = ("Process", "Arrival", "Burst", "Completion", "Turnaround", "Waiting")

        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=8)
        for col, head in zip(columns, headings):
            self.tree.heading(col, text=head)
            self.tree.column(col, width=90, anchor="center")
        self.tree.pack(pady=10)

        self.averages_label = tk.Label(self.root, text="", font=("Arial", 10, "bold"))
        self.averages_label.pack(pady=5)


    def rebuild_process_table(self):
        
        try:
            n = int(self.num_proc_entry.get())
            if n <= 0:
                raise ValueError("Number of processes must be positive.")
            if n > 10:
                raise ValueError("Please enter 10 processes or less.")
        except ValueError as e:
            messagebox.showerror("Invalid Input",
                                  f"Please enter a valid whole number of processes.\n({e})")
            return

        self.num_processes = n

        for widget in self.table_frame.winfo_children():
            widget.destroy()
        self.entry_rows = []

        # Column headings for the inputing the  table
        tk.Label(self.table_frame, text="Process").grid(row=0, column=0, padx=8)
        tk.Label(self.table_frame, text="Burst Time").grid(row=0, column=1, padx=8)
        tk.Label(self.table_frame, text="Arrival Time").grid(row=0, column=2, padx=8)

        
        default_bursts = [5, 3, 7, 2]

        for i in range(n):
            tk.Label(self.table_frame, text=f"P{i + 1}").grid(row=i + 1, column=0)

            burst_entry = tk.Entry(self.table_frame, width=8)
            if i < len(default_bursts):
                burst_entry.insert(0, str(default_bursts[i]))
            burst_entry.grid(row=i + 1, column=1, padx=5, pady=2)

            arrival_entry = tk.Entry(self.table_frame, width=8)
            arrival_entry.insert(0, "0")  # default arrival time = 0, per brief
            arrival_entry.grid(row=i + 1, column=2, padx=5, pady=2)

            self.entry_rows.append((burst_entry, arrival_entry))

   
    def validate_inputs(self):
       
        quantum_text = self.quantum_entry.get().strip()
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

    
        for index, (burst_entry, arrival_entry) in enumerate(self.entry_rows, start=1):
            burst_text = burst_entry.get().strip()
            arrival_text = arrival_entry.get().strip()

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

    
    def on_run_clicked(self):
       
        try:
            processes, arrival_times, burst_times, quantum = self.validate_inputs()
        except ValueError as e:
            
            messagebox.showerror("Invalid Input", str(e))
            return

    
        self.run_button.config(state="disabled")
        self.status_label.config(text="Calculating Round Robin schedule")

       
        for row in self.tree.get_children():
            self.tree.delete(row)
        self.averages_label.config(text="")

        
        worker_thread = threading.Thread(
            target=self.run_scheduling_thread,
            args=(processes, arrival_times, burst_times, quantum),
            daemon=True  # thread closes automatically if the app is closed
        )
        worker_thread.start()

    
    def run_scheduling_thread(self, processes, arrival_times, burst_times, quantum):
       
        try:
            results, avg_waiting, avg_turnaround = round_robin_scheduling(
                processes, arrival_times, burst_times, quantum
            )
           
            self.root.after(0, self.display_results, results, avg_waiting, avg_turnaround)

        except Exception as e:
           
            self.root.after(0, self.display_error, str(e))

    
    def display_results(self, results, avg_waiting, avg_turnaround):
        """Updates the GUI with the calculated results (runs on main thread)."""
        for row in results:
            self.tree.insert("", "end", values=(
                row["process"], row["arrival"], row["burst"],
                row["completion"], row["turnaround"], row["waiting"]
            ))

        self.averages_label.config(
            text=f"Average Waiting Time: {avg_waiting:.2f}    "
                 f"Average Turnaround Time: {avg_turnaround:.2f}"
        )
        self.status_label.config(text="Calculation complete.")
        self.run_button.config(state="normal")

   
    def display_error(self, message):

        self.status_label.config(text="An error occurred.")
        self.run_button.config(state="normal")
        messagebox.showerror("Calculation Error", message)


if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = RoundRobinApp(root)
        root.mainloop()
    except Exception as main_error:
        print(f"error occurred while starting the application: {main_error}")


