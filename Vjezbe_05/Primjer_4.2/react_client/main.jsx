import React, { useCallback, useEffect, useId, useState } from "react";
import { createRoot } from "react-dom/client";
import { MonitorCloud, RefreshCw } from "lucide-react";
import { toast } from "sonner";
import { Toaster } from "@/components/ui/sonner";
import "./style.css";

const eur = new Intl.NumberFormat("hr-HR", {
  style: "currency",
  currency: "EUR",
});
const servisi = [
  { naziv: "Katalog", port: 8180, ruta: "/proizvodi" },
  { naziv: "Naručivanje", port: 8181, ruta: "/narudzbe" },
  { naziv: "Plaćanje", port: 8182, ruta: "/placanja" },
];

const fotografije = {
  7: "/tipkovnica.webp",
  8: "/mis.webp",
  9: "/monitor.webp",
  10: "/laptop.webp",
};

function Kartica({ proizvod, zauzeto, naruci }) {
  const [kolicina, postaviKolicinu] = useState(1);
  const slika = fotografije[proizvod.id];
  const qtyId = "qty-" + proizvod.id;
  return (
    <article className="product">
      {slika && <img className="photo" src={slika} alt={proizvod.naziv} />}
      <div className="details">
        <small>Katalog / Proizvod #{proizvod.id}</small>
        <h2>{proizvod.naziv}</h2>
        <p className="price">{eur.format(proizvod.cijena_eur)}</p>
        <label htmlFor={qtyId}>Količina</label>
        <div className="stepper">
          <button
            aria-label="Smanji količinu"
            disabled={kolicina <= 1 || zauzeto}
            onClick={() => postaviKolicinu(kolicina - 1)}
          >
            −
          </button>
          <output id={qtyId}>{kolicina}</output>
          <button
            aria-label="Povećaj količinu"
            disabled={kolicina >= 1000 || zauzeto}
            onClick={() => postaviKolicinu(kolicina + 1)}
          >
            +
          </button>
        </div>
        <div className="total">
          <span>Ukupno</span>
          <strong>{eur.format(kolicina * proizvod.cijena_eur)}</strong>
        </div>
        <button
          className="buy"
          disabled={zauzeto}
          onClick={() => naruci(proizvod.id, kolicina)}
        >
          Naruči <span aria-hidden="true">→</span>
        </button>
      </div>
    </article>
  );
}

function JsonTijelo({ vrijednost }) {
  const id = useId();
  const [otvoreno, postaviOtvoreno] = useState(false);
  return (
    <div
      className="json-tijelo"
      onPointerEnter={(e) => {
        if (e.pointerType === "mouse") postaviOtvoreno(true);
      }}
      onPointerLeave={() => postaviOtvoreno(false)}
      onBlur={() => postaviOtvoreno(false)}
      onKeyDown={(e) => {
        if (e.key === "Escape") postaviOtvoreno(false);
      }}
    >
      <button
        type="button"
        aria-describedby={otvoreno ? id : undefined}
        onFocus={() => postaviOtvoreno(true)}
        onClick={() => postaviOtvoreno(true)}
      >
        JSON tijelo
      </button>
      {otvoreno && (
        <pre role="tooltip" id={id}>
          {JSON.stringify(vrijednost, null, 2)}
        </pre>
      )}
    </div>
  );
}

function HttpStatus({ status }) {
  const uspjeh = status >= 200 && status < 300;
  const greska = status >= 400 && status < 600;
  return (
    <strong
      className={
        uspjeh ? "status-uspjeh" : greska ? "status-greska" : undefined
      }
    >
      {status}
    </strong>
  );
}

function TijekObrade({ proizvodi, dodaniProizvod, uReplici, narudzba }) {
  if (!proizvodi && !dodaniProizvod && !narudzba) return null;

  const ishod = {
    PENDING: (
      <>
        <em>NaručivanjeServis</em> čeka ishod naplate. Klijent provjerava status
        narudžbe.
      </>
    ),
    POTVRDENA: (
      <>
        Plaćanje je uspjelo i <em>NaručivanjeServis</em> je potvrdio narudžbu.
      </>
    ),
    ODBIJENA: (
      <>
        Plaćanje je odbijeno i <em>NaručivanjeServis</em> je zatvorio narudžbu.
      </>
    ),
  };

  return (
    <section
      className="tijek-obrade"
      aria-labelledby="tijek-obrade-title"
      aria-live="polite"
    >
      <h3 id="tijek-obrade-title">Tijek obrade</h3>
      <ol>
        {proizvodi && (
          <li>
            <strong>CQRS replika.</strong> <em>NaručivanjeServis</em> je vratio
            katalog iz lokalne tablice cijena.
          </li>
        )}
        {dodaniProizvod && (
          <>
            <li>
              <strong>Novi proizvod #{dodaniProizvod.id}.</strong>{" "}
              <em>KatalogServis</em> je spremio proizvod „{dodaniProizvod.naziv}
              ” i događaj s početnom cijenom od{" "}
              {eur.format(dodaniProizvod.cijena_eur)}.
            </li>
            <li>
              <strong>CQRS replika.</strong>{" "}
              {uReplici ? (
                <>
                  <em>NaručivanjeServis</em> je obradio događaj. Proizvod je
                  sada dostupan u webshopu.
                </>
              ) : (
                "Klijent čeka da se novi proizvod pojavi u lokalnoj replici."
              )}
            </li>
          </>
        )}
        {narudzba && (
          <>
            <li>
              <strong>Narudžba #{narudzba.narudzba_id}.</strong>{" "}
              <em>NaručivanjeServis</em> je iz replike pročitao cijenu od{" "}
              {eur.format(narudzba.jedinicna_cijena_eur)} po komadu. Spremio je
              narudžbu i nalog za naplatu u istoj transakciji te klijentu vratio{" "}
              <code>202 Accepted</code>.
            </li>
            <li>
              <strong>
                Saga · <code>{narudzba.status}</code>.
              </strong>{" "}
              {ishod[narudzba.status]}
            </li>
          </>
        )}
      </ol>
    </section>
  );
}

function otvoreniServisi() {
  return ["#/mikroservisi", "#servisi"].includes(window.location.hash);
}

function Razdjelnik({ okomit, velicina, promijeni }) {
  function postavi(vrijednost) {
    promijeni(Math.max(25, Math.min(60, Math.round(vrijednost))));
  }

  function povuci(e) {
    const rub = e.currentTarget;
    if (!rub.hasPointerCapture(e.pointerId)) return;
    const okvir = rub.parentElement.getBoundingClientRect();
    postavi(
      okomit
        ? ((okvir.right - e.clientX) / okvir.width) * 100
        : ((e.clientY - okvir.top) / window.innerHeight) * 100,
    );
  }

  function tipka(e) {
    const pomaci = okomit
      ? { ArrowLeft: 2, ArrowRight: -2 }
      : { ArrowDown: 2, ArrowUp: -2 };
    if (!(e.key in pomaci)) return;
    e.preventDefault();
    postavi(velicina + pomaci[e.key]);
  }

  return (
    <div
      className={"razdjelnik " + (okomit ? "okomit" : "vodoravan")}
      role="separator"
      tabIndex={0}
      aria-label="Veličina panela za monitoring"
      aria-controls="monitoring"
      aria-orientation={okomit ? "vertical" : "horizontal"}
      aria-valuemin={25}
      aria-valuemax={60}
      aria-valuenow={velicina}
      onKeyDown={tipka}
      onPointerMove={povuci}
      onPointerDown={(e) => {
        if (e.button === 0) e.currentTarget.setPointerCapture(e.pointerId);
      }}
    />
  );
}

function Webshop() {
  const [sirina, postaviSirinu] = useState(30);
  const [visina, postaviVisinu] = useState(35);
  const [drawerOtvoren, postaviDrawerOtvoren] = useState(otvoreniServisi);
  useEffect(() => {
    const pratiHash = () => postaviDrawerOtvoren(otvoreniServisi());
    window.addEventListener("hashchange", pratiHash);
    return () => window.removeEventListener("hashchange", pratiHash);
  }, []);

  function promijeniDrawer(otvoren) {
    window.history.replaceState(
      window.history.state,
      "",
      otvoren ? "#/mikroservisi" : "#/",
    );
    postaviDrawerOtvoren(otvoren);
  }

  const [proizvodi, postaviProizvode] = useState(null);
  const [dodaniProizvod, postaviDodaniProizvod] = useState(null);
  const [narudzba, postaviNarudzbu] = useState(null);
  const [pozivi, postaviPozive] = useState([]);
  const [zadnjiStatus, postaviZadnjiStatus] = useState({});
  const [zauzeto, postaviZauzeto] = useState(true);

  const [dostupnost, postaviDostupnost] = useState({});
  useEffect(() => {
    if (!drawerOtvoren) return;
    const kontroler = new AbortController();
    let timer;
    async function provjeri() {
      try {
        const odgovor = await fetch("/status-servisa", {
          signal: kontroler.signal,
        });
        if (!odgovor.ok) throw new Error();
        const statusi = await odgovor.json();
        if (!kontroler.signal.aborted) postaviDostupnost(statusi);
      } catch {
        if (!kontroler.signal.aborted) postaviDostupnost({});
      }
      if (!kontroler.signal.aborted) timer = setTimeout(provjeri, 3000);
    }
    provjeri();
    return () => {
      kontroler.abort();
      clearTimeout(timer);
    };
  }, [drawerOtvoren]);

  const poziv = useCallback(async (putanja, podaci, signal) => {
    const metoda = podaci ? "POST" : "GET";
    const servis = servisi.find((s) => putanja.startsWith(s.ruta)).naziv;
    let status = "Bez odgovora";
    let json;
    try {
      const odgovor = await fetch(putanja, {
        signal,
        method: metoda,
        ...(podaci && {
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(podaci),
        }),
      });
      status = odgovor.status;
      const tijelo = await odgovor.text();
      try {
        json = JSON.parse(tijelo);
      } catch (greska) {
        if (odgovor.ok) throw greska;
      }
      if (!odgovor.ok) throw new Error(tijelo || "Servis nije dostupan.");
      return json;
    } finally {
      if (!signal?.aborted) {
        postaviPozive((stari) => {
          const novi = { do: servis, metoda, putanja, status, json };
          const zadnji = stari[stari.length - 1];
          if (
            metoda === "GET" &&
            signal &&
            zadnji?.putanja === putanja &&
            zadnji.status === status &&
            JSON.stringify(zadnji.json) === JSON.stringify(json)
          ) {
            return [
              ...stari.slice(0, -1),
              { ...novi, ponavljanja: (zadnji.ponavljanja ?? 1) + 1 },
            ];
          }
          return [...stari.slice(-29), novi];
        });
        postaviZadnjiStatus((stari) => ({ ...stari, [servis]: status }));
      }
    }
  }, []);

  async function izvrsi(radnja) {
    postaviPozive([]);
    postaviZauzeto(true);
    try {
      await radnja();
    } catch (e) {
      toast.error("Zahtjev nije uspio", { description: e.message });
    } finally {
      postaviZauzeto(false);
    }
  }

  const ucitajRepliku = useCallback(
    async (signal) => {
      const katalog = await poziv("/narudzbe/katalog", undefined, signal);
      if (!signal?.aborted) postaviProizvode(katalog);
      return katalog;
    },
    [poziv],
  );

  function ucitajKatalog() {
    return izvrsi(() => ucitajRepliku());
  }

  useEffect(() => {
    ucitajKatalog();
  }, []);

  const uReplici =
    proizvodi?.some((proizvod) => proizvod.id === dodaniProizvod?.id) ?? false;
  const proizvodZaProvjeru = uReplici ? null : dodaniProizvod?.id;
  useEffect(() => {
    if (proizvodZaProvjeru == null) return;
    const kontroler = new AbortController();
    let timer;

    async function provjeriRepliku() {
      try {
        const katalog = await ucitajRepliku(kontroler.signal);
        if (katalog.some((proizvod) => proizvod.id === proizvodZaProvjeru))
          return;
      } catch {
        // Ako je NaručivanjeServis ugašen, nastavljamo čekati isti proizvod.
      }
      if (!kontroler.signal.aborted) timer = setTimeout(provjeriRepliku, 1000);
    }

    timer = setTimeout(provjeriRepliku, 1000);
    return () => {
      kontroler.abort();
      clearTimeout(timer);
    };
  }, [proizvodZaProvjeru, ucitajRepliku]);

  function dodajProizvod(event) {
    event.preventDefault();
    const obrazac = event.currentTarget;
    const polja = new FormData(obrazac);
    izvrsi(async () => {
      const novi = await poziv("/proizvodi", {
        naziv: polja.get("naziv"),
        cijena_eur: Number(polja.get("cijena_eur")),
      });
      postaviDodaniProizvod(novi);
      obrazac.reset();
    });
  }

  const pracenaNarudzba =
    narudzba?.status === "PENDING" ? narudzba.narudzba_id : null;
  useEffect(() => {
    if (pracenaNarudzba === null) return;
    const kontroler = new AbortController();
    let timer;

    async function pratiNarudzbu() {
      try {
        const stanje = await poziv(
          "/narudzbe/" + pracenaNarudzba,
          undefined,
          kontroler.signal,
        );
        if (kontroler.signal.aborted) return;
        postaviNarudzbu((stara) =>
          stara?.narudzba_id === pracenaNarudzba ? stanje : stara,
        );
        if (stanje.status !== "PENDING") return;
      } catch {
        // Nakon prekida veze nastavljamo pratiti istu narudžbu.
      }
      if (!kontroler.signal.aborted) timer = setTimeout(pratiNarudzbu, 1000);
    }

    timer = setTimeout(pratiNarudzbu, 1000);
    return () => {
      kontroler.abort();
      clearTimeout(timer);
    };
  }, [pracenaNarudzba, poziv]);

  function naruci(proizvodId, kolicina) {
    izvrsi(async () =>
      postaviNarudzbu(
        await poziv("/narudzbe", { proizvod_id: proizvodId, kolicina }),
      ),
    );
  }

  return (
    <>
      <Toaster />
      <header>
        <div className="bar">
          <img
            className="logo"
            src="/fipu.png"
            alt="FIPU – Sveučilište Jurja Dobrile u Puli"
          />
          <nav aria-label="Glavna navigacija">
            <a href="#/" aria-current="page">
              Katalog
            </a>
            <button
              className="nav-trigger"
              aria-expanded={drawerOtvoren}
              aria-controls="monitoring"
              onClick={() => promijeniDrawer(!drawerOtvoren)}
            >
              Mikroservisi monitoring
            </button>
          </nav>
        </div>
      </header>
      <div
        className={
          drawerOtvoren ? "shop-layout monitoring-open" : "shop-layout"
        }
        style={{ "--sirina": sirina + "%", "--visina": visina + "dvh" }}
      >
        <main>
          <h1>
            FIPU-webshop<span aria-hidden="true">.</span> (4.2)
          </h1>
          <div className="catalog-toolbar">
            <p>Asinkrona obrada narudžbi</p>
            <button
              type="button"
              className="catalog-refresh"
              disabled={zauzeto}
              onClick={ucitajKatalog}
            >
              <RefreshCw size={16} aria-hidden="true" />
              Osvježi cijene iz CQRS replike
            </button>
          </div>
          <details className="unos-proizvoda">
            <summary>Dodaj novi proizvod</summary>
            <form onSubmit={dodajProizvod}>
              <label>
                Naziv proizvoda{" "}
                <input
                  name="naziv"
                  required
                  maxLength={100}
                  disabled={zauzeto}
                />
              </label>
              <label>
                Cijena (€){" "}
                <input
                  name="cijena_eur"
                  type="number"
                  min={1}
                  max={Number.MAX_SAFE_INTEGER}
                  step={1}
                  required
                  disabled={zauzeto}
                />
              </label>
              <button type="submit" disabled={zauzeto}>
                Dodaj u katalog
              </button>
            </form>
            <p role="status">
              {dodaniProizvod && (
                <>
                  „{dodaniProizvod.naziv}” je{" "}
                  {uReplici
                    ? "dostupan u CQRS replici."
                    : "spremljen u Katalogu. Čeka se CQRS replika."}
                </>
              )}
            </p>
          </details>
          {proizvodi?.length === 0 && !zauzeto && (
            <p>CQRS replika još nema proizvoda.</p>
          )}
          <section
            id="katalog"
            className="catalog"
            aria-label="Katalog proizvoda"
          >
            {proizvodi?.map((proizvod) => (
              <Kartica
                key={proizvod.id}
                proizvod={proizvod}
                zauzeto={zauzeto}
                naruci={naruci}
              />
            ))}
          </section>
          {narudzba && (
            <section className="receipt" aria-live="polite">
              <div>
                <small>Zaprimljena narudžba</small>
                <h2>
                  Nr. {narudzba.narudzba_id} - {eur.format(narudzba.ukupno_eur)}
                </h2>
              </div>
              <div>
                <p>
                  {
                    {
                      PENDING: "Na čekanju – narudžba je zaprimljena.",
                      POTVRDENA: "Narudžba potvrđena – plaćanje je uspjelo.",
                      ODBIJENA: "Narudžba odbijena – plaćanje je odbijeno.",
                    }[narudzba.status]
                  }
                </p>
                {narudzba.placanje_id && (
                  <small>Plaćanje #{narudzba.placanje_id}</small>
                )}
              </div>
            </section>
          )}
        </main>
        {drawerOtvoren && (
          <Razdjelnik okomit velicina={sirina} promijeni={postaviSirinu} />
        )}
        {drawerOtvoren && (
          <Razdjelnik velicina={visina} promijeni={postaviVisinu} />
        )}
        <aside
          id="monitoring"
          aria-labelledby="monitoring-title"
          hidden={!drawerOtvoren}
        >
          <h2 id="monitoring-title">Mikroservisi monitoring</h2>
          <div className="services">
            {servisi.map((servis) => {
              const zadnji = zadnjiStatus[servis.naziv];
              const nedostupan = dostupnost[servis.ruta] === false;
              return (
                <div
                  key={servis.port}
                  className={nedostupan ? "nedostupan" : undefined}
                >
                  <strong>
                    <MonitorCloud size={20} aria-hidden="true" />
                    {servis.ruta === "/narudzbe" ? (
                      <em>{servis.naziv}Servis</em>
                    ) : (
                      servis.naziv
                    )}
                  </strong>
                  <code>localhost:{servis.port}</code>
                  <small>
                    {zadnji ? (
                      <>
                        Zadnji odgovor - <HttpStatus status={zadnji} />
                      </>
                    ) : (
                      "Bez poziva iz klijenta"
                    )}
                  </small>
                  {nedostupan && (
                    <span className="status-servisa">Nedostupan</span>
                  )}
                </div>
              );
            })}
          </div>
          <h3>HTTP pozivi klijenta</h3>
          <ol className="pozivi">
            {pozivi.map((p, i) => (
              <li key={i}>
                <div>
                  Klijent → <em>{p.do}Servis</em>
                </div>
                <div className="poziv">
                  <b>{p.metoda}</b>
                  <code>{p.putanja}</code>
                  {p.ponavljanja && <small>{p.ponavljanja}×</small>}
                  {p.status && <HttpStatus status={p.status} />}
                </div>
                {p.json !== undefined && <JsonTijelo vrijednost={p.json} />}
              </li>
            ))}
          </ol>
          <TijekObrade
            proizvodi={proizvodi}
            dodaniProizvod={dodaniProizvod}
            uReplici={uReplici}
            narudzba={narudzba}
          />
        </aside>
      </div>
    </>
  );
}

createRoot(document.getElementById("root")).render(<Webshop />);
