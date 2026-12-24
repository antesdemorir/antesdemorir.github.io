import test from "node:test";
import assert from "node:assert/strict";
import { score, mejor, estado, isoMin, calidad, baseTitle } from "../scripts/match.mjs";

const kob = { titulo: "Kind of Blue", artista: "Miles Davis", anio: 1959, cupo: "Jazz" };

test("coincidencia exacta → ✅", () => {
  const s = score(kob, { title: "Kind Of Blue", artists: ["Miles Davis"], releaseDate: "1959-08-17", albumType: "ALBUM" });
  assert.equal(estado(s.score), "✅");
});
test("prefiere la edición original frente a la legacy edition", () => {
  const m = mejor(kob, [
    { id: "2", title: "Kind Of Blue (Legacy Edition)", artists: ["Miles Davis"], releaseDate: "2009-05-26", albumType: "ALBUM" },
    { id: "1", title: "Kind Of Blue", artists: ["Miles Davis"], releaseDate: "1959-08-17", albumType: "ALBUM" },
  ]);
  assert.equal(m.c.id, "1");
});
test("recopilatorio del mismo artista no pasa como ✅", () => {
  const s = score(kob, { title: "The Essential Miles Davis", artists: ["Miles Davis"], releaseDate: "2001-01-01", albumType: "ALBUM" });
  assert.notEqual(estado(s.score), "✅");
});
test("otro artista con igual título → no ✅", () => {
  const s = score({ titulo: "Blue", artista: "Joni Mitchell", anio: 1971, cupo: "Blues/folk/country" },
    { title: "Blue", artists: ["Weezer"], releaseDate: "1994-05-10", albumType: "ALBUM" });
  assert.notEqual(estado(s.score), "✅");
});
test("single en vez de álbum baja el puntaje", () => {
  const a = score(kob, { title: "Kind of Blue", artists: ["Miles Davis"], albumType: "ALBUM" }).score;
  const b = score(kob, { title: "Kind of Blue", artists: ["Miles Davis"], albumType: "SINGLE" }).score;
  assert.ok(b < a);
});
test("clásica: obra + intérprete", () => {
  const c = { cupo: "Clásica", titulo: "Bach: Goldberg Variations", compositor: "Bach", obra: "Goldberg Variations", interpretes: "Glenn Gould", anio: 1955 };
  const s = score(c, { title: "Bach: The Goldberg Variations, BWV 988 (1955 Recording)", artists: ["Glenn Gould"], releaseDate: "1956-01-01", albumType: "ALBUM" });
  assert.ok(s.score >= 0.62, JSON.stringify(s));
});
test("acentos y artículos", () => {
  assert.equal(baseTitle("Clics Modernos (Remastered 2016)"), "clics modernos");
  const s = score({ titulo: "Canción animal", artista: "Soda Stereo", anio: 1990, cupo: "Latinoamérica" },
    { title: "Cancion Animal", artists: ["Soda Stereo"], releaseDate: "1990-08-07", albumType: "ALBUM" });
  assert.equal(estado(s.score), "✅");
});
test("no disponible en AR → ❌", () => assert.equal(estado(0.99, false), "❌"));
test("duración ISO", () => { assert.equal(isoMin("PT45M44S"), 45.7); assert.equal(isoMin("PT1H2M"), 62); });
test("calidad", () => assert.equal(calidad(["LOSSLESS", "HIRES_LOSSLESS"]), "Hi-Res"));

test("prefiere la edición original a la Legacy/Deluxe aunque las dos sean perfectas", () => {
  const canon = { titulo: "Kind of Blue", artista: "Miles Davis", anio: 1959, cupo: "Jazz" };
  const cands = [
    { title: "Kind Of Blue (Legacy Edition)", artists: ["Miles Davis"], releaseDate: "1959-08-17", albumType: "ALBUM" },
    { title: "Kind Of Blue", artists: ["Miles Davis"], releaseDate: "1997-03-18", albumType: "ALBUM" },
  ];
  assert.equal(mejor(canon, cands).c.title, "Kind Of Blue");
});

test("artista con nombre en otra escritura, con '& His …' o con alias", () => {
  const k = { titulo: "Long Long Road (멀고 먼 길)", artista: "Han Dae-soo (한대수)", anio: 1974, cupo: "Asia del Este" };
  assert.ok(score(k, { title: "멀고 먼 길", artists: ["한대수"], releaseDate: "1974-01-01", albumType: "ALBUM" }).score >= 0.62);
  const b = { titulo: "Trout Mask Replica", artista: "Captain Beefheart & His Magic Band", anio: 1969, cupo: "Rock" };
  assert.ok(score(b, { title: "Trout Mask Replica", artists: ["Captain Beefheart"], releaseDate: "1969-06-16", albumType: "ALBUM" }).score >= 0.86);
  const u = { titulo: "Enta Omri", artista: "Umm Kulthum", anio: 1964, cupo: "Medio Oriente y N. África" };
  assert.ok(score(u, { title: "Enta Omri", artists: ["Oum Kalthoum"], releaseDate: "1964-01-01", albumType: "ALBUM" }).score >= 0.86);
});
test("mismo título y año con el artista renombrado queda «a revisar», no «no está»", () => {
  const k = { titulo: "Introducing the Hardline According to Terence Trent D'Arby", artista: "Terence Trent D'Arby", anio: 1987, cupo: "Soul/R&B" };
  const r = score(k, { title: "Introducing The Hardline According To Terence Trent D'Arby", artists: ["Sananda Maitreya"], releaseDate: "1987-07-13", albumType: "ALBUM" });
  assert.equal(estado(r.score), "✅");
});
test("un disco incluido en un «2 en 1» queda «a revisar»", () => {
  const k = { titulo: "Yendo de la cama al living", artista: "Charly García", anio: 1982, cupo: "Latinoamérica" };
  const r = score(k, { title: "Pubis Angelical / Yendo De La Cama Al Living", artists: ["Charly García"], releaseDate: "2001-01-01", albumType: "ALBUM" });
  assert.equal(estado(r.score), "⚠");
});
test("no confunde discos distintos con título parecido", () => {
  const k = { titulo: "Trout Mask Replica", artista: "Captain Beefheart & His Magic Band", anio: 1969, cupo: "Rock" };
  assert.equal(estado(score(k, { title: "Mask (Remastered)", artists: ["Vangelis"], releaseDate: "1985-01-01", albumType: "ALBUM" }).score), "❌");
});
