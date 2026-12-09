from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

A = 7  # digit terakhir NIM-mu (kalau 0, isi 5)

app = FastAPI()

# --- Bagian 1 & 4: CORS untuk Next.js ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Data sementara di list Python (P12 pindah ke PostgreSQL) ---
matkul_db = [
    {"kode": "IF3110", "nama": "Pemrograman Web", "sks": 3},
    {"kode": "IF3133", "nama": "Sistem Informasi", "sks": 3},
    {"kode": "IF2121", "nama": "Basis Data", "sks": 4},
]


# --- Bagian 3: model data ---
class MatkulIn(BaseModel):
    kode: str = Field(min_length=3, max_length=10)
    nama: str = Field(min_length=3, max_length=100)
    sks: int = Field(ge=1, le=6)


class MatkulOut(BaseModel):
    kode: str
    nama: str
    sks: int


def cari_index(kode: str) -> int:
    """Kembalikan posisi matkul di list, atau -1 kalau tidak ada."""
    for i, m in enumerate(matkul_db):
        if m["kode"] == kode:
            return i
    return -1


# --- Bagian 1: beranda ---
@app.get("/")
def beranda():
    return {"pesan": "API Mata Kuliah berjalan"}


# --- Bagian 2 soal 4 ---
@app.get("/halo/{nama}")
def halo(nama: str):
    return {"pesan": f"Halo, {nama}!"}


# --- Bagian 2 soal 1: daftar + query sks opsional + batas bawaan 5 + A ---
@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(sks: int | None = None, limit: int = 5 + A):
    hasil = matkul_db
    if sks is not None:
        hasil = [m for m in hasil if m["sks"] == sks]
    return hasil[:limit]


# --- Bagian 2 soal 2: detail, 404 bila tidak ada ---
@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str):
    i = cari_index(kode)
    if i == -1:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
    return matkul_db[i]


# --- Bagian 3 soal 2: tambah, 201; kode ganda 409 ---
@app.post("/matkul", response_model=MatkulOut, status_code=201)
def tambah_matkul(data: MatkulIn):
    if cari_index(data.kode) != -1:
        raise HTTPException(status_code=409, detail="Kode sudah ada")
    matkul_db.append(data.model_dump())
    return data


# --- Bagian 3 soal 4: ubah, 404 bila tidak ada ---
@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, data: MatkulIn):
    i = cari_index(kode)
    if i == -1:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
    matkul_db[i] = data.model_dump()
    return data


# --- Bagian 4 soal 1: hapus, 204; 404 bila tidak ada ---
@app.delete("/matkul/{kode}", status_code=204)
def hapus_matkul(kode: str):
    i = cari_index(kode)
    if i == -1:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
    matkul_db.pop(i)