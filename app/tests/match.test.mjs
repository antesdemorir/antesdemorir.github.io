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
