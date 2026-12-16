---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: 3170880d91f12c97be2c15d88db10c4b873e76f0
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 selar-repositorio, revalidação da volta 4 (E1.2555, PR 1558)

Delta fe8b210b..3170880d (`forge-check parecer delta`): `bin/forge-check` (função `copia_fora_do_sha`: só a linha de `linha_da_copia_local` vale; último argumento do `worktree add` e fim do sufixo em qualquer grafia; com `Repositório:` no cabeçalho, corpo sem a linha canônica reprova), `skills/checagem-do-brief/por-tema.md`, `changelog.d`, `tests/test_selo_repositorio.py` e `tests/mutantes/v049-selar-repositorio-5.json`. Nada fora disso se relê.

- ci: 3170880d91f12c97be2c15d88db10c4b873e76f0 verde

`gh pr checks 1558` no head (run 49809757281, `headSha` igual ao Revisar-sha): suíte 1/10 a 10/10, bateria (passos, python 3.14, verificações longas, suíte verde), instalação, teto de pulados, mutação (lista das specs) e as 5 specs de mutação do diff em pass; catraca (conferência) em pass. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo.

## Critério → teste → resultado (delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A2 (review 4466dc1): brief com `Repositório:` e corpo sem a linha canônica reprova (linha reescrita com o sha da develop) | test_s2_linha_da_copia_reescrita_com_o_sha_da_develop_reprova | frase canônica trocada, sha trocado | passou (vermelho na base) |
| A2: a mesma guarda direto na função | test_s1_copia_sem_a_linha_canonica_reprova_na_funcao | linha ausente, `worktree add` solto | passou (vermelho na base) |
| A2 vale só com `Repositório:` (sem ele, sem a linha, não reprova) | test_sem_repositorio_e_sem_a_linha_nao_reprova_na_funcao | cabeçalho sem Repositório | passou (controle, passa na base) |
| A2 não reprova o brief gerado | test_gerar_grava_a_linha_e_o_selo_fica_em_dia | linha canônica presente | passou |
| A5 (segurança f2fa28a): ref, sha em maiúsculas e sha curto no `worktree add` reprovam | test_s7, test_s8, test_s9 (em CabecalhoECorpo) | grafia do sha | passou (vermelho na base) |
| A5: sufixo `-parecer-` em maiúsculas e de outro tamanho reprova | test_sufixo_em_maiusculas_reprova, test_sufixo_de_outro_tamanho_reprova | grafia e tamanho do sufixo | passou (vermelho na base) |
| A1 (review f2fa28a): cópia de rodada anterior citada fora da linha não reprova | test_s1_copia_de_rodada_anterior_citada_fora_da_linha_nao_reprova | citação fora da linha | passou (vermelho na base) |

## Provas
- Vermelho antes do verde: `bin/forge-testes --vermelho fe8b210b9ef58f46bbb2299429776ed8d626e1b0 --modulos tests.test_selo_repositorio`, rodado por mim: abre com `vermelho: base=fe8b210b9ef5 head=3170880d91f1 módulos=test_selo_repositorio`; "mantidos no HEAD: tests/mutantes/v049-selar-repositorio-5.json, tests/test_selo_repositorio.py"; "contagem: não prova (passa na base)=29; prova (asserção)=8". Os 8 provam por asserção (B=falha, H=ok): s1 (rodada anterior), s1 (função), s2, s7, s8, s9 e os dois de sufixo. Os 29 restantes são controles anteriores ao delta e o de "sem Repositório".
- Sondas de abuso (A5 e S7 a S9 seguem reprovando): s7, s8 e s9 caem na base e passam no head. Sonda à mão em `copia_fora_do_sha`: corpo com a frase `criada no repositório do código com` sem `git -C … worktree add` reprova por falta da linha canônica; com a frase inteira e sha da develop reprova por divergência do Revisar-sha.
- Mutantes: a mutação local é barrada pelo semáforo do sandbox; a prova é o CI do sha. Os jobs `mutação (specs do diff)` das 5 specs (`tests/mutantes/v049-selar-repositorio.json` e `-2` a `-5`) concluíram em pass no run 49809757281, e o `bin/forge-mutante` só sai com 0 se todos morreram. Conferi a spec nova contra o diff: a linha de `linhas` (só a linha canônica), o `shas` (grafia), o `sufixos` (fim em qualquer grafia) e a condição do A2 em três operandos (sem `Repositório:`, sem `not linhas`, guarda inteira) têm cada um um mutante, com o teste que deve cair. Sem guarda do diff sem mutante.
- Janela de carga: n/a (mudança de regra, sem velocidade nem E2E).
