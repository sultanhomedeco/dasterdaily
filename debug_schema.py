from pymongo import MongoClient
import json
from bson import ObjectId

def json_default(value):
    if isinstance(value, ObjectId):
        return str(value)
    return str(value)

client = MongoClient("mongodb://localhost:27017/")
db = client["daster_mm"]

print("--- PRODUCT SAMPLE ---")
p = db.produk.find_one()
print(json.dumps(p, default=json_default, indent=2) if p else "No products")

print("\n--- CUSTOMER SAMPLE ---")
c = db.pelanggan.find_one()
print(json.dumps(c, default=json_default, indent=2) if c else "No customers")

print("\n--- TRANSACTION SAMPLE ---")
t = db.transaksi.find_one()
print(json.dumps(t, default=json_default, indent=2) if t else "No transactions")
