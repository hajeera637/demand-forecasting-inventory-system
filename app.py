from flask import Flask, render_template, request, redirect
import sqlite3
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

app = Flask(__name__)

# ---------------- DATABASE ---------------- #

conn = sqlite3.connect('sales.db', check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS sales(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product TEXT,
    bill REAL,
    tip REAL,
    day TEXT
)
""")

conn.commit()

# ---------------- SAMPLE DATA ---------------- #

cursor.execute("SELECT COUNT(*) FROM sales")
count = cursor.fetchone()[0]

if count == 0:

    sample_data = [

        ('Apple AirPods Pro',25000,500,'2026-05-01'),
        ('Samsung Galaxy Buds',93000,1200,'2026-05-02'),
        ('Sony Headphones',30000,600,'2026-05-03'),
        ('Dell XPS Laptop',130000,2500,'2026-05-04'),
        ('Apple Watch Ultra',45000,900,'2026-05-05'),
        ('GoPro Hero 12',50000,1000,'2026-05-06'),
        ('Logitech MX Master',10000,200,'2026-05-07'),
        ('JBL PartyBox',34000,700,'2026-05-08'),
        ('Ultra HD Monitor',56000,1200,'2026-05-09'),
        ('4K Webcam',12000,300,'2026-05-10')

    ]

    cursor.executemany(
        "INSERT INTO sales(product,bill,tip,day) VALUES(?,?,?,?)",
        sample_data
    )

    conn.commit()

# ---------------- LOGIN ---------------- #

@app.route('/')
def login():

    return render_template('login.html')

# ---------------- DASHBOARD ---------------- #

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():

    # ADD DATA

    if request.method == 'POST':

        product = request.form['product']
        bill = float(request.form['bill'])
        tip = float(request.form['tip'])
        day = request.form['day']

        cursor.execute(
            "INSERT INTO sales(product,bill,tip,day) VALUES(?,?,?,?)",
            (product, bill, tip, day)
        )

        conn.commit()

        return redirect('/dashboard')

    # FILTER

    filter_day = request.args.get('filter_day')

    if filter_day:

        cursor.execute(
            "SELECT * FROM sales WHERE day LIKE ?",
            ('%' + filter_day + '%',)
        )

    else:

        cursor.execute("SELECT * FROM sales")

    data = cursor.fetchall()

    # ANALYSIS

    total_sales = 0

    for row in data:
        total_sales += float(row[2])

    if len(data) > 0:
        average_sales = total_sales / len(data)
    else:
        average_sales = 0

    predicted_sales = average_sales * 1.2

    total_products = len(data)

    # PRODUCT ANALYSIS

    product_totals = {}

    for row in data:

        product = row[1]
        bill = float(row[2])

        if product in product_totals:
            product_totals[product] += bill
        else:
            product_totals[product] = bill

    if len(product_totals) > 0:

        top_product = max(
            product_totals,
            key=product_totals.get
        )

        lowest_product = min(
            product_totals,
            key=product_totals.get
        )

    else:

        top_product = "No Data"
        lowest_product = "No Data"

    # RECOMMENDATION

    if predicted_sales > 50000:
        recommendation = "Increase Stock"
    else:
        recommendation = "Maintain Stock"

    # RECENT PRODUCT

    if len(data) > 0:
        latest_product = data[-1][1]
    else:
        latest_product = "No Data"

    # CHARTS

    products = []
    bills = []

    for row in data:

        products.append(row[1][:10])
        bills.append(float(row[2]))

    # BAR CHART

    plt.figure(figsize=(10,5))

    plt.bar(products, bills)

    plt.xticks(rotation=10)

    plt.tight_layout()

    plt.savefig('static/graph.png')

    plt.close()

    # PIE CHART

    plt.figure(figsize=(6,6))

    plt.pie(
        bills,
        labels=products,
        autopct='%1.1f%%'
    )

    plt.tight_layout()

    plt.savefig('static/pie.png')

    plt.close()

    # RETURN

    return render_template(

        'dashboard.html',

        data=data,

        total_sales=round(total_sales,2),

        average_sales=round(average_sales,2),

        predicted_sales=round(predicted_sales,2),

        total_products=total_products,

        recommendation=recommendation,

        latest_product=latest_product,

        top_product=top_product,

        lowest_product=lowest_product

    )

# ---------------- RUN ---------------- #

if __name__ == "__main__":
  app.run(host="127.0.0.1", port=5000, debug=False)