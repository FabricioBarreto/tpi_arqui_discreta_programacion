from __future__ import annotations
import os

try:
    import tkinter as tk
    from tkinter import ttk, messagebox, scrolledtext
except Exception as e:
    raise RuntimeError("Tkinter no disponible") from e

# psutil
try:
    import psutil
    from collections import deque

    _HAS_PSUTIL = True
except Exception:
    _HAS_PSUTIL = False

# Importá la lógica
import core as core  # ← evita circularidad: core NO importa gui


def build_gui() -> tk.Tk:
    root = tk.Tk()
    root.title("Simulador Matricial")
    root.geometry("1400x800")
    try:
        ttk.Style().theme_use("clam")
    except Exception:
        pass
    root.configure(bg="#f0f0f0")

    # Layout principal
    main = ttk.Frame(root, padding=12)
    main.pack(fill="both", expand=True)
    main.columnconfigure(0, weight=2)
    main.columnconfigure(1, weight=1)
    main.rowconfigure(0, weight=1)

    # ===== Izquierda
    left = ttk.Frame(main)
    left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
    left.rowconfigure(2, weight=1)

    lf_input = ttk.LabelFrame(left, text=" 📊 Entrada de Matrices ", padding=10)
    lf_input.grid(row=0, column=0, sticky="nsew", pady=(0, 8))
    lf_input.columnconfigure(0, weight=1)
    lf_input.columnconfigure(1, weight=1)

    # A
    frm_a = ttk.Frame(lf_input)
    frm_a.grid(row=0, column=0, sticky="nsew", padx=(0, 4))
    ttk.Label(frm_a, text="Matriz A", font=("", 10, "bold")).pack(anchor="w")
    txt_a = scrolledtext.ScrolledText(
        frm_a, height=8, wrap="none", font=("Consolas", 10)
    )
    txt_a.pack(fill="both", expand=True)
    txt_a.insert("1.0", "1 2 3\n4 5 6")

    # B
    frm_b = ttk.Frame(lf_input)
    frm_b.grid(row=0, column=1, sticky="nsew", padx=(4, 0))
    ttk.Label(frm_b, text="Matriz B", font=("", 10, "bold")).pack(anchor="w")
    txt_b = scrolledtext.ScrolledText(
        frm_b, height=8, wrap="none", font=("Consolas", 10)
    )
    txt_b.pack(fill="both", expand=True)
    txt_b.insert("1.0", "7 8\n9 10\n11 12")

    # Ops
    lf_ops = ttk.LabelFrame(left, text=" ⚙️ Operaciones ", padding=10)
    lf_ops.grid(row=1, column=0, sticky="ew", pady=(0, 8))
    ops_top = ttk.Frame(lf_ops)
    ops_top.pack(fill="x", pady=(0, 8))
    op_var = tk.StringVar(value="sum")
    ops = [
        ("A + B", "sum"),
        ("A - B", "sub"),
        ("A × B", "mul"),
        ("k·A", "sca"),
        ("Aᵀ", "tra"),
        ("det(A)", "det"),
    ]
    for i, (lab, val) in enumerate(ops):
        ttk.Radiobutton(ops_top, text=lab, value=val, variable=op_var).grid(
            row=i // 3, column=i % 3, padx=6, pady=2, sticky="w"
        )

    k_frame = ttk.Frame(lf_ops)
    k_frame.pack(fill="x")
    ttk.Label(k_frame, text="Escalar k:").pack(side="left", padx=(0, 6))
    k_var = tk.StringVar(value="2")
    ttk.Entry(k_frame, textvariable=k_var, width=10).pack(side="left")

    btns = ttk.Frame(lf_ops)
    btns.pack(fill="x")
    ttk.Button(btns, text="▶️ Calcular", command=lambda: calculate()).pack(
        side="left", padx=4
    )
    ttk.Button(btns, text="🗑️ Limpiar Mem", command=lambda: clear_mem()).pack(
        side="left", padx=4
    )

    # Resultados
    lf_res = ttk.LabelFrame(left, text=" 📈 Resultados ", padding=10)
    lf_res.grid(row=2, column=0, sticky="nsew")
    lf_res.rowconfigure(1, weight=1)
    lf_res.rowconfigure(3, weight=1)

    ttk.Label(lf_res, text="Resultado R", font=("", 10, "bold")).grid(
        row=0, column=0, sticky="w"
    )
    txt_r = scrolledtext.ScrolledText(
        lf_res, height=8, wrap="none", font=("Consolas", 10)
    )
    txt_r.grid(row=1, column=0, sticky="nsew", pady=(4, 8))

    ttk.Label(lf_res, text="Memoria (último bloque)", font=("", 10, "bold")).grid(
        row=2, column=0, sticky="w"
    )
    txt_mem = scrolledtext.ScrolledText(
        lf_res, height=8, wrap="none", font=("Consolas", 9)
    )
    txt_mem.grid(row=3, column=0, sticky="nsew", pady=(4, 0))

    # ===== Derecha (monitor abajo solamente)
    right = ttk.Frame(main)
    right.grid(row=0, column=1, sticky="nsew")
    right.columnconfigure(0, weight=1)
    right.rowconfigure(0, weight=1)
    ttk.Frame(right).grid(row=0, column=0, sticky="nsew")  # spacer

    # Estado general de memoria (barra)
    lf_mem_vis = ttk.LabelFrame(right, text=" 💾 Estado de Memoria ", padding=10)
    lf_mem_vis.grid(row=1, column=0, sticky="ew")
    mem_info = tk.StringVar(value=f"Usado: 0 MB / {core.MEMORY_MB} MB")
    ttk.Label(lf_mem_vis, textvariable=mem_info).pack(anchor="w", pady=(0, 4))
    mem_canvas = tk.Canvas(lf_mem_vis, height=30, bg="white", highlightthickness=1)
    mem_canvas.pack(fill="x")

    # Monitoreo (abajo)
    lf_mon = ttk.LabelFrame(right, text=" 📊 Monitoreo del Sistema ", padding=10)
    lf_mon.grid(row=2, column=0, sticky="ew", pady=(8, 0))

    if _HAS_PSUTIL:
        PID = os.getpid()
        PROC = psutil.Process(PID)
        
        # Calibración inicial (necesaria para que cpu_percent funcione)
        PROC.cpu_percent(interval=0.1)
        psutil.cpu_percent(interval=0.1)
        
        cpu_sys_hist = deque(maxlen=120)
        cpu_proc_hist = deque(maxlen=120)

        grid = ttk.Frame(lf_mon)
        grid.pack(fill="x", pady=(0, 8))

        def add_metric(lbl, r):
            ttk.Label(grid, text=lbl).grid(row=r, column=0, sticky="w")
            bar = ttk.Progressbar(grid, length=200, maximum=100)
            bar.grid(row=r, column=1, padx=8)
            var = tk.StringVar(value="0%")
            ttk.Label(grid, textvariable=var, width=8).grid(row=r, column=2)
            return bar, var

        cpu_sys_bar, cpu_sys_var = add_metric("CPU Sistema:", 0)
        cpu_proc_bar, cpu_proc_var = add_metric("CPU Proceso:", 1)
        ram_var = tk.StringVar(value="0 MB")
        ttk.Label(grid, text="RAM Proceso:").grid(row=2, column=0, sticky="w")
        ttk.Label(grid, textvariable=ram_var).grid(row=2, column=1, sticky="w", padx=8)

        io_var = tk.StringVar(value="R: 0 B | W: 0 B")
        ttk.Label(grid, text="I/O Proceso:").grid(row=3, column=0, sticky="w")
        ttk.Label(grid, textvariable=io_var).grid(
            row=3, column=1, columnspan=2, sticky="w", padx=8
        )

        spark = tk.Canvas(lf_mon, height=80, bg="white", highlightthickness=1)
        spark.pack(fill="x")

        last_io = [PROC.io_counters() if hasattr(PROC, "io_counters") else None]

        def update_mon():
          try:
              cpu_sys = psutil.cpu_percent(interval=None)
              cpu_prc = PROC.cpu_percent(interval=None)
              rss_mb = PROC.memory_info().rss / (1024 * 1024)
              cpu_sys_hist.append(cpu_sys)
              cpu_proc_hist.append(cpu_prc)
              cpu_sys_bar["value"] = cpu_sys
              cpu_proc_bar["value"] = min(cpu_prc, 100)
              cpu_sys_var.set(f"{cpu_sys:.1f}%")
              cpu_proc_var.set(f"{cpu_prc:.1f}%")
              ram_var.set(f"{rss_mb:.1f} MB")
              if last_io[0]:
                  io2 = PROC.io_counters()
                  r = max(0, io2.read_bytes - last_io[0].read_bytes)
                  w = max(0, io2.write_bytes - last_io[0].write_bytes)
                  io_var.set(f"R: {r} B | W: {w} B (Δ/0.5s)")
                  last_io[0] = io2

              # sparkline
              spark.delete("all")
              w = int(spark["width"])
              h = int(spark["height"])
              
              # Solo dibujar si hay datos
              if len(cpu_sys_hist) > 0 and len(cpu_proc_hist) > 0:
                  all_vals = list(cpu_sys_hist) + list(cpu_proc_hist)
                  m = max(all_vals) if all_vals else 1.0
                  
                  # Evitar división por cero
                  if m < 0.01:
                      m = 1.0

                  def draw(series, color):
                      if len(series) < 2:  # Necesita al menos 2 puntos
                          return
                      pts = [
                          (
                              int(i * (w - 1) / max(1, len(series) - 1)),
                              h - int((v / m) * (h - 1)),
                          )
                          for i, v in enumerate(series)
                      ]
                      for i in range(1, len(pts)):
                          spark.create_line(*pts[i - 1], *pts[i], fill=color, width=2)

                  draw(cpu_sys_hist, "#0066cc")
                  draw(cpu_proc_hist, "#00cc66")
          finally:
              lf_mon.after(500, update_mon)
        update_mon()
    else:
        ttk.Label(
            lf_mon, text="⚠️ psutil no disponible\npip install psutil", justify="center"
        ).pack()

    # ===== Funciones GUI (usan core)
    def update_mem_canvas():
        mem_canvas.delete("all")
        w = int(mem_canvas["width"])
        used_w = int(w * (core.NEXT / core.CAP))
        used_mb = (core.NEXT * 8) / (1024 * 1024)
        mem_canvas.create_rectangle(0, 0, used_w, 30, fill="#4CAF50", outline="")
        mem_canvas.create_rectangle(used_w, 0, w, 30, fill="#E0E0E0", outline="")
        mem_canvas.create_text(w / 2, 15, text=f"{(core.NEXT/core.CAP)*100:.1f}% usado")
        mem_info.set(f"Usado: {used_mb:.2f} MB / {core.MEMORY_MB} MB")

    def calculate():
        try:
            A = core.parse_matrix(txt_a.get("1.0", "end-1c"))
            opv = op_var.get()
            B = None
            if opv in ("sum", "sub", "mul"):
                B = core.parse_matrix(txt_b.get("1.0", "end-1c"))
            if opv == "sum":
                R = core.add(A, B)
            elif opv == "sub":
                R = core.sub(A, B)
            elif opv == "mul":
                R = core.matmul(A, B)
            elif opv == "sca":
                R = core.scal(A, float(k_var.get()))
            elif opv == "tra":
                R = core.trans(A)
            elif opv == "det":
                det = core.determinant(A)
                R = [[det]]
                messagebox.showinfo(
                    "Determinante",
                    f"det(A)={det:.6f}\n"
                    + ("SINGULAR" if abs(det) < 1e-10 else "INVERSIBLE"),
                )
            else:
                messagebox.showerror("Error", "Operación no válida")
                return

            txt_r.delete("1.0", "end")
            txt_r.insert("1.0", core.pretty(R))
            base, size = core.alloc_write(core.flatten(R))
            txt_mem.delete("1.0", "end")
            txt_mem.insert("1.0", core.mem_dump(base, size, 8))
            update_mem_canvas()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def clear_mem():
        core.reset_mem()
        txt_mem.delete("1.0", "end")
        update_mem_canvas()
        messagebox.showinfo("Memoria", "Memoria reseteada")

    update_mem_canvas()
    return root
