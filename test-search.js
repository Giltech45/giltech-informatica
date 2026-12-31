// Testes da busca do site Giltech Informática.
// Extrai as funções reais (normText, wordMatches) de src/pages/index.astro
// e testa contra os produtos reais de src/data/products.json.
// Uso: node test-search.js  (saída 0 = tudo certo)

import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const root = path.dirname(fileURLToPath(import.meta.url));
const pageSrc = readFileSync(path.join(root, "src/pages/index.astro"), "utf8");
const products = JSON.parse(readFileSync(path.join(root, "src/data/products.json"), "utf8"));

function extractFn(src, name) {
  const re = new RegExp(`function ${name}\\([\\s\\S]*?\\n      \\}`);
  const m = src.match(re);
  if (!m) throw new Error(`função ${name} não encontrada em index.astro`);
  return m[0];
}

// As funções da página, exatamente como estão no arquivo.
const normText = eval(`(${extractFn(pageSrc, "normText").replace("function normText", "function")})`);
const wordMatches = eval(`(${extractFn(pageSrc, "wordMatches").replace("function wordMatches", "function")})`);

// A busca só pode usar o título: garante que a construção do texto
// buscável não inclui mais o nome da categoria (data-catname).
const cardTextLine = pageSrc.split("\n").find((l) => l.includes("const cardText"));
if (!cardTextLine || /catname/i.test(cardTextLine)) {
  throw new Error("cardText ainda inclui o nome da categoria (catname) — a busca voltaria a trazer itens sem relação");
}
if (!/dataset\.name/.test(cardTextLine)) {
  throw new Error("cardText não usa o título do produto (dataset.name)");
}

// Reproduz applyFilters: cada palavra digitada tem que bater com o título.
function search(q) {
  const words = normText(q).split(/\s+/).filter(Boolean);
  if (words.length === 0) return products;
  return products.filter((p) => words.every((w) => wordMatches(normText(p.name), w)));
}

const norm = (s) => normText(s);
let failures = 0;
function check(label, cond, extra = "") {
  if (cond) {
    console.log(`ok   ${label}`);
  } else {
    failures++;
    console.log(`FALHOU ${label} ${extra}`);
  }
}
function names(list) {
  return list.map((p) => p.name);
}

// 1. O caso dele: "processador" não pode trazer o speaker nem memórias.
const proc = search("processador");
check('"processador" traz só títulos com "processador"', proc.every((p) => norm(p.name).includes("processador")), JSON.stringify(names(proc).filter((n) => !norm(n).includes("processador"))));
check('"processador" não traz o speaker', !names(proc).some((n) => n.toLowerCase().includes("speaker")));
check('"processador" traz os processadores de verdade', proc.length >= 5 && names(proc).some((n) => /ryzen 7 7800x3d/i.test(n)));
console.log(`     ("processador" -> ${proc.length} itens)`);

// 2. "120 GB" acha o SSD de 120 GB — e não ventoinha 120mm ARGB.
const gb120 = search("120 GB");
const ssd120 = ["SSD Sata 120gb Walram Novo e Lacrado em Varginha-MG", "SSD Sata 120gb SomnAmbulist Novo"];
check('"120 GB" acha os SSDs de 120gb', ssd120.every((n) => names(gb120).includes(n)), JSON.stringify(names(gb120)));
check('"120 GB" não traz ventoinha/cooler 120mm ARGB', !names(gb120).some((n) => /ventoinha|fan cooler|air cooler/i.test(n) && !/ssd/i.test(n)));
console.log(`     ("120 GB" -> ${gb120.length} itens: ${names(gb120).join(" | ")})`);

// 3. Busca por parte do nome, ordem livre.
const ssd = search("ssd 120");
check('"ssd 120" acha os SSDs de 120gb', ssd.length === 3 && ssd120.every((n) => names(ssd).includes(n)));
const rev = search("120gb ssd");
check('"120gb ssd" (ordem trocada) acha os mesmos', rev.length === ssd.length);

// 4. Ryzen 5 sem trazer Ryzen 7 (regra do número curto).
const r5 = search("ryzen 5 8600g");
check('"ryzen 5 8600g" acha o Ryzen 5 8600G', r5.length === 1 && /8600g/i.test(r5[0].name), JSON.stringify(names(r5)));
const r5only = search("ryzen 5");
check('"ryzen 5" não traz Ryzen 7 (5ghz)', r5only.every((p) => !/ryzen 7/i.test(p.name)) && r5only.length >= 1, JSON.stringify(names(r5only)));

// 5. Acento e maiúscula não atrapalham; hífen também não.
check('"PROCESSADOR" (maiúsculo) = "processador"', search("PROCESSADOR").length === proc.length);
check('"placa-mãe" (acento) acha as placas-mãe', search("placa-mãe").length === 2);
check('"placa mae" (sem acento) acha as placas-mãe', search("placa mae").length === 2);
check('"placa mae" inclui o speaker (tem placa-mãe no título)', names(search("placa mae")).some((n) => n.toLowerCase().includes("speaker")));

// 6. "speaker" sozinho acha só o speaker.
const spk = search("speaker");
check('"speaker" acha só o speaker', spk.length === 1 && spk[0].name.toLowerCase().includes("speaker"), JSON.stringify(names(spk)));

// 7. Termo sem nada no título não traz nada.
check('"geladeira" não traz nada', search("geladeira").length === 0);
check('busca vazia mostra tudo', search("").length === products.length);

console.log(failures === 0 ? `\n${products.length} produtos — todos os testes passaram.` : `\n${failures} teste(s) falharam.`);
process.exit(failures === 0 ? 0 : 1);
