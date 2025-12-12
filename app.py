from flask import Flask, render_template, request, redirect, url_for, flash
from pymongo import MongoClient
from bson.objectid import ObjectId
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'supersecretkey'  # Required for flash messages

# MongoDB Connection
client = MongoClient("mongodb://localhost:27017/")
db = client["daster_mm"]

# Collections
products_collection = db["produk"]
customers_collection = db["pelanggan"]
transactions_collection = db["transaksi"]

@app.route('/')
def index():
    product_count = products_collection.count_documents({})
    customer_count = customers_collection.count_documents({})
    transaction_count = transactions_collection.count_documents({})
    return render_template('index.html', p_count=product_count, c_count=customer_count, t_count=transaction_count)

# --- PRODUCTS CRUD ---
@app.route('/produk')
def produk_list():
    products = list(products_collection.find())
    return render_template('produk_list.html', products=products)

@app.route('/produk/add', methods=['GET', 'POST'])
def produk_add():
    if request.method == 'POST':
        nama = request.form['nama']
        harga = int(request.form['harga'])
        stok = int(request.form['stok'])
        products_collection.insert_one({'nama': nama, 'harga': harga, 'stok': stok})
        flash('Produk berhasil ditambahkan!', 'success')
        return redirect(url_for('produk_list'))
    return render_template('produk_form.html', action='Add', product={})

@app.route('/produk/edit/<id>', methods=['GET', 'POST'])
def produk_edit(id):
    if request.method == 'POST':
        nama = request.form['nama']
        harga = int(request.form['harga'])
        stok = int(request.form['stok'])
        products_collection.update_one({'_id': ObjectId(id)}, {'$set': {'nama': nama, 'harga': harga, 'stok': stok}})
        flash('Produk berhasil diperbarui!', 'success')
        return redirect(url_for('produk_list'))
    product = products_collection.find_one({'_id': ObjectId(id)})
    return render_template('produk_form.html', action='Edit', product=product)

@app.route('/produk/delete/<id>')
def produk_delete(id):
    products_collection.delete_one({'_id': ObjectId(id)})
    flash('Produk berhasil dihapus!', 'danger')
    return redirect(url_for('produk_list'))

# --- CUSTOMERS CRUD ---
@app.route('/pelanggan')
def pelanggan_list():
    customers = list(customers_collection.find())
    return render_template('pelanggan_list.html', customers=customers)

@app.route('/pelanggan/add', methods=['GET', 'POST'])
def pelanggan_add():
    if request.method == 'POST':
        nama = request.form['nama']
        telepon = request.form['telepon']
        alamat = request.form['alamat']
        customers_collection.insert_one({'nama': nama, 'telepon': telepon, 'alamat': alamat})
        flash('Pelanggan berhasil ditambahkan!', 'success')
        return redirect(url_for('pelanggan_list'))
    return render_template('pelanggan_form.html', action='Add', customer={})

@app.route('/pelanggan/edit/<id>', methods=['GET', 'POST'])
def pelanggan_edit(id):
    if request.method == 'POST':
        nama = request.form['nama']
        telepon = request.form['telepon']
        alamat = request.form['alamat']
        customers_collection.update_one({'_id': ObjectId(id)}, {'$set': {'nama': nama, 'telepon': telepon, 'alamat': alamat}})
        flash('Pelanggan berhasil diperbarui!', 'success')
        return redirect(url_for('pelanggan_list'))
    customer = customers_collection.find_one({'_id': ObjectId(id)})
    return render_template('pelanggan_form.html', action='Edit', customer=customer)

@app.route('/pelanggan/delete/<id>')
def pelanggan_delete(id):
    customers_collection.delete_one({'_id': ObjectId(id)})
    flash('Pelanggan berhasil dihapus!', 'danger')
    return redirect(url_for('pelanggan_list'))

# --- TRANSACTIONS CRUD ---
@app.route('/transaksi')
def transaksi_list():
    transactions = list(transactions_collection.find())
    # Join manually or store names. For simplicity, we'll assume names are stored or looked up.
    # To keep it simple and efficient for this demo, we'll just display what's in the document.
    return render_template('transaksi_list.html', transactions=transactions)

@app.route('/transaksi/add', methods=['GET', 'POST'])
def transaksi_add():
    if request.method == 'POST':
        produk_id = request.form['produk_id']
        pelanggan_id = request.form['pelanggan_id']
        jumlah = int(request.form['jumlah'])
        tanggal = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Get Product details for price calculation
        product = products_collection.find_one({'_id': ObjectId(produk_id)})
        customer = customers_collection.find_one({'_id': ObjectId(pelanggan_id)})
        
        # Robust field access
        stok = product.get('stok') if product.get('stok') is not None else product.get('stock', 0)
        harga = product.get('harga') if product.get('harga') is not None else product.get('price', 0)
        p_nama = product.get('nama') or product.get('name') or product.get('product') or 'Unknown Product'
        c_nama = customer.get('nama') or customer.get('name') or customer.get('customer') or 'Unknown Customer'

        if product and stok >= jumlah:
            total_harga = harga * jumlah
            
            # Create Transaction
            transactions_collection.insert_one({
                'produk_nama': p_nama,
                'pelanggan_nama': c_nama,
                'jumlah': jumlah,
                'total_harga': total_harga,
                'tanggal': tanggal,
                'produk_id': ObjectId(produk_id), # Store IDs for reference
                'pelanggan_id': ObjectId(pelanggan_id)
            })
            
            # Update Stock
            # Try to update 'stok', if not modified, try 'stock'
            res = products_collection.update_one(
                {'_id': ObjectId(produk_id), 'stok': {'$exists': True}}, 
                {'$inc': {'stok': -jumlah}}
            )
            if res.modified_count == 0:
                 products_collection.update_one(
                    {'_id': ObjectId(produk_id), 'stock': {'$exists': True}}, 
                    {'$inc': {'stock': -jumlah}}
                )
            
            flash('Transaksi berhasil!', 'success')
            return redirect(url_for('transaksi_list'))
        else:
            flash(f'Stok tidak mencukupi (Tersedia: {stok}) atau produk tidak valid!', 'danger')
    
    products = list(products_collection.find())
    customers = list(customers_collection.find())
    return render_template('transaksi_form.html', products=products, customers=customers)

@app.route('/transaksi/delete/<id>')
def transaksi_delete(id):
    transactions_collection.delete_one({'_id': ObjectId(id)})
    flash('Transaksi dihapus!', 'warning')
    return redirect(url_for('transaksi_list'))

if __name__ == '__main__':
    app.run(debug=True)
