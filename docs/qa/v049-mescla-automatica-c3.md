---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c3
commit: c433908118aadbc2831bdd0807019ac715c5c303
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049-mescla-automatica-c3 (E1.2735, PR 1586, 3º corte da mescla automática, RB5)

afrouxamento real: não (o corte só acrescenta paradas ao `--disparo`; nada sai, e sem a opção nada muda). A reprovação é por defeito, não por afrouxamento.

Reprovado por 1 defeito alto, provado: a busca do parecer cai no nome do pedido e lê um parecer de outro corte (a dúvida do brief se confirma).

- ci: c433908118aadbc2831bdd0807019ac715c5c303 verde

## Critério → teste → resultado
| Critério (RB5 / CA8, CA9) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Só `parecer: aprovado` exato passa, nos três pareceres | `test_riscos_aceitos_em_qualquer_dos_tres_pareceres_para`, `test_outro_veredito_..._para` (reprovado, "aprovado ", "Aprovado", vazio) | veredito com espaço, caixa, vazio | passa |
| Aceite do dono para | `test_aceite_do_dono_no_parecer_para` (CA9) | aceite_usuario: sim | passa |
| Bug médio ou baixo aberto para | `test_bug_medio_...`, `test_bug_baixo_...`, `test_contagem_que_nao_e_zero_para` | "00", "-1", "zero", vazio | passa |
| Leitura que falha para | `test_parecer_ausente_no_head_para_sem_merge`, `test_parecer_sem_frontmatter_para` | arquivo ausente, sem `---`, sem fechamento, `---` não na linha 1 | passa |
| Veredito só vale no frontmatter, chave única | `test_veredito_so_no_corpo_nao_vale`, `..._repetido_...`, `test_aceite_repetido_...` | chave repetida, linha no corpo | passa |
| Leitura no head, não na base | M4 dos mutantes + `test_pr_elegivel_mescla_pela_cadeia_completa_presa_ao_head` | head vs base | passa |
| Busca por nome da branch, depois pelo pedido | `test_parecer_com_o_nome_do_pedido_vale_quando_o_da_branch_nao_existe` | só o caso feliz do fallback | **buraco: ver A1** |
| Sem `--disparo` nada muda | `test_sem_o_disparo_o_parecer_riscos_aceitos_segue_o_caminho_manual` | opção ausente | passa |

## Defeito (bug alto)
Na leitura (`parecer_aprovado_puro`, `bin/forge-fechar` 2637-2643), o 2.º candidato é `docs/<pasta>/<pedido>.md`. Na `develop` já existem `docs/qa/v049.md`, `docs/reviews/v049.md` e `docs/security/v049.md`, todos `parecer: aprovado`, de OUTRAS branches (`v049-teste-janela-sem-relogio`, `v049-varredura-teste-declarado`). Nada confere o `branch:` nem o `commit:` do parecer lido. Resultado: PR de `melhoria/v049-*` cujo parecer próprio (qualquer dos três) ainda não foi commitado, ou foi apagado, lê o `v049.md` antigo e segue como aprovado puro. Sonda (cópia da função do bin, repositório sintético, `parecer_aprovado_puro reviews` com só `docs/reviews/v049.md` aprovado, `commit:` zerado, nome da branch ausente): saída `SEGUE`, sem parada. É o parecer "de outro corte" do brief.
Variante: arquivo com o nome da branch existente mas vazio (`txt` vazio) é descartado e o laço cai no do pedido: sonda `SEGUE` com o do pedido aprovado. Isso contradiz "leitura que falha para".
Contraste: o CRLF (`parecer: aprovado\r`) e o comentário na linha (`aprovado # ok`) param, falha fechada correta.
Dono sugerido: `backend-developer` do pedido (forge-fechar); correção: ler só o arquivo do nome da branch, ou exigir `branch:` do frontmatter igual a `$ref` (e `pedido:` igual ao do disparo); arquivo vazio para.

## Evidência
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos test_fechar_automatico`, saída 0: `contagem: não prova (passa na base)=39; prova (asserção)=11` (11 testes de RB5 provam, ex.: `test_parecer_sem_frontmatter_para`, `test_veredito_repetido_no_frontmatter_para`, `test_riscos_aceitos_em_qualquer_dos_tres_pareceres_para`; os 39 são herdados de cortes anteriores).
- Mutantes (2 specs, `tests/mutantes/v049-mescla-automatica-c3.json` e `-2.json`): check-run `mutação (specs do diff)` do mesmo sha, ambos `pass` (1m21s e 52s). Conferi a lista contra o diff: há mutante para veredito, die de leitura, head vs base, frontmatter, aceite e contagens; **nenhum mutante cobre o fallback para o pedido nem o arquivo vazio** (a linha `txt=""` e o 2.º candidato), por isso o defeito passa.
- CI: `gh pr checks 1586` no head c4339081, todos concluídos e verdes (suíte 1/10 a 10/10, instalação, mutação, teto de pulados, catraca, conferência); só `bateria (espera parecer)` pendente, que espera o parecer.
- Janela de carga: não aplicável (não é teste de velocidade nem E2E).

## Achados
- A1 (bloqueante) bin/forge-fechar:2639 · o 2.º candidato `docs/<pasta>/<pedido>.md` lê parecer aprovado de outro corte (docs/{qa,reviews,security}/v049.md existem na develop) e o arquivo vazio da branch cai nele; nada confere `branch:`/`commit:`. Ler só o nome da branch, ou exigir `branch:` igual; vazio para.
- A2 (bloqueante) tests/mutantes/v049-mescla-automatica-c3.json:1 · sem mutante nem teste para o fallback ao pedido e o arquivo vazio; o teste `..._vale_quando_o_da_branch_nao_existe` consagra o comportamento do A1. Trocar por teste que exige parada e somar mutante em `for cand in "$nome" "$pedido"` e `txt=""`.
