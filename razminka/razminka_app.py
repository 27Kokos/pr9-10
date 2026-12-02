from flask import Flask, render_template, request, redirect, url_for, abort, flash

app = Flask(__name__)
app.secret_key = "razminka-klyuch"

# D1
SPISOK = ["Иванов", "Петров", "Сидоров"]

def poluchit(nomer):
    if nomer < 1 or nomer > len(SPISOK):
        return None
    return SPISOK[nomer - 1]

def zamenit(nomer, novaya):
    if nomer < 1 or nomer > len(SPISOK):
        return False
    SPISOK[nomer - 1] = novaya
    return True

def udalit(nomer):
    if nomer < 1 or nomer > len(SPISOK):
        return None
    return SPISOK.pop(nomer - 1)

# D2
def sohranit(imya):
    with open(imya, "w", encoding="utf-8") as f:
        for s in SPISOK:
            f.write(s + "\n")

def zagruzit(imya):
    global SPISOK
    try:
        with open(imya, "r", encoding="utf-8") as f:
            vremenno = [line.strip() for line in f if line.strip()]
        
        SPISOK.clear()
        SPISOK.extend(vremenno)
        return True
    except FileNotFoundError:
        return False

# D3
@app.route("/")
def glavnaya():
    return render_template("index.html", spisok=SPISOK)

@app.route("/izmenit/<int:nomer>", methods=["GET", "POST"])
def izmenit(nomer):
    if nomer < 1 or nomer > len(SPISOK):
        abort(404, description="Нет такого номера")
    
    if request.method == "GET":
        return render_template("izmenit.html", nomer=nomer, fio=SPISOK[nomer - 1])
    
    novaya = request.form.get("fio", "").strip()
    if novaya:
        zamenit(nomer, novaya)
        sohranit("spisok.txt")
        flash(f"Фамилия изменена на {novaya}")
    return redirect(url_for("glavnaya"))

# D4
@app.route("/udalit/<int:nomer>", methods=["GET", "POST"])
def udalit_stranica(nomer):
    if nomer < 1 or nomer > len(SPISOK):
        abort(404, description="Нет такого номера")
    
    if request.method == "GET":
        return render_template("udalit.html", nomer=nomer, fio=SPISOK[nomer - 1])
    
    ubrannaya = udalit(nomer)
    sohranit("spisok.txt")
    flash(f"Фамилия {ubrannaya} удалена")
    return redirect(url_for("glavnaya"))

if __name__ == "__main__":
    zagruzit("spisok.txt") 
    app.run(debug=True)