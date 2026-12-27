# Giltech Informática — site (Astro)

Site da loja Giltech Informática (Varginha, MG): catálogo com 185 produtos e
preços, busca, ordenação por preço, filtros por categoria, seção de PC gamer
sob medida e aviso de compra de Ryzen 5. Feito em Astro, site 100% estático,
pronto para GitHub + Cloudflare Pages (grátis, sem hospedagem paga).

## Rodar localmente

```bash
npm install
npm run dev      # http://localhost:4321
npm run build    # gera a pasta dist/
```

## Publicar (quando as contas estiverem criadas)

1. Criar um repositório no GitHub (gratuito) e enviar este projeto:
   ```bash
   git init
   git add .
   git commit -m "Site Giltech Informática"
   git branch -M main
   git remote add origin https://github.com/<seu-usuario>/giltech-informatica.git
   git push -u origin main
   ```
2. Na Cloudflare (conta gratuita): **Workers & Pages → Create → Pages →
   Connect to Git** → escolher o repositório.
3. **Framework preset: Astro**. Build command: `npm run build`.
   Output directory: `dist`. Clicar em **Deploy**.
4. O site vai ao ar em menos de 1 minuto num endereço grátis
   `giltech-informatica.pages.dev`. Cada `git push` atualiza o site
   automaticamente.

## Atualizar o catálogo (novos produtos / preços)

O catálogo vem dos anúncios ativos do Facebook Marketplace:

```bash
python3 ~/workspace/giltech/scripts/sync-catalog.py   # atualiza products.json
python3 scripts/prepare-data.py                       # 192 listings -> 185 produtos
python3 scripts/download-photos.py                    # baixa fotos novas p/ public/fotos
npm run build
git add -A && git commit -m "Atualiza catálogo" && git push
```

A Cloudflare faz o deploy sozinho depois do `push` — não precisa tocar em
nada no painel.

## Regras do site (palavras do dono — não quebrar)

- Nunca escrever "pronta-entrega" nem "sob encomenda" em lugar nenhum.
- Pagamento: "com acréscimo" (nunca "da máquina").
- Na seção "Comprar é simples": "Pagamento no pix" (p minúsculo).
- Cada produto mostra a foto e APENAS o botão de WhatsApp (sem links para o
  Marketplace). WhatsApp da loja: (35) 98823-0867, com mensagem pré-preenchida
  por produto (nome + preço).
- A mini extensão reforçada leva a observação "Suporta até 10A".

## Estrutura

- `src/pages/index.astro` — a página inteira (topo, hero, destaques, PC gamer,
  catálogo, como comprar, rodapé, lightbox).
- `src/components/ProductCard.astro` — cartão de produto.
- `src/data/products.json` — os 185 produtos (gerado por `scripts/prepare-data.py`).
- `public/fotos/` — as 185 fotos em WebP (baixadas do Marketplace).
- `public/logo.jpg` — logo da loja.
- `scripts/prepare-data.py` — consolida duplicatas, sanitiza títulos e
  distribui os produtos nas 8 categorias do site atual.
- `scripts/download-photos.py` — baixa as fotos e converte para WebP.
