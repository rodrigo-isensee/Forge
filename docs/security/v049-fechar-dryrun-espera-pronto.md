---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-dryrun-espera-pronto
commit: ed34ec998bd3d2ac3e7b35247d6fc874e5cee174
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049-fechar-dryrun-espera-pronto (E1.3239, PR 1648)

Diff lido inteiro (base 477548e9, head ed34ec99): `bin/forge-fechar` (cabeçalho e uma linha `echo` no ramo `--dry-run`), o fragmento de changelog e `tests/test_fechar_dryrun_pronto.py`. Só texto do plano impresso; a rodada real não muda (o `gh pr ready` e a espera da catraca do pronto seguem em `esperar_catraca_do_pronto`, bin/forge-fechar:1397, intocados).

## Gatilhos
Gatilhos: controle do Forge (script de merge `bin/forge-fechar`, R-SEGURANCA), só no texto do ensaio.

Verificado:
- A expansão aritmética nova `$((2 * espera))` (bin/forge-fechar:2334) só roda depois de `faixa --espera` (bin/forge-fechar:352), que aceita só dígitos decimais, até 5, de 0 a 7200, e normaliza em base 10: sem avaliação de expressão vinda do argumento nem estouro.
- A linha nova é só `echo` no ramo `seco=1`: não chama `gh`, não muda estado, não afrouxa nenhum check do passo 6 (o texto removido do `passo 6`, "PR em rascunho vira pronto", passou para a linha seguinte).
- O teste novo roda local (3 testes, OK) e é só leitura do script e de um ambiente temporário com `gh` falso.
- CI do head ed34ec99: todos os checks concluídos e verdes, fora `bateria (espera parecer)`, que espera este parecer.

## Achados

## Sondas

## Detalhe dos achados
Sem achado de segurança. Observação fora do domínio (texto, não ataque; vai ao `tech-lead` se ele quiser): o "total pode chegar a 2x --espera" ignora o prazo de `esperar_merge_liberado`, também contado de --espera; não muda o que o script faz.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, o teste novo rodado local; o verificador de shell está no PATH (sem mudança de estrutura a verificar além do CI verde); o varredor de segredos não está no PATH (lacuna; o diff não traz credencial).
