import os
from flask import Flask, redirect, render_template, url_for, request
from PIL import Image 
import torchvision.transforms.functional as TF
import CNN
import numpy as np
import torch
import pandas as pd
import csv
import werkzeug



disease_info = pd.read_csv('disease_info.csv' , encoding='cp1252')
supplement_info = pd.read_csv('supplement_info.csv',encoding='cp1252')

model = CNN.CNN(39)    
model.load_state_dict(torch.load("plant_disease_model_1_latest.pt"))
model.eval()

def prediction(image_path):
    image = Image.open(image_path)
    image = image.resize((224, 224))
    input_data = TF.to_tensor(image)
    input_data = input_data.view((-1, 3, 224, 224))
    output = model(input_data)
    output = output.detach().numpy()
    index = np.argmax(output)
    return index


app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def first():
	return render_template('first.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
	error = None
	if request.method == 'POST':
		if request.form['submit_button'] == '       Login        ':
			with open('database.csv', 'r') as f:
				data = csv.reader(f)
				data = list(data)
			f.close()

			username = []
			password = []
			for row in data:
				username.append(row[3])
				password.append(row[4])

			x = request.form['username']
			y = request.form['password']

			if ((x not in username) or (y not in password)):
				error = 'Invalid Credentials. Please try again.'
			elif (x in username):
				i = username.index(x)
				if (data[i][4] == y):
					return redirect(url_for('home'))
				else:
					error = 'Invalid Credentials. Please try again.'

		if request.form['submit_button'] == '        Register        ':
			return redirect(url_for('registration'))

	return render_template('login.html', error=error)

@app.route('/registration', methods=['GET', 'POST'])
def registration():
	msg = None
	if request.method == 'POST':
		if request.form['submit_button'] == 'Register':
			name = request.form['Name']
			dob = request.form['dob']
			mbl = request.form['mbl']
			username = request.form['Uname']
			password = request.form['Psd']

			if(name != '' and dob != '' and mbl != '' and username != '' and password != ''):
				with open('database.csv', 'a') as f:
					wr = csv.writer(f, dialect='excel', delimiter = ',', lineterminator = "\n")
					wr.writerow([name, dob, mbl, username, password])
				f.close()
				msg = "Registration successful."
				return render_template('input.html', msg = msg)

	return render_template('input.html', msg = msg)


@app.route('/home' , methods=['GET', 'POST'])
def home():
    return render_template('home.html')

@app.route('/contact')
def contact():
    return render_template('contact-us.html')

@app.route('/index')
def ai_engine_page():
    return render_template('index.html')

@app.route('/mobile-device')
def mobile_device_detected_page():
    return render_template('mobile-device.html')

@app.route('/submit', methods=['GET', 'POST'])
def submit():
    if request.method == 'POST':
        image = request.files['image']
        filename = image.filename
        file_path = os.path.join('static/uploads', filename)
        image.save(file_path)
        print(file_path)
        pred = prediction(file_path)
        title = disease_info['disease_name'][pred]
        description =disease_info['description'][pred]
        prevent = disease_info['Possible Steps'][pred]
        image_url = disease_info['image_url'][pred]
        supplement_name = supplement_info['supplement name'][pred]
        supplement_image_url = supplement_info['supplement image'][pred]
        supplement_buy_link = supplement_info['buy link'][pred]
        return render_template('submit.html' , title = title , desc = description , prevent = prevent , 
                               image_url = image_url , pred = pred ,sname = supplement_name , simage = supplement_image_url , buy_link = supplement_buy_link)

@app.route('/market', methods=['GET', 'POST'])
def market():
    return render_template('market.html', supplement_image = list(supplement_info['supplement image']),
                           supplement_name = list(supplement_info['supplement name']), disease = list(disease_info['disease_name']), buy = list(supplement_info['buy link']))

if __name__ == '__main__':
    app.run(debug=True)
