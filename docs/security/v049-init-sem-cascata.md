---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-init-sem-cascata
commit: 6b36346060d5c0423d6f065d99dfe2518af3384b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (E1.2112, PR 1478, init sem cascata), volta 1

Revalidação por delta sobre o parecer aprovado em `c070656b` (a 1.ª rodada fica no git).

- ci: 6b36346060d5c0423d6f065d99dfe2518af3384b verde

Gatilhos: CI/CD e configuração (o init grava no projeto o modelo do workflow e o `.claude/settings.json`).

## Delta lido
`forge-check parecer delta` de `c070656b..76baaf9c`: só `tests/test_forge.py` (caso de valor com acento e CJK) e `tests/mutantes/v049-init-sem-cascata.json` (mutante ASCII declarado), ambos fora do domínio; `bin/forge-init` não mudou. Resultado: revalida: não.

## Conclusão
Aprovado no head `6b363460`, sem achado. Os cartões C1 (chamadas do interpretador sem `-I` em `bin/forge-init`) e C2 (escrita segue link simbólico do destino) da rodada anterior seguem abertos, fora do diff e anteriores ao PR; não bloqueiam.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta` e as verificações do CI no head citado.
