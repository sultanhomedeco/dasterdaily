from pymongo import MongoClient
import pprint

client = MongoClient("mongodb://localhost:27017/")
db = client["daster_mm"]

print("--- Produk ---")
pprint.pprint(db.produk.find_one())

print("\n--- Pelanggan ---")
pprint.pprint(db.pelanggan.find_one())

print("\n--- Transaksi ---")
pprint.pprint(db.transaksi.find_one())
