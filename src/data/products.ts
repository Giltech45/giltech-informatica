export interface Product {
  id: string;
  name: string;
  price: number;
  category: string;
  condition: string;
  image: string;
  images: string[];
  featured: boolean;
  note?: string;
}

export const CATS: Record<string, string> = {
  cpu: "Processadores e placas",
  storage: "Armazenamento",
  cooling: "Refrigeração e fans",
  gamer: "Gamer e periféricos",
  cables: "Rede, cabos e adaptadores",
  power: "Energia e elétrica",
  tools: "Ferramentas e utilidades",
  other: "Outros itens",
};
