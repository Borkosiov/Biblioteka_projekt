import sqlite3
import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta


def inicjalizuj_baze():
    conn = sqlite3.connect("biblioteka.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ksiazki (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tytul TEXT NOT NULL,
            autor TEXT NOT NULL,
            zarezerwowana INTEGER DEFAULT 0,
            termin TEXT
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM ksiazki")

    if cursor.fetchone()[0] == 0:

        przykladowe_ksiazki = [
            ("Wiedźmin", "Andrzej Sapkowski"),
            ("Lalka", "Bolesław Prus"),
            ("Pan Tadeusz", "Adam Mickiewicz"),
            ("Hobbit", "J.R.R. Tolkien"),
            ("1984", "George Orwell"),
            ("Zbrodnia i kara", "Fiodor Dostojewski"),
            ("Mały Książę", "Antoine de Saint-Exupéry"),
            ("Dziady", "Adam Mickiewicz"),
            ("Harry Potter", "J.K. Rowling"),
            ("Metro 2033", "Dmitry Glukhovsky"),
            ("Inferno", "Dan Brown"),
            ("Kod Leonarda da Vinci", "Dan Brown"),
            ("Ojciec chrzestny", "Mario Puzo"),
            ("Folwark zwierzęcy", "George Orwell"),
            ("Solaris", "Stanisław Lem"),
            ("Cyberiada", "Stanisław Lem"),
            ("Potop", "Henryk Sienkiewicz"),
            ("Quo Vadis", "Henryk Sienkiewicz"),
            ("Krzyżacy", "Henryk Sienkiewicz"),
            ("Igrzyska śmierci", "Suzanne Collins"),
            ("Kosogłos", "Suzanne Collins"),
            ("W pustyni i w puszczy", "Henryk Sienkiewicz"),
            ("Mistrz i Małgorzata", "Michaił Bułhakow"),
            ("Hamlet", "William Shakespeare"),
            ("Makbet", "William Shakespeare"),
            ("Romeo i Julia", "William Shakespeare"),
            ("It", "Stephen King"),
            ("Lśnienie", "Stephen King"),
            ("Carrie", "Stephen King")
        ]

        cursor.executemany("""
            INSERT INTO ksiazki (tytul, autor)
            VALUES (?, ?)
        """, przykladowe_ksiazki)

    conn.commit()
    conn.close()


def wyswietl_wszystkie():

    for item in tree.get_children():
        tree.delete(item)

    conn = sqlite3.connect("biblioteka.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, tytul, autor, zarezerwowana, termin
        FROM ksiazki
    """)

    wyniki = cursor.fetchall()
    conn.close()

    for id_ksiazki, tytul, autor, zarezerwowana, termin in wyniki:

        status = "Zarezerwowana" if zarezerwowana else "Dostępna"

        tree.insert(
            "",
            tk.END,
            values=(id_ksiazki, tytul, autor, status, termin)
        )



def szukaj_ksiazki():

    for item in tree.get_children():
        tree.delete(item)

    fraza = entry_szukaj.get().strip()

    conn = sqlite3.connect("biblioteka.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, tytul, autor, zarezerwowana, termin
        FROM ksiazki
        WHERE tytul LIKE ? OR autor LIKE ?
    """, (f"%{fraza}%", f"%{fraza}%"))

    wyniki = cursor.fetchall()
    conn.close()

    for id_ksiazki, tytul, autor, zarezerwowana, termin in wyniki:

        status = "Zarezerwowana" if zarezerwowana else "Dostępna"

        tree.insert(
            "",
            tk.END,
            values=(id_ksiazki, tytul, autor, status, termin)
        )

def oddaj_ksiazke():

    zaznaczenie = tree.selection()

    if zaznaczenie:

        dane = tree.item(zaznaczenie[0])

        id_ksiazki = dane["values"][0]

        conn = sqlite3.connect("biblioteka.db")
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE ksiazki
            SET zarezerwowana = 0,
                termin = NULL
            WHERE id = ?
        """, (id_ksiazki,))

        conn.commit()
        conn.close()

        wyswietl_wszystkie()

def rezerwuj_ksiazke():

    zaznaczenie = tree.selection()

    if zaznaczenie:

        dane = tree.item(zaznaczenie[0])

        id_ksiazki = dane["values"][0]

        data_oddania = (
            datetime.today() + timedelta(days=90)
        ).strftime("%Y-%m-%d")

        conn = sqlite3.connect("biblioteka.db")
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE ksiazki
            SET zarezerwowana = 1,
                termin = ?
            WHERE id = ?
        """, (data_oddania, id_ksiazki))

        conn.commit()
        conn.close()

        wyswietl_wszystkie()


inicjalizuj_baze()

root = tk.Tk()
root.title("Biblioteka")
root.geometry("1000x600")

##entry_szukaj = tk.Entry(root, width=40)
#entry_szukaj.pack(pady=10)
##
##tk.Button(
  ##  root,
    ##text="Szukaj",
    ##command=szukaj_ksiazki
##).pack(pady=5)

entry_szukaj = tk.Entry(root, width=40)
entry_szukaj.pack(pady=10)

entry_szukaj.bind("<KeyRelease>", lambda event: szukaj_ksiazki())

tk.Button(
    root,
    text="Rezerwuj książkę",
    command=rezerwuj_ksiazke
).pack(pady=5)

tk.Button(
    root,
    text="Oddaj książkę",
    command=oddaj_ksiazke
).pack(pady=5)

kolumny = ("ID", "Tytuł", "Autor", "Status", "Data oddania")

tree = ttk.Treeview(
    root,
    columns=kolumny,
    show="headings",
    height=25
)

for kolumna in kolumny:
    tree.heading(kolumna, text=kolumna)
    tree.column(kolumna, width=180)

tree.pack(fill="both", expand=True, pady=10)

wyswietl_wszystkie()

root.mainloop()