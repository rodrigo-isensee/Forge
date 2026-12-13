---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-fechar-mascara-estavel
commit: a783b1807ae6e71a8138fec0092068a1d6d33ed2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (E1.1223, PR 1368, defeito TESTE-FECHAR-MASCARA-GHU-INSTAVEL)

- ci: a783b1807ae6e71a8138fec0092068a1d6d33ed2 verde

## Gatilhos
Gatilhos: máscara de segredo do log do `bin/forge-fechar` (só o teste que lê o log muda; o `mascarar` de `bin/forge-fechar:549` fica intacto).

## Escopo lido
Diff `9e5c478d..a783b180`: `tests/test_fechar_check_da_arvore.py` (`MASCARADO` e `pasta_sem_mascara` nas linhas 27 a 35, o `setUp` na 40, `SorteioComToken` nas 190 a 205) e `changelog.d/v049-teste-fechar-mascara-estavel.md`; fora do diff, o `mascarar` (`bin/forge-fechar:549`) e os testes da máscara em `tests/test_fechar.py:1198` e `tests/test_fechar.py:1207`.

## Verificações
- **O sorteio repetido não esconde falha do mascarar.** O filtro só troca a pasta temporária do ambiente de `CheckDaArvore`; o patch de `tempfile.mkdtemp` vale só dentro do `setUp` dessa classe (gerenciador de contexto) e não alcança os testes da máscara de `tests/test_fechar.py`, que seguem com a pasta de antes. `MASCARADO` é a mesma família da regra de `bin/forge-fechar:557`, sensível a maiúsculas dos dois lados (a regra não usa `I`; o `mkdtemp` sorteia só minúsculas, dígitos e `_`). Os testes de `CheckDaArvore` comparam o caminho no log; nunca provaram a máscara, e a lacuna de um caso `gh[pousr]_` nu nos testes da máscara é o A1 do review e do QA (cartão), não repetida aqui.
- **O mascarar real continua mascarando.** No mutante sem o novo sorteio (o `with mock.patch.object(...)` do `setUp` trocado por `if True:`, em cópia em `/tmp/claude-0`), `SorteioComToken` cai e o log traz `fechar-ghu_***`: a regra de `bin/forge-fechar:557` age sobre o caminho, e o teste novo prova que a instabilidade era essa. No head, `python3 -m unittest tests.test_fechar_check_da_arvore`: 14 testes, OK.
- **O limite de 20 não cria outra instabilidade.** Um nome de 8 caracteres do `mkdtemp` (alfabeto de 37) forma `gh[pousr]_` com chance da ordem de 1e-5 por sorteio; 20 seguidos é desprezível. Se o próprio `TMPDIR` formar o token, todo sorteio casa e o teste cai sempre, com mensagem clara ("troque o TMPDIR"): falha determinística, não aleatória.
- **Efeito colateral.** A pasta descartada é a recém-criada pelo `mkdtemp` (dono e permissão 0700 do próprio processo) e sai por `shutil.rmtree`; o teste novo confere que ela some. Sem segredo real, rede, subprocesso novo nem variável de ambiente que decida o que testa.
- **CI no Revisar-sha.** Check-runs de `a783b180` (`gh api .../commits/a783b180.../check-runs`): suíte 1/10 a 10/10, bateria (passos, verificações longas, python 3.14, pareceres, suíte verde), instalação, teto de pulados, árvore já provada, catraca e catraca (conferência) concluídos com sucesso; os de push na develop e a cobertura informativa, pulados.
- **PA-7.** O diff não toca interpretador em caminho que decide, pasta do git, `cd`, `gh api` nem guarda de hook; nenhum item AR se aplica.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática, o teste novo no head e um mutante local; varreduras de segredo e de dependências não se aplicam (o diff não traz segredo, dependência nem workflow).
