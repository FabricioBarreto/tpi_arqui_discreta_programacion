from __future__ import annotations
from typing import List, Tuple

# ============ MEMORIA LINEAL ============
MEMORY_MB = 40 
CAP = (MEMORY_MB * 1024 * 1024) // 8
MEM: List[float] = [0.0] * CAP
NEXT = 0

def reset_mem() -> None:
    global MEM, NEXT
    MEM, NEXT = [0.0] * CAP, 0


def alloc_write(flat: List[float]) -> Tuple[int, int]:
    global NEXT
    n = len(flat)
    if NEXT + n > CAP:
        raise MemoryError("Memoria insuficiente")
    base = NEXT
    MEM[base : base + n] = flat
    NEXT += n
    return base, n


def mem_dump(base: int, size: int, width: int = 8) -> str:
    return "\n".join(
        f"{p:06d}: "
        + " ".join(f"{v:7.3f}" for v in MEM[p : min(p + width, base + size)])
        for p in range(base, base + size, width)
    )

# ============ OPERACIONES ============
Matrix = List[List[float]]

def parse_matrix(text: str) -> Matrix:
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
    if not lines:
        raise ValueError("Matriz vacía")
    rows: Matrix = []
    for ln in lines:
        try:
            rows.append(list(map(float, ln.replace(",", ".").split())))
        except ValueError:
            raise ValueError(f"Fila inválida: '{ln}'")
    w = len(rows[0])
    if any(len(r) != w for r in rows):
        raise ValueError("Filas con distinta cantidad de columnas")
    return rows

def pretty(mat: Matrix) -> str:
    return "\n".join(" ".join(f"{x:.3f}" for x in row) for row in mat)

def flatten(mat: Matrix) -> List[float]:
    r, c = len(mat), len(mat[0])
    return [mat[i][j] for i in range(r) for j in range(c)]

def add(A: Matrix, B: Matrix) -> Matrix:
    if len(A) != len(B) or len(A[0]) != len(B[0]):
        raise ValueError("Dimensiones incompatibles")
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))] for i in range(len(A))]

def sub(A: Matrix, B: Matrix) -> Matrix:
    if len(A) != len(B) or len(A[0]) != len(B[0]):
        raise ValueError("Dimensiones incompatibles")
    return [[A[i][j] - B[i][j] for j in range(len(A[0]))] for i in range(len(A))]

def scal(A: Matrix, k: float) -> Matrix:
    return [[k * A[i][j] for j in range(len(A[0]))] for i in range(len(A))]

def trans(A: Matrix) -> Matrix:
    return [[A[i][j] for i in range(len(A))] for j in range(len(A[0]))]

def matmul(A: Matrix, B: Matrix) -> Matrix:
    if len(A[0]) != len(B):
        raise ValueError("Dimensiones incompatibles")
    r, n, c = len(A), len(A[0]), len(B[0])
    R = [[0.0] * c for _ in range(r)]
    for i in range(r):
        for k in range(n):
            aik = A[i][k]
            for j in range(c):
                R[i][j] += aik * B[k][j]
    return R

def determinant(A: Matrix) -> float:
    n = len(A)

    if len(A[0]) != n:
        raise ValueError("Matriz no cuadrada")
    
    M = [row[:] for row in A]
    det, sign = 1.0, 1
    for col in range(n):
        piv = max(range(col, n), key=lambda i: abs(M[i][col]))
        if abs(M[piv][col]) < 1e-12:
            return 0.0
        if piv != col:
            M[col], M[piv] = M[piv], M[col]
            sign *= -1
        pivv = M[col][col]
        det *= pivv
        for i in range(col + 1, n):
            f = M[i][col] / pivv
            for j in range(col, n):
                M[i][j] -= f * M[col][j]
    return det * sign