---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-simplifica-ci-modelos
commit: dfb5313b36b404669d1f9db24743f0092cdc1eff
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v052 (E900.595, PR 1925)

Aprovado, sem achado. Domínio lido: o diff inteiro do PR (7 arquivos) e, para conferir o texto novo, o leitor da linha do CI em `bin/forge-check` e o `espera.yml`, que não mudam.

afrouxamento real: não. O diff não toca `.github/`, `hooks/`, `bin/`, `scripts/`, `docs/regras/`, `tests/config.json` nem `tests/catraca.py`; o texto novo dos modelos restringe quando a linha do CI pode ser gravada, e o teste novo só acrescenta prova.

- ci: dfb5313b36b404669d1f9db24743f0092cdc1eff verde

O estado foi lido uma vez em `gh pr checks`; o único pendente é o agregador que espera este parecer.

## Achados

## Sondas

## Gatilhos
Gatilhos: nenhum (parecer pedido pelo brief; o PR acrescenta prova dos filtros do `espera.yml`, sem mudar o arquivo).

## Detalhe dos achados
- **Modelos não deixam o parecer valer sem CI verde.** `templates/projeto/docs/reviews/_modelo.md:36` e `templates/projeto/docs/qa/_modelo.md:29` trazem a forma do run cancelado que `bin/forge-check:2695` já lê, e a conferência do descendente (`so_pareceres_ate`) segue a mesma. A nota nova manda não gravar a linha com check vermelho ou pendente, fora os que esperam o parecer ou o rótulo: é a mesma exceção de `CHECKS_FORA_DA_LINHA_DO_CI`, não uma nova. O merge segue exigindo todos os checks. O caso novo de `tests/test_modelos_parecer_avisos_2.py` prende a forma à expressão do próprio leitor.
- **O teste com o `jq` não recebe dado de fora.** Em `tests/test_espera_amarela.py`, o filtro vem do `espera.yml` da própria árvore e o JSON é montado no teste. O processo roda com ambiente explícito, sem credencial, com o `gh` falso à frente no PATH; não há chamada de rede. O filtro chega ao `jq` como argumento entre aspas, sem ser reinterpretado pelo shell.
- **O workflow aceita o mesmo que antes.** `.github/workflows/espera.yml` está fora do diff, e a fixação dos 9 itens do job com escrita de status segue no mesmo arquivo de teste. Sem `jq`, o teste falha em vez de pular.
- **`agents/devops-engineer.md`.** O acréscimo pede mais prova antes do envio de workflow; os encurtamentos não tiram regra nem ID.

Testes rodados na cópia do Revisar-sha: `tests/test_espera_amarela.py` e `tests/test_modelos_parecer_avisos_2.py`, 29 casos, todos verdes. A suíte e a mutação são as do CI.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Limite declarado no PR: o `gh` usa uma implementação própria do `jq`, e a diferença entre as duas não é coberta; isso não muda o que o workflow aceita. Ferramentas: leitura estática e os dois módulos de teste; `gitleaks` ausente no ambiente (lacuna; o diff foi lido inteiro, sem segredo).
