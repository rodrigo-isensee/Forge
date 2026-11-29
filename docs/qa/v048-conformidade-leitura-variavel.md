---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-conformidade-leitura-variavel
commit: 9890a396870f23a79e91978267713a38d5e3f0cf
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 HOOK-LEITURA-COM-VARIAVEL (E14.511, PR 1036, 1ª rodada, E14.565)

- ci: 9890a396870f23a79e91978267713a38d5e3f0cf verde via a256a7507fc70b16d753d8194034ddf763ceba17

CI do descendente a256a750 (diff só em docs/reviews/ e docs/security/): `gh pr checks` com suíte 1/5 a 5/5, passos, python 3.14, verificações longas, instalação, teto de pulados, árvore já provada e catraca (conferência e espera rótulo) todos `pass`; só `bateria` e `bateria (pareceres)` falham, e esses esperam parecer (fora do critério, PARECER-LE-O-CI).

## Escopo e obrigações
Obrigação: a ordem do dono de 27/11 (E14.511): a linha crítica que só lê com `$?`, `$NOME` ou `${NOME}` libera; escrita, execução e atribuição seguem recusadas (R-CONFORMIDADE, ADR 0011 item 2).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| leitura com `$TMPDIR` e `$?` libera | 5 fixtures `leitura-variavel-*-libera` em `test_fixtures_da_leitura_com_variavel` | variável fora de opção, saída só /dev/null | passa (CI verde) |
| escrita, atribuição, `--output=$F`, `git push $B`, `gh pr merge $N`, `sed -n "$V"`, `\| bash` seguem recusados | 7 fixtures `-bloqueia` e `test_leitura_com_variavel_recusa_o_que_nao_prova_leitura` | opção com variável, destino != /dev/null, programa fora da lista | passa |
| variável que o bash expande para opção (`$_`, `$IFS`) segue recusada | nenhum | origem do valor e divisão de palavras | sem teste e falha (A1) |

## Mutação (`bin/forge-mutante`, 2 specs, `--processos 2`, no head 9890a396)
```
forge-mutante: pedido=v048-conformidade-leitura-variavel rev=9890a396870f spec=04b2b1e8... spec=76d7aa6d...
M1 · morreu · hooks/conformidade.py:1068
M2 · morreu · hooks/conformidade.py:1071 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
M3 a M9 · morreu (1074, 1077, 1080, 1082, 1084, 1086, 1088)
M10 · morreu · hooks/conformidade.py:2377
rc=0
```
`--cobertura --base ec7f8cf3`: M1 a M10 cobrem as linhas 1068 a 1088 e 2377; nenhuma guarda mudada sem mutante. M2 morre por erro: sem a guarda `ilegivel`, a linha de aspa sem par levanta exceção no leitor, falha real do teste sob o mutante com o controle verde; aceito. M10 (desvio desligado) reproduz o comportamento da base e derruba `test_fixtures_da_leitura_com_variavel`, o que prova o vermelho das fixtures `-libera` sem a mudança.

## Vermelho antes do verde
`bin/forge-testes --vermelho ec7f8cf3 --modulos test_hooks`: sem veredito. Estourou meu prazo de 900 s com a máquina carregada (fixture pesada conhecida e trava R-TETO de outra sessão); não vale como vermelho. Substituto: M10 acima.

## Sondas do QA (função direta, head 9890a396)
Reproduzi o A1 do parecer de segurança: `leitura_com_variavel` devolve True para `echo -- --output=.git/hooks/pre-push && git log $_`, `git log HEAD$IFS--output=.githooks/pre-push` e `rg x$IFS--pre=bash -e 'git push origin main' .`. Recusou corretamente `$(`, crase, `-C`, `--output=$F`, `;`, `&&` e `|` para não leitor.

## Achados
- A1 (bloqueante) hooks/conformidade.py:1059 · `VARIAVEL_LIDA` aceita `$_` e `$IFS` e a checagem de opção olha só a palavra crua; `HEAD$IFS--output=F` e `echo -- --output=F && git log $_` liberam (True) e gravam ou executam; sem teste (reproduzido; igual ao A1 da segurança)

- A2 (bloqueante) hooks/conformidade.py:1059 · sem lista positiva de nomes nem aspas obrigatórias, o conjunto de variáveis especiais é aberto; também saem True `cat <<$X`, `cat $F<$G` e `cat ~/.ssh/$F` (heredoc, redirecionamento de entrada e caminho sensível com variável); recusar `<` e heredoc com variável e fixar os nomes
- A3 (recomendado) tests/mutantes/v048-conformidade-leitura-variavel.json:1 · sem mutante para origem do valor (`$_`, `IFS`) na volta; M2 morre por erro, não por asserção

## Na volta
Fixtures `-bloqueia` das sondas de A1 e A2 e o mesmo caso no teste unitário; vermelho (forge-testes não fechou nesta rodada); `forge-mutante --base 9890a396870f23a79e91978267713a38d5e3f0cf` com mutante para a nova guarda. Testes afetados locais (`test_hooks`, `test_hooks_volta_corpus`) não terminaram com a máquina carregada; valem o CI do head (suíte verde). Vermelho manual: base do hook com os testes do head, as fixtures do item dão 5 falhas e o teste unitário dá `AttributeError: ... leitura_com_variavel`; no head, `Ran 2 tests ... OK`.

## Bug
`docs/qa/bugs/` sem arquivo novo: o defeito é o A1 acima, severidade alta, dono `tech-lead` (autor).
