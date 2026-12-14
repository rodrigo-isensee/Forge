---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-diz-pronto
commit: 0d35fb594f23e1c29c55f6a72a63669471d5f3c1
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 (PR 1479, forge-fechar diz quando o rascunho vira pronto, E1.2124)

1.ª rodada, base b393a0a6, head testado 0d35fb59 (os dois commits acima dele são só pareceres de review e de segurança). Diff: uma linha de código em `bin/forge-fechar:2732` (`registro:` com `#$pr_n`, no ramo do rascunho, antes do `gh pr ready`), 12 linhas de teste em `tests/test_fechar_rascunho.py`, a spec `tests/mutantes/v049-fechar-diz-pronto.json` e o fragmento do changelog. Parecer escrito da especificação do cartão E1.2116, depois conferido contra o diff.

- ci: 0d35fb594f23e1c29c55f6a72a63669471d5f3c1 verde

CI do head (`gh api` nos check-runs do commit): 21 check-runs verdes (suíte 1 a 10, instalação, passos, pareceres, verificações longas, árvore provada); só `catraca`, `catraca (conferência)` e `bateria (espera parecer)` não verdes, que esperam os pareceres (PARECER-LE-O-CI). A suíte inteira não foi rerrodada aqui (R-QA).

## Achados

- A1 (recomendado) tests/test_fechar_rascunho.py:37 · a ordem "registro antes do gh pr ready" não tem teste: mutante à mão que põe o echo logo depois do gh pr ready sobrevive (4 testes OK). Fixar a ordem pela saída do falso do gh; vai a ideias.

## Critério → teste → resultado
Critérios do cartão E1.2116 (sem especificação de UX; o cartão faz as vezes dela).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 o passo 6 diz `registro: o rascunho #N vira pronto` com o número do PR reusado | `test_rascunho_do_mesmo_head_e_reusado_e_vira_pronto_antes_do_merge` (cai na base, passa no head) | PR em rascunho do mesmo head | passou |
| CA-2 sem rascunho a linha não sai e não há `gh pr ready` | `test_pr_aberto_sem_rascunho_nao_registra_o_pronto` (controle na base; morre sob a linha fora do ramo) | PR aberto já pronto | passou |
| CA-3 a linha vem antes do `gh pr ready` | nenhum | ordem do echo | sem teste (A1, recomendado) |
| CA-4 rc, passo e ordem das chamadas não mudam (só um echo) | os 4 testes do módulo; `..._head_diferente_..._passo_3` e `..._dois_prs_abertos_...` | head diferente; dois PRs do mesmo head | passou |
| borda: número de PR com 9 dígitos | sonda minha, fora do commit (cópia em `$TMPDIR`) | 9 dígitos: linha `#123456789` sai e o fechamento segue, rc 0 | passou |
| borda: número com 10 dígitos | mesma sonda | o passo 3 recusa antes (`[0-9]{1,9}`); a linha não sai, sem `gh pr ready` | passou |

## Cenários e resultado real

Cópia de QA por `forge-copia clone` do head remoto (da38324f, que traz os dois pareceres a mais; o código é o de 0d35fb59).

1. Vermelho antes do verde (R-QA): `bin/forge-testes --vermelho b393a0a6a0bf6884463b44423287c6507d157192 --modulos test_fechar_rascunho`
```
vermelho: base=b393a0a6a0bf head=da38324fa6a1 módulos=test_fechar_rascunho (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v049-fechar-diz-pronto.md, docs/reviews/v049-fechar-diz-pronto.md, docs/security/v049-fechar-diz-pronto.md
mantidos no HEAD: tests/mutantes/v049-fechar-diz-pronto.json, tests/test_fechar_rascunho.py
... test_rascunho_do_mesmo_head_e_reusado_e_vira_pronto_antes_do_merge · H=ok · B=falha · prova (asserção)
... os outros 3 · H=ok · B=ok · não prova (passa na base: controles do passo 3 e do sem rascunho)
contagem: não prova (passa na base)=3; prova (asserção)=1
```
Um teste prova, nenhum cai no head: o teste do rascunho fica vermelho na base. O teste do caso sem rascunho passa na base por ser controle, e só cai sob o mutante do ramo.

2. Mutantes declarados: `bin/forge-mutante --processos 1 tests/mutantes/v049-fechar-diz-pronto.json` (na 1.ª tentativa recusou por carga, "Nada foi executado"; repeti até a máquina ter folga, load1/nproc 0.00):
```
forge-mutante: pedido=v049-fechar-diz-pronto rev=da38324fa6a1 spec=878248ffbd4b1f89fd932a7bc4d2c4a9cfd8ee43879c50f03a0cf0a45b3bf15c
(guarda: linha calada) · morreu · bin/forge-fechar:2732
(guarda: linha fora do ramo do rascunho) · morreu · bin/forge-fechar:2729
```
Os dois morreram. Cobertura: `bin/forge-mutante --cobertura --base b393a0a6a0bf6884463b44423287c6507d157192` deu `coberta · bin/forge-fechar:2732` para as duas entradas da spec: a única linha de guarda mudada tem mutante.

3. Mutante à mão (Python com PYTHONDONTWRITEBYTECODE=1, numa cópia de `git archive` em `$TMPDIR`): mover o echo para logo depois do `gh pr ready` · sobrevive, 4 testes OK (confirma o achado do review). Troca de `#$pr_n` por outro texto morre (conforme o review).

4. Bordas, sonda fora do commit: PR de 9 dígitos, a linha sai com o número inteiro e rc 0; PR de 10 dígitos, para no passo 3 com rc 1, sem a linha e sem `gh pr ready`; PR sem rascunho, sem linha (teste do commit).

5. `python3 -m unittest tests.test_forge.AntiDuplicacao` (sem `-I`): 2 testes OK. `python3 -m unittest tests.test_fechar_rascunho`: 4 testes OK.

## Sobre a ordem sem teste (A1): recomendado, não bloqueante

Bloqueia defeito provado, requisito ou segurança com gatilho (R-REVIEW, R-QA). O código de hoje cumpre o pedido: o echo está antes do `gh pr ready`. O furo é de teste: só uma regressão futura, de mover a linha, passaria sem aviso; hoje não há defeito, nem comportamento errado visível, nem gatilho de segurança. O dano seria uma linha de log que, se o `gh pr ready` morrer, não apareceria, e o cartão só pede uma linha informativa, sem mudar rc nem passo. Por isso fica recomendado: vira ideia depois do merge, com a asserção de ordem pela saída do falso do gh, como o review já propôs. Não devolve o PR, o que pouparia uma volta de CI.

## Acessibilidade e permissões
Não se aplica: mudança só de uma linha de saída de script de linha de comando; sem tela, API nem permissão nova (o ramo do rascunho já exigia pareceres, checks e rótulo antes do `gh pr ready`, inalterado).

## Parecer
Aprovado no head 0d35fb59: o teste novo cai na base, os dois mutantes declarados morrem, as bordas (sem rascunho, 9 e 10 dígitos) passam, bugs 0. Um achado recomendado (A1), a ordem sem teste.
