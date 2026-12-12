import React, { useEffect, useId, useState } from "react";
import { createRoot } from "react-dom/client";
import { MonitorCloud } from "lucide-react";
import { toast } from "sonner";
import { Toaster } from "@/components/ui/sonner";
import "./style.css";

const eur = new Intl.NumberFormat("hr-HR", {
  style: "currency",
  currency: "EUR",
});
const servisi = [
  { naziv: "Katalog", port: 8080, ruta: "/proizvodi" },
  { naziv: "Naručivanje", port: 8081, ruta: "/narudzbe" },
  { naziv: "Plaćanje", port: 8082, ruta: "/placanja" },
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

function ObjasnjenjePoziva({ pozivi }) {
  const [prvi] = pozivi;
  if (!prvi) return null;

  if (prvi.putanja === "/narudzbe") {
    const spremljena = prvi.status === 201 || prvi.status === 202;
    return (
      <ul>
        <li>
          Klijent šalje proizvod i količinu servisu <em>NaručivanjeServis</em>.
        </li>
        {pozivi.some((p) => p.od === "Naručivanje" && p.do === "Katalog") && (
          <li>
            <em>NaručivanjeServis</em> traži cijenu proizvoda od servisa{" "}
            <em>KatalogServis</em>.
          </li>
        )}
        {spremljena && (
          <li>
            Izračunava ukupan iznos, sprema narudžbu i traži naplatu od servisa{" "}
            <em>PlaćanjeServis</em>.
          </li>
        )}
        {prvi.status === 202 && (
          <li>Narudžba je spremljena, ali ishod naplate još nije poznat.</li>
        )}
        {pozivi.some((p) => p.od === "Klijent" && p.do === "Plaćanje") && (
          <li>
            Klijent zatim izravno od servisa <em>PlaćanjeServis</em> traži
            status plaćanja.
          </li>
        )}
      </ul>
    );
  }

  if (prvi.putanja === "/proizvodi") {
    return (
      <ul>
        <li>
          Klijent traži popis proizvoda od servisa <em>KatalogServis</em>.
        </li>
        {prvi.status === 200 && (
          <li>
            Servis čita proizvode iz svoje baze i vraća ih klijentu za prikaz u
            katalogu.
          </li>
        )}
      </ul>
    );
  }

  return (
    <ul>
      <li>
        Klijent od servisa <em>PlaćanjeServis</em> traži{" "}
        {prvi.metoda === "POST"
          ? "potvrdu plaćanja za odabranu narudžbu."
          : "trenutačni status plaćanja za odabranu narudžbu."}
      </li>
    </ul>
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

  const [proizvodi, postaviProizvode] = useState([]);
  const [narudzba, postaviNarudzbu] = useState(null);
  const [placanje, postaviPlacanje] = useState(null);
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

  async function poziv(putanja, podaci) {
    const metoda = podaci ? "POST" : "GET";
    const servis = servisi.find((s) => putanja.startsWith(s.ruta)).naziv;
    let status = "Bez odgovora";
    let json;
    const interni = [];
    try {
      const odgovor = await fetch(
        putanja,
        podaci && {
          method: metoda,
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(podaci),
        },
      );
      status = odgovor.status;
      const tijelo = await odgovor.text();
      if (putanja === "/narudzbe") {
        // Odgovori rute otkrivaju do kojeg je koraka stiglo Naručivanje.
        const pokusanaNaplata = status === 201 || status === 202;
        if (
          pokusanaNaplata ||
          [
            "Proizvod ne postoji.",
            "Katalog trenutačno nije dostupan.",
            "Ukupan iznos je prevelik.",
          ].includes(tijelo)
        ) {
          interni.push({
            od: servis,
            do: "Katalog",
            metoda: "GET",
            putanja: "/proizvodi/" + podaci.proizvod_id,
          });
        }
        if (pokusanaNaplata) {
          interni.push({
            od: servis,
            do: "Plaćanje",
            metoda: "POST",
            putanja: "/placanja",
          });
        }
      }
      try {
        json = JSON.parse(tijelo);
      } catch (greska) {
        if (odgovor.ok) throw greska;
      }
      if (!odgovor.ok) throw new Error(tijelo || "Servis nije dostupan.");
      return json;
    } finally {
      postaviPozive((stari) => [
        ...stari,
        { od: "Klijent", do: servis, metoda, putanja, status, json },
        ...interni,
      ]);
      postaviZadnjiStatus((stari) => ({ ...stari, [servis]: status }));
    }
  }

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

  function ucitajKatalog() {
    return izvrsi(async () => postaviProizvode(await poziv("/proizvodi")));
  }

  useEffect(() => {
    ucitajKatalog();
  }, []);

  async function provjeriPlacanje(id) {
    postaviPlacanje(await poziv("/placanja/" + id));
  }

  function naruci(proizvodId, kolicina) {
    izvrsi(async () => {
      const nova = await poziv("/narudzbe", {
        proizvod_id: proizvodId,
        kolicina,
      });
      postaviNarudzbu(nova);
      postaviPlacanje(null);
      if (nova.placanje_id) await provjeriPlacanje(nova.placanje_id);
      else
        toast.warning("Narudžba je spremljena. Ishod plaćanja nije potvrđen.");
    });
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
            FIPU-webshop<span aria-hidden="true">.</span> (4.0)
          </h1>
          <section
            id="katalog"
            className="catalog"
            aria-label="Katalog proizvoda"
          >
            {proizvodi.map((proizvod) => (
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
                {narudzba.placanje_id ? (
                  <>
                    <p>
                      Plaćanje #{narudzba.placanje_id} -{" "}
                      {{ placeno: "Plaćeno", na_cekanju: "Na čekanju" }[
                        placanje?.status
                      ] || "Status nepoznat"}
                    </p>
                    <button
                      disabled={zauzeto}
                      onClick={() =>
                        izvrsi(() => provjeriPlacanje(narudzba.placanje_id))
                      }
                    >
                      Provjeri plaćanje
                    </button>
                    {placanje?.status === "na_cekanju" && (
                      <button
                        disabled={zauzeto}
                        onClick={() =>
                          izvrsi(async () =>
                            postaviPlacanje(
                              await poziv(
                                "/placanja/" +
                                  narudzba.placanje_id +
                                  "/potvrdi",
                                {},
                              ),
                            ),
                          )
                        }
                      >
                        Potvrdi plaćanje
                      </button>
                    )}
                  </>
                ) : (
                  <p>Narudžba je spremljena. Ishod plaćanja nije potvrđen.</p>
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
          <button disabled={zauzeto} onClick={ucitajKatalog}>
            Osvježi katalog
          </button>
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
                  {p.od === "Klijent" ? p.od : <em>{p.od}Servis</em>} →{" "}
                  <em>{p.do}Servis</em>
                </div>
                <div className="poziv">
                  <b>{p.metoda}</b>
                  <code>{p.putanja}</code>
                  {p.status && <HttpStatus status={p.status} />}
                </div>
                {p.json !== undefined && <JsonTijelo vrijednost={p.json} />}
              </li>
            ))}
          </ol>
          <ObjasnjenjePoziva pozivi={pozivi} />
        </aside>
      </div>
    </>
  );
}

createRoot(document.getElementById("root")).render(<Webshop />);
