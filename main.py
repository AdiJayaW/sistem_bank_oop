import time
import random
from datetime import datetime
import json # Tambahkan ini untuk mengelola file JSON
import os   # Tambahkan ini untuk mengecek apakah file ada

# ===============================
# CLASS NASABAH (Entitas Data)
# ===============================

class nasabah():
    def __init__(self, nama, nik, alamat, nama_ibu, saldo_awal, norek):
        self.__nama = nama
        self.__nik = nik
        self.__alamat = alamat
        self.__nama_ibu = nama_ibu
        self.__saldo = saldo_awal
        self.__norek = norek
        self.__riwayat_transaksi = []

        self.catat_transaksi("Setoran Awal", 0, saldo_awal)

    def to_dict(self):
        return {
        "nama" : self.__nama,
        "nik" : self.__nik,
        "alamat" : self.__alamat,
        "nama_ibu" : self.__nama_ibu,
        "saldo" : self.__saldo,
        "norek" : self.__norek,
        "riwayat" : self.__riwayat_transaksi
        }


    @property
    def nama(self) : return self.__nama

    @property
    def alamat(self) : return self.__alamat

    @property
    def saldo(self) : return self.__saldo

    @property
    def norek(self) : return self.__norek

    @saldo.setter
    def saldo(self, jumlah_baru):
        self.__saldo = jumlah_baru

    def catat_transaksi(self, keterangan, debet, kredit):
        waktu = datetime.now().strftime ("%Y-%m-%d %H:%M:%S")
        self.__riwayat_transaksi.append({
            "waktu" : waktu,
            "keterangan" : keterangan,
            "debet" : debet,
            "kredit" : kredit,
            "saldo_akhir" : self.__saldo #Tambahan Agar rapi saat dicetak
        })

    def get_riwayat(self):
        return self.__riwayat_transaksi

# ======================================
# CLASS BANK (SISTEM & PANGKALAN DATA)
# ======================================

class bank:
    def __init__(self):
        #siapkan wadah kosong
        self.__data_nasabah = {}
        self.file_database = "users.json" #tentukan nama filenya
        self.load_data() #buka file jsonnya

    def load_data(self):
        #cek dulu apa filenya jsonnya sudah pernah dibuat
        if os.path.exists(self.file_database):
            with open (self.file_database, "r") as file:
                data_impor = json.load(file)

                #Bangkitkan kembali dictionary menjadi objek Nasabah
                for norek, data in data_impor.items():
                    #Buat wujud nasabah baru berdasarkan data JSON
                    nasabah_data = nasabah(
                        data["nama"], data["nik"], data["alamat"], data["nama_ibu"], data["saldo"], data["norek"]
                    )
                # Timpa riwayat transaksinya dengan yang dari JSON
                nasabah_data._nasabah__riwayat_transaksi = data["riwayat"]

                # Masukkan kembali ke memori bank
                self.__data_nasabah[norek] = nasabah_data

    def save_data(self):
        data_ekspor = {}
        # 2. Loop semua nasabah, ubah objeknya jadi dictionary
        for norek, objek_nasabah in self.__data_nasabah.items():
            data_ekspor[norek] = objek_nasabah.to_dict()

        # 3. Tulis ke file JSON
        with open(self.file_database, "w") as file:
            json.dump(data_ekspor, file, indent=4) #indent 4 agar rapih dibuka di teks editor



    def generate_norek(self):
        while True:
            norek = str(random.randint(100,999))
            if norek not in self.__data_nasabah:
                return norek
            
    def tambah_nasabah_baru(self, nama, nik, alamat, nama_ibu, saldo_awal):
        norek = self.generate_norek()
        nasabah_baru = nasabah(nama, nik, alamat, nama_ibu, saldo_awal, norek)
        self.__data_nasabah[norek] = nasabah_baru
        return norek
    def cari_nasabah(self, norek):
        if norek in self.__data_nasabah:
            return self.__data_nasabah[norek]
        return None

# ==========================================
# 3. CLASS APLIKASI (Antarmuka / UI)
# ==========================================

class AplikasiBank():
    def __init__(self):
        self.mesin_bank = bank()

    # --- PANEL ADMIN --- 
    def menu_admin(self):
        #SIMULASI LOGIN ADMIN SEDERHANA
        pin = input("Masukkan PIN Admin : ")
        if pin != "1234":
            print("PIN SALAH, AKSES DITOLAH")
            return
        

        while True:
            print("\n" + "="*30)
            print("👑 DASHBOARD ADMIN BANK")
            print("="*30)
            print("1. Tambah Rekening Nasabah")
            print("2. Logout (Kembali ke Menu Utama)")
            pilihan = input("Pilih menu (1-2): ")

            if pilihan == '1':
                print("\n--- Form Tambah Nasabah ---")
                nama = input("Masukkan Nama : ")
                nik = int(input("Masukkan NIK : "))
                alamat = input("Masukkan Alamat : ")
                nama_ibu = input("Masukkan Nama Ibu Kandung : ")
                saldo_awal = float(input("Masukkan Saldo Awal : "))

                norek_baru = self.mesin_bank.tambah_nasabah_baru(nama, nik, alamat, nama_ibu, saldo_awal)
                self.mesin_bank.save_data()
                print(f"\n✅ SUKSES! Nasabah a/n {nama} terdaftar dengan NOREK: {norek_baru}")
                time.sleep(1)
            
            elif pilihan == '2':
                print("Keluar dari Panel Admin...")
                time.sleep(1)
                break
            else:
                print("Pilihan tidak valid")
                time.sleep(2)

    # --- PANEL NASABAH ---
    def menu_nasabah(self):
        print("\n" + "="*30)
        print("👤 LOGIN NASABAH")
        print("="*30)
        norek_input = input("Masukkan Nomor Rekening Anda: ")
        
        # Cek Apakah Nasabah ada di database bank
        akun = self.mesin_bank.cari_nasabah(norek_input)

        if akun is None:
            print("❌ Rekening tidak ditemukan. Silakan hubungi Admin.")
            return
        
        while True:
            print("\n" + "="*40)
            print(f"💳 DASHBOARD USER | Hai, {akun.nama}!")
            print(f"💰 Saldo Anda: Rp {akun.saldo:,.2f}")
            print("="*40)
            print("1. Setor Tunai")
            print("2. Tarik Tunai")
            print("3. Info Rekening (Riwayat)")
            print("4. Logout (Cabut Kartu)")
            pilihan = input("Pilih menu (1-4): ")

            if pilihan == '1':
                jumlah = float(input("Masukkan nominal uang yang disetor: "))
                if jumlah > 0:
                    akun.saldo += jumlah
                    akun.catat_transaksi("Setor Tunai", 0, jumlah)
                    self.mesin_bank.save_data()
                    print(f"✅ Setoran berhasil! Saldo sekarang: Rp{akun.saldo:,.2f}")
                    time.sleep(1)
                else:
                    print("Nominal harus lebih dari 0")
                    time.sleep(1)

            elif pilihan == '2':
                while True:
                    jumlah = float(input("Masukkan nominal yang ditarik: "))
                    if jumlah > akun.saldo:
                        print("❌ Saldo tidak mencukupi! Silakan ulangi.")
                        time.sleep(1)
                    elif jumlah <= 0:
                        print("Nominal tidak valid")
                        time.sleep(1)
                        break
                    else:
                        akun.saldo -= jumlah
                        akun.catat_transaksi("Tarik Tunai", jumlah, 0)
                        self.mesin_bank.save_data()
                        print(f"✅ Penarikan berhasil! Saldo sekarang: Rp {akun.saldo:,.2f}")
                        time.sleep(1)
                        break

            elif pilihan == '3':
                print("\n" + "="*80)
                print(f"NAMA   : {akun.nama}")
                print(f"NOREK  : {akun.norek}")
                print(f"ALAMAT : {akun.alamat}")
                print("="*80)
                print(f"{'No':<4} | {'Waktu':<20} | {'Keterangan':<20} | {'Debet':<10} | {'Kredit':<10}")
                print("-" * 80)

                riwayat = akun.get_riwayat()
                for i, trx in enumerate(riwayat, 1):
                    print(f"{i:<4} | {trx['waktu']:<20} | {trx['keterangan']:<20} | {trx['debet']:<10} | {trx['kredit']:<10}")
            
            elif pilihan == '4':
                print("Keluar dari sistem nasabah....")
                break
            else:
                print("Pilihan tidak valid")

    def jalankan(self):
        while True:
            print("\n" + "★"*30)
            print("🏦 SELAMAT DATANG DI BANK APP")
            print("★"*30)
            print("Silakan pilih portal masuk:")
            print("1. Masuk sebagai ADMIN")
            print("2. Masuk sebagai NASABAH")
            print("3. Matikan Aplikasi")

            portal = input("Pilihan (1-3): ")

            if portal == '1':
                self.menu_admin()
            elif portal == '2':
                self.menu_nasabah()
            elif portal == '3':
                print("Sistem Bank dimatikan. Terima kasih.")
                break
            else:
                print("Pilihan tidak valid.")


# ===========================
# EKSEKUSI PROGRAM NYA ANJENG
# ===========================

if __name__ == "__main__":
    app = AplikasiBank()
    app.jalankan()