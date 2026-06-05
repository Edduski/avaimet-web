from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)


def get_db_connection():
    conn = sqlite3.connect('avaimet.db')
    conn.row_factory = sqlite3.Row
    return conn


# =========================
# TIETOKANTA
# =========================

conn = get_db_connection()

conn.execute('''
CREATE TABLE IF NOT EXISTS tapahtumat (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nimi TEXT NOT NULL,
    paiva TEXT NOT NULL,
    aika TEXT NOT NULL,
    tyyppi TEXT NOT NULL,
    taso TEXT
)
''')

conn.execute('''
CREATE TABLE IF NOT EXISTS avaimet (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tapahtuma_id INTEGER,
    avain_nimi TEXT NOT NULL,
    hakija TEXT,
    puhelin TEXT,
    status TEXT DEFAULT 'VAPAA',
    FOREIGN KEY (tapahtuma_id) REFERENCES tapahtumat(id)
)
''')

conn.commit()
conn.close()


# =========================
# ETUSIVU
# =========================

@app.route('/')
def index():

    conn = get_db_connection()

    tapahtumat = conn.execute(
        'SELECT * FROM tapahtumat ORDER BY paiva, aika'
    ).fetchall()

    avaimet = conn.execute('''
        SELECT avaimet.id,
               avaimet.avain_nimi,
               avaimet.hakija,
               avaimet.puhelin,
               avaimet.status,
               tapahtumat.nimi,
               tapahtumat.paiva,
               tapahtumat.aika,
               tapahtumat.taso,
               tapahtumat.tyyppi
        FROM avaimet
        JOIN tapahtumat
        ON avaimet.tapahtuma_id = tapahtumat.id
        ORDER BY tapahtumat.paiva, tapahtumat.aika
    ''').fetchall()

    conn.close()

    return render_template(
        'index.html',
        tapahtumat=tapahtumat,
        avaimet=avaimet
    )


# =========================
# LISÄÄ TAPAHTUMA
# =========================

@app.route('/lisaa_tapahtuma', methods=['POST'])
def lisaa_tapahtuma():

    nimi = request.form['nimi']
    paiva = request.form['paiva']
    aika = request.form['aika']
    tyyppi = request.form['tyyppi']
    taso = request.form['taso']

    conn = get_db_connection()

    conn.execute(
        '''
        INSERT INTO tapahtumat
        (nimi, paiva, aika, tyyppi, taso)
        VALUES (?, ?, ?, ?, ?)
        ''',
        (nimi, paiva, aika, tyyppi, taso)
    )

    conn.commit()
    conn.close()

    return redirect('/')


# =========================
# POISTA TAPAHTUMA
# =========================

@app.route('/poista_tapahtuma/<int:id>', methods=['POST'])
def poista_tapahtuma(id):

    conn = get_db_connection()

    conn.execute(
        'DELETE FROM avaimet WHERE tapahtuma_id=?',
        (id,)
    )

    conn.execute(
        'DELETE FROM tapahtumat WHERE id=?',
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/')


# =========================
# LISÄÄ AVAIN
# =========================

@app.route('/lisaa_avain', methods=['POST'])
def lisaa_avain():

    tapahtuma_id = request.form['tapahtuma_id']
    avain_nimi = request.form['avain_nimi']

    conn = get_db_connection()

    conn.execute(
        '''
        INSERT INTO avaimet
        (tapahtuma_id, avain_nimi)
        VALUES (?, ?)
        ''',
        (tapahtuma_id, avain_nimi)
    )

    conn.commit()
    conn.close()

    return redirect('/')


# =========================
# HAE AVAIN
# =========================

@app.route('/hae_avain/<int:id>', methods=['POST'])
def hae_avain(id):

    hakija = request.form['hakija']
    puhelin = request.form['puhelin']

    conn = get_db_connection()

    avain = conn.execute(
        'SELECT status FROM avaimet WHERE id=?',
        (id,)
    ).fetchone()

    # Estä kaksoislainaus
    if avain['status'] == 'ULKONA':
        conn.close()
        return redirect('/')

    conn.execute(
        '''
        UPDATE avaimet
        SET hakija=?, puhelin=?, status="ULKONA"
        WHERE id=?
        ''',
        (hakija, puhelin, id)
    )

    conn.commit()
    conn.close()

    return redirect('/')


# =========================
# PALAUTA AVAIN
# =========================

@app.route('/palauta_avain/<int:id>', methods=['POST'])
def palauta_avain(id):

    conn = get_db_connection()

    conn.execute(
        '''
        UPDATE avaimet
        SET status="PALAUTETTU"
        WHERE id=?
        ''',
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/')


if __name__ == "__main__":
    app.run()