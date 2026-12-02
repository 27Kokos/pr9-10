from flask import Flask, jsonify, request, render_template

app = Flask(__name__)
app.json.ensure_ascii = False
# F1: 
@app.route("/")
def glavnaya():
    return "Привет! Это разминка по Flask."

# F2: 
@app.route("/privet/<imya>")
def privet(imya):
    return f"Здравствуйте, {imya}!"

@app.route("/kvadrat/<int:chislo>")
def kvadrat(chislo):
    return f"Число: {chislo}, квадрат: {chislo * chislo}"

# F3:
SPISOK = ["Уточкин", "ЛАсточкин", "Газявочкин"]

@app.route("/spisok")
def spisok():
    return jsonify(SPISOK)

@app.route("/spisok/dlina")
def spisok_dlina():
    return jsonify({"dlina": len(SPISOK)})

# F4:
@app.route("/spisok/<int:nomer>")
def spisok_odin(nomer):
    if nomer < 1 or nomer > len(SPISOK):
        return jsonify({"oshibka": "нет такого номера"}), 404
    return jsonify({"nomer": nomer, "fio": SPISOK[nomer - 1]})

# F5: 
@app.route("/dobavit", methods=["POST"])
def dobavit():
    data = request.get_json()
    if not data or "fio" not in data:
        return jsonify({"oshibka": "нет поля fio"}), 400
    SPISOK.append(data["fio"])
    return jsonify({"status": "добавлено", "fio": data["fio"]}), 201

# F6: 
@app.route("/stranica")
def stranica():
    return render_template("spisok.html", spisok=SPISOK)


if __name__ == "__main__":
    app.run(debug=True)