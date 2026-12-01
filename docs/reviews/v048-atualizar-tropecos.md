---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-atualizar-tropecos
commit: 4feaa6c1bdbd5003c1a931003429e8d8257e54ce
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (forge atualizar sem tropeços, PR 1107, 1.ª rodada, E14.1111)

## Escopo lido
Diff `df18e74d..4feaa6c1` (4 commits, 7 arquivos): `bin/forge-atualizar` (+58 -3), `bin/forge-testes` (+3 -3), `tests/test_atualizar_tropecos.py` (novo), `tests/test_testes_tocados.py`, `tests/mutantes/v048-atualizar-tropecos.json` (novo), `tests/mutantes/atualizar-sem-pergunta.json` (M4) e `changelog.d/v048-atualizar-tropecos.md`.

## Arquivos fora da lista do brief
- `bin/forge-testes` (mapa): necessário. Sem a entrada, o teste novo não roda quando `bin/forge-atualizar`, `bin/forge` ou `scripts/instalar-atalho.sh` mudam (o pre-push `afetados` e o `--listar` da mutação o perderiam).
- `tests/test_testes_tocados.py`: necessário. É a consequência direta do mapa: o teste fixa a lista exata de `bin/forge`, que ganhou `test_atualizar_tropecos`.
- `tests/mutantes/atualizar-sem-pergunta.json` (M4): necessário. O `de:` antigo (`if git(projeto, "status", "--porcelain")[1]:`) sumiu da fonte, porque a guarda passou a `if nao_salvas:`. Sem o ajuste, o mutante não se aplica, e a guarda "árvore suja recusa também com --sim" fica sem prova. Rodei o M4 novo: morreu em `bin/forge-atualizar:298`.

## Leitura (checklist)
- Faz o que o cartão pede, sem mais: a recusa dentro do Claude termina com `No terminal: <comando>`, curto com o atalho e, sem ele, com o caminho completo mais o `instalar-atalho.sh`. As mudanças não salvas são listadas (até 20, com o resto contado) com as três saídas. A marketplace presa em `settings.json`/`settings.local.json` do projeto para antes de baixar, de guardar ponto ou de chamar o `claude`. A do usuário fica de fora, como o PR diz.
- A ordem em `main()` está certa: a checagem de presa vem depois de "já na última" e antes do `baixar_tag`. O teste confirma que nada muda (`chamadas_do_claude() == []`, `pontos() == []`).
- Reuso: `fv.fonte_para_add` e `fv.versao_de`, sem parser novo de fonte. O `except (OSError, ValueError, KeyError, TypeError): continue` cobre arquivo ausente, JSON inválido e forma inesperada, e tem mutante (AT-M4).
- Segurança: os caminhos do comando impresso passam por `shlex.quote`. Nada é executado com a entrada do settings, que só é lida e exibida.
- Testes de comportamento rodam o script de verdade, sem ler texto da fonte. Os casos de borda (sem ref, ref na versão nova, ref que não é versão, fonte desconhecida) estão num `subTest`.
- Tamanho (H1): 61 linhas de código (58 no bin e 3 no mapa), dentro do teto. É um comportamento só: os tropeços do mesmo comando.

## Verificação
- ci: 4feaa6c1bdbd5003c1a931003429e8d8257e54ce verde
- leitura do CI: `gh pr checks 1107` no head 4feaa6c1, run 46676148170, com suíte 1/10 a 10/10, instalação, bateria (passos), verificações longas e teto de pulados `pass`; catraca (conferência) `pass` no run 46676148153. Só `bateria (espera parecer)` está pendente, à espera dos pareceres.
- testes afetados: `python3 -m unittest tests.test_atualizar_tropecos tests.test_testes_tocados` · `Ran 220 tests` / `OK (skipped=1)`.
- mutantes: `bin/forge-mutante --base df18e74d… tests/mutantes/v048-atualizar-tropecos.json`. AT-M1 a AT-M7 morreram (linhas 43, 56, 298, 72, 74, 75, 314). `--ids M4 tests/mutantes/atualizar-sem-pergunta.json` também morreu (linha 298).
- cobertura: `bin/forge-mutante --cobertura --base df18e74d…` cobre todas as guardas mudadas. A guarda velha da árvore suja (linha 247 da base) aparece como `isenta`, com motivo: ela passou a `if nao_salvas:`.

## Achados
- A1 (recomendado) bin/forge-atualizar:43 · `comando_forge` decide pelo arquivo `~/.local/bin/forge`, não pelo PATH do terminal. Com o atalho instalado e `~/.local/bin` fora do PATH, ele imprime `forge atualizar`, que falha. Sugestão: acrescentar o caminho completo do atalho como alternativa.

## Parecer
Aprovado. O diff entrega os três consertos do cartão, cada guarda tem mutante morto e teste do ramo de falha, e os três arquivos fora da lista do brief são necessários: o mapa leva o teste novo, o teste do mapa acompanha e o M4 é realinhado à guarda que mudou de forma. O CI do head está verde. O A1 é recomendado e vira cartão depois do merge.
