import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import customtkinter as ctk
import sympy as sp
import numpy as np
import matplotlib.pyplot as plt
import csv
import tempfile

# PDF
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter

# Import methods
from methods.bisection import bisection
from methods.newton import newton
from methods.secant import secant
from methods.regula_falsi import regula_falsi
from methods.iteration import iteration


# -------- Parse Function --------
def parse_function(expr):
    x = sp.symbols('x')
    try:
        expr = expr.replace("^", "**")
        f_expr = sp.sympify(expr)
        f = sp.lambdify(x, f_expr, "numpy")
        df = sp.lambdify(x, sp.diff(f_expr, x), "numpy")
        return f, df
    except Exception as e:
        print("Parse Error:", e)
        return None, None


# -------- Auto Guess --------
def find_initial_guess(f, center=0, radius=50, steps=2000):
    x_vals = np.linspace(center - radius, center + radius, steps)
    try:
        y_vals = f(x_vals)
        valid = np.where(np.isfinite(y_vals))[0]

        for i in range(len(valid) - 1):
            if np.sign(y_vals[valid[i]]) != np.sign(y_vals[valid[i+1]]):
                return float(x_vals[valid[i]]), float(x_vals[valid[i+1]])
    except:
        pass

    return -1.0, 1.0


# -------- Plot --------
def plot_graph(f):
    x = np.linspace(-10, 10, 400)
    y = f(x)
    plt.figure()
    plt.axhline(0)
    plt.plot(x, y)
    plt.title("Function Graph")
    plt.grid()
    plt.show()


# -------- EXPORT CSV --------
def export_csv():
    if not tree.get_children():
        messagebox.showerror("Error", "No data to export.")
        return

    file_path = filedialog.asksaveasfilename(defaultextension=".csv")
    if not file_path:
        return

    with open(file_path, "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow(["Function", func_entry.get()])
        writer.writerow(["Method", method_var.get()])
        writer.writerow([])

        writer.writerow(["Iteration", "x", "Error"])

        for row in tree.get_children():
            writer.writerow(tree.item(row)["values"])

    messagebox.showinfo("Success", "CSV exported successfully!")


# -------- EXPORT PDF --------
def export_pdf():
    if not tree.get_children():
        messagebox.showerror("Error", "No data to export.")
        return

    file_path = filedialog.asksaveasfilename(defaultextension=".pdf")
    if not file_path:
        return

    doc = SimpleDocTemplate(file_path, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("Root Finding Report", styles["Title"]))
    elements.append(Spacer(1, 10))

    elements.append(Paragraph(f"Function: {func_entry.get()}", styles["Normal"]))
    elements.append(Paragraph(f"Method: {method_var.get()}", styles["Normal"]))
    elements.append(Spacer(1, 10))

    # Table
    data = [["Iteration", "x", "Error"]]
    for row in tree.get_children():
        data.append(tree.item(row)["values"])

    table = Table(data)
    table.setStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
    ])

    elements.append(table)
    elements.append(Spacer(1, 20))

    # Graph
    try:
        f, _ = parse_function(func_entry.get())
        x = np.linspace(-10, 10, 400)
        y = f(x)

        temp = tempfile.NamedTemporaryFile(delete=False, suffix=".png")

        plt.figure()
        plt.plot(x, y)
        plt.axhline(0)
        plt.grid()
        plt.savefig(temp.name)
        plt.close()

        elements.append(Paragraph("Graph:", styles["Normal"]))
        elements.append(Image(temp.name, width=400, height=250))

    except:
        elements.append(Paragraph("Graph not available", styles["Normal"]))

    doc.build(elements)
    messagebox.showinfo("Success", "PDF exported successfully!")


# -------- Solve --------
def solve():
    expr = func_entry.get()
    f, df = parse_function(expr)

    if f is None:
        messagebox.showerror("Error", "Invalid function")
        return

    method = method_var.get()

    try:
        if method == "Bisection":
            a, b = find_initial_guess(f)
            root, it, steps = bisection(f, a, b)

        elif method == "Regula Falsi":
            a, b = find_initial_guess(f)
            root, it, steps = regula_falsi(f, a, b)

        elif method == "Secant":
            x0, x1 = find_initial_guess(f)
            root, it, steps = secant(f, x0, x1)

        elif method == "Newton-Raphson":
            x0, _ = find_initial_guess(f)
            root, it, steps = newton(f, df, x0)

        elif method == "Fixed Point Iteration":
            root, it, steps = iteration(f, 0.0)

        result_var.set(f"Root: {root:.6f} | Iterations: {it}")

        for row in tree.get_children():
            tree.delete(row)

        for step in steps:
            tree.insert("", "end", values=step)

    except Exception as e:
        messagebox.showerror("Error", str(e))


# -------- MODERN UI --------
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

root = ctk.CTk()
root.title("Universal Root Solver")
root.geometry("900x700")

# -------- MAIN CONTAINER --------
main_frame = ctk.CTkFrame(root, corner_radius=15)
main_frame.pack(padx=20, pady=20, fill="both", expand=True)

# -------- TITLE --------
title = ctk.CTkLabel(main_frame, text="Root Finding Calculator",
                     font=("Segoe UI", 26, "bold"))
title.pack(pady=(20, 10))

# -------- INPUT SECTION --------
input_frame = ctk.CTkFrame(main_frame, corner_radius=10)
input_frame.pack(pady=10, padx=20, fill="x")

# Function input
ctk.CTkLabel(input_frame, text="f(x) =", font=("Segoe UI", 16, "bold")).grid(row=0, column=0, padx=10, pady=10)

func_entry = ctk.CTkEntry(input_frame, width=400, font=("Segoe UI", 14))
func_entry.grid(row=0, column=1, pady=10)
func_entry.insert(0, "x * exp(x) - 1")

# Method dropdown
ctk.CTkLabel(input_frame, text="Method:", font=("Segoe UI", 16, "bold")).grid(row=1, column=0, padx=10, pady=10)

method_var = tk.StringVar(value="Bisection")
method_menu = ctk.CTkComboBox(input_frame, variable=method_var,
                              values=["Bisection", "Regula Falsi", "Secant",
                                      "Newton-Raphson", "Fixed Point Iteration"],
                              width=300)
method_menu.grid(row=1, column=1, pady=10)

# -------- BUTTON SECTION --------
btn_frame = ctk.CTkFrame(main_frame, corner_radius=10)
btn_frame.pack(pady=15)

ctk.CTkButton(btn_frame, text="Calculate", width=140,
              fg_color="#2ECC71", command=solve).grid(row=0, column=0, padx=10, pady=10)

ctk.CTkButton(btn_frame, text="Plot Graph", width=140,
              command=lambda: plot_graph(parse_function(func_entry.get())[0])).grid(row=0, column=1, padx=10)

ctk.CTkButton(btn_frame, text="Export CSV", width=140,
              fg_color="#3498DB", command=export_csv).grid(row=1, column=0, padx=10, pady=10)

ctk.CTkButton(btn_frame, text="Export PDF", width=140,
              fg_color="#9B59B6", command=export_pdf).grid(row=1, column=1, padx=10)

# -------- RESULT --------
result_var = tk.StringVar()
result_label = ctk.CTkLabel(main_frame, textvariable=result_var,
                            font=("Segoe UI", 18, "bold"),
                            text_color="#E74C3C")
result_label.pack(pady=10)

# -------- TABLE SECTION --------
table_container = ctk.CTkFrame(main_frame, corner_radius=10)
table_container.pack(padx=20, pady=10, fill="both", expand=True)

columns = ("Iteration", "x", "Error")
tree = ttk.Treeview(table_container, columns=columns, show="headings", height=10)

# Style table
style = ttk.Style()
style.theme_use("default")

style.configure("Treeview",
                background="#2B2B2B",
                foreground="white",
                rowheight=30,
                fieldbackground="#2B2B2B")

style.configure("Treeview.Heading",
                background="#1F1F1F",
                foreground="white",
                font=("Segoe UI", 12, "bold"))

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor="center")

tree.pack(fill="both", expand=True, padx=10, pady=10)

root.mainloop()