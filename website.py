from flask import Flask,render_template,request,redirect, url_for,flash
from models import db, Products
from werkzeug.utils import secure_filename
import requests
import os
app = Flask(__name__)

app.secret_key = "secret key"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mydatabase.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads/'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS






db.init_app(app)

@app.before_request
def create_tables():
    db.create_all()
    # if not Products.query.first():
    #     product1= Products(name="viết TL 027",price=123,image="ảnh 1")
    #     product2= Products(name="viết TL 039",price=124,image="ảnh 2")
    #     db.session.add(product1)
    #     db.session.add(product2)
    #     db.session.commit()




@app.route('/')
@app.route('/page/<int:page>')
def hello_world(page=1):
    per_page = 10
    url= []
    products = Products.query.paginate(page=page, per_page=per_page)
    for product in products:
        product.image= product.image.replace("static","")
    return render_template("index.html",products=products)







@app.route('/sp')
def sp():
    products= Products.query.all()
    return  render_template("sp.html",products=products)





@app.route('/add_sp')
def add_index():
    return render_template("add_sp.html")


@app.route('/add_sp', methods= ['POST'])
def add_sp():
    if 'file' not in request.files:
        flash('No file part')
        return redirect(request.url)
    file = request.files['file']
    if file.filename == '':
        flash('No image selected for uploading')
        return redirect(request.url)
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        flash('Image successfully uploaded and displayed below')
        img_file = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        name = request.form['name']
        price = request.form['price']
        new_product = Products(name=name, price=price,image=img_file)
        db.session.add(new_product)
        db.session.commit()
        return redirect(url_for('hello_world'))
    else:
        flash('Allowed image types are - png, jpg, jpeg, gif')
        return redirect(request.url)


@app.route('/delete/<int:id>', methods=['GET', 'POST'])
def delete_sp(id):
    product = Products.query.get_or_404(id)
    filepath = product.image
    if request.method == 'POST':
        if os.path.exists(filepath):
            os.remove(filepath)
        db.session.delete(product)
        db.session.commit()
        flash('Product has been deleted successfully', 'success')
        return redirect(url_for('hello_world'))
    return render_template('delete.html', product=product,filepath=filepath.replace("static",""))


@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_sp(id):
    product = Products.query.get_or_404(id)
    url_image = product.image
    url_image = url_image.replace("static","")
    img_file = product.image
    if request.method == 'POST':
        file = request.files['file']
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            if os.path.exists(product.image):
                os.remove(product.image)
            img_file = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        product.image= img_file
        product.name = request.form['name']
        product.price = request.form['price']
        db.session.commit()
        return redirect(url_for('hello_world'))
    return render_template('edit.html', product=product,url_image=url_image)





    
@app.route('/about')
def about():
    return  render_template("about.html")

if __name__ == '__main__':

    # run() method of Flask class runs the application 
    # on the local development server.
    app.run()