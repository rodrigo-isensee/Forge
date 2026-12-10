---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-afetados-sem-aviso
commit: acba0432828bccf0faf6117d2bf19c56b78f1661
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1257, PREPUSH-AFETADOS-NO-OP-SEM-AVISO, E1.571)

- ci: acba0432828bccf0faf6117d2bf19c56b78f1661 verde

## Gatilhos
Gatilhos: controle do Forge (bin/forge-testes, lido pelo .githooks/pre-push no modo `FORGE_PREPUSH_SUITE=afetados`).

## Escopo lido
Diff `d2dd4dd2..acba0432`: `bin/forge-testes` (função `motivo_sem_teste` e a linha do "nada a rodar" do `--afetados`), `tests/test_testes_tocados.py` (2 testes), `tests/mutantes/v049-afetados-sem-aviso.json` (1 mutante), fragmento do changelog. Também relidos `caminhos_alterados` (bin/forge-testes:358), o ramo `--afetados` de `main` (bin/forge-testes:1521-1559) e a função `afetados` do hook (.githooks/pre-push:582-593).

## Conclusão
A mudança só acrescenta texto à linha impressa quando o plano já é vazio; não altera plano, código de saída nem o prefixo que o hook casa.
- Contorno da trava: o hook segue casando a 1.ª linha por `forge-testes: nada a rodar`* (.githooks/pre-push:590); o prefixo é o mesmo (bin/forge-testes:1556) e o ramo continua `return 0` sem rodar nada, como antes. Nenhuma entrada passa a cair em "nada a rodar" que antes rodava teste. Teste: `test_afetados_com_head_na_base_diz_que_nao_rodou_e_por_que` (prefixo e nenhum `testes.log`).
- Leitura que falha: falha do git no `--afetados` sai antes com código 2 (bin/forge-testes:1524-1527), logo `caminhos` vazio só vem de diff vazio de fato; o motivo "nenhum arquivo mudou" não mascara erro de leitura. Sonda local: `--afetados --listar --base nao-existe` imprime "não consegui ler o git" e não o "nada a rodar".
- Valor forjado: o único dado externo interpolado é `args.base`, que só chega à impressão se o `git merge-base` aceitou a ref (nome de ref válido não carrega quebra de linha), e o hook não passa `--base`; não há como forjar uma 1.ª linha `forge-testes: dirigido (` por ele. Saída vai a stdout, sem shell nem escrita em disco.
- Estado do GitHub: a mudança não lê estado remoto.
- Ataques do corpo do PR: 1 e 6 pelo teste da base (com e sem `--listar`); 2 por `test_afetados_sem_teste_mapeado_diz_que_nao_rodou_e_por_que` (diff e caminhos dados); 3 pelo prefixo conferido no teste 1; 4 pelo mutante de `tests/mutantes/v049-afetados-sem-aviso.json` que inverte o `if not caminhos` de `motivo_sem_teste` (mutação no CI); 5 é conferência de spec antiga, sem efeito de segurança. Os 2 testes novos rodados aqui: OK.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head revisado verde (run 47548893678). Sem varredura de segredo nem de dependência pertinente: o diff não toca dependência, workflow nem credencial.
