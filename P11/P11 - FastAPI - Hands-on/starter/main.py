from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

A = 7

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

matkul_db = [
    {"kode": "IF3110", "nama": "Pemrograman Web", "sks": 3},
    {"kode": "IF3133", "nama": "Sistem Informasi", "sks": 3},
    {"kode": "IF2121", "nama": "Basis Data", "sks": 4},
]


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


@app.get("/")
def beranda():
    return {"pesan": "API Mata Kuliah berjalan"}


@app.get("/halo/{nama}")
def halo(nama: str):
    return {"pesan": f"Halo, {nama}!"}


@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(sks: int | None = None, limit: int = 5 + A):
    hasil = matkul_db
    if sks is not None:
        hasil = [m for m in hasil if m["sks"] == sks]
    return hasil[:limit]


@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str):
    i = cari_index(kode)
    if i == -1:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
    return matkul_db[i]


@app.post("/matkul", response_model=MatkulOut, status_code=201)
def tambah_matkul(data: MatkulIn):
    if cari_index(data.kode) != -1:
        raise HTTPException(status_code=409, detail="Kode sudah ada")
    matkul_db.append(data.model_dump())
    return data


@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, data: MatkulIn):
    i = cari_index(kode)
    if i == -1:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
    matkul_db[i] = data.model_dump()
    return data


@app.delete("/matkul/{kode}", status_code=204)
def hapus_matkul(kode: str):
    i = cari_index(kode)
    if i == -1:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
    matkul_db.pop(i)