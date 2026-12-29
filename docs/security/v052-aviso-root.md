---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-aviso-root
commit: ba92d1f50def38d397cd3e8e4b9d310ac831120b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052 (E900.877, PR 1976)

## Parecer
Aprovado, sem achados. O diff só acrescenta a chamada de um aviso que já existia aos modos `--texto`, `--versoes` e `--vermelho` do `bin/forge-testes`.

- Recusas: o aviso não esconde nem substitui nenhuma. No `--vermelho` (`bin/forge-testes:1453`) e no `--versoes` (`bin/forge-testes:1736`) ele sai depois das recusas de entrada, que seguem com a mesma mensagem e o mesmo código; a função não devolve valor nem encerra o processo.
- Provas gravadas: nenhuma ganha ou perde linha. O aviso vai ao stderr do processo principal; o registro por versão do `--versoes` guarda só a saída do processo filho, que não passa por essa função, e o stdout do `--vermelho` não muda.
- Ambiente: a linha é um texto fixo (`bin/forge-testes:1774`). O uid e os sinais de CI só decidem se ela sai; nenhum valor do ambiente é impresso, logo não há o que escapar.
- Consumidor: o `bin/forge_pronto.py` decide o `--texto` pelo código de saída, que não muda.

afrouxamento real: não. Nenhuma guarda, recusa, veredito, código de saída ou teste existente fica mais fraco; o diff só acrescenta um aviso no stderr.

Testes rodados aqui: só os dois módulos do brief, 26 testes, OK. A suíte e a mutação são as do CI do head.

- ci: ba92d1f50def38d397cd3e8e4b9d310ac831120b verde

## Gatilhos
Gatilhos: nenhum

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática do diff e dos chamadores; nenhuma varredura adicional foi necessária para este diff.
