---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-create-sem-dica
commit: b9dab0b55245ad6d304f228d7f1112b037222324
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049-abrir-pr-create-sem-dica (E1.1125, GH-DICA-EVENT-LISTEN)

- ci: b9dab0b55245ad6d304f228d7f1112b037222324 verde

`gh pr create` no `bin/forge-abrir-pr` passa a capturar a saída: a URL do stdout segue sempre; com rc 0 o stderr é descartado inteiro (a dica do `gh event listen`); com rc diferente de 0 o erro sai inteiro e depois `o gh pr create saiu com <n>`. `bin/forge-testes` ganha o módulo na tupla FORGE_CHECK. Não afrouxa regra (diff só em `bin/`, `tests/`, `changelog.d/`).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| rc 0: URL e aviso sem a dica | `test_rc_0_traz_a_url_e_o_aviso_sem_a_dica_do_event_listen` | stderr de 8 linhas descartado; URL no stdout | passou; vermelho na base |
| rc 1: erro do gh inteiro e o código | `test_rc_1_traz_o_erro_do_gh_inteiro_e_o_codigo` | erro de 2 linhas íntegro no stderr, sem "PR em rascunho aberto" | passou; guarda de regressão (verde na base, morta pelos mutantes) |
| seção faltando: rc 1 sem chamar o gh | `test_secao_faltando_sai_1_sem_chamar_o_gh` | corpo vazio | passou; guarda de regressão |
| corpo pelo `--body-file -` | `test_corpo_vai_pelo_body_file_traco` | argv exato e stdin igual ao corpo | passou; guarda de regressão |

## Provas
- Testes do delta, um módulo por vez, FORGE_SUITE_PROCS=1: `tests.test_abrir_pr_create_sem_dica` Ran 4 OK; `tests.test_forge_abrir_pr` Ran 46 OK.
- Vermelho (`bin/forge-testes --vermelho 7f062093aec7f5e68e1ce2390f56a3f8cad3288c --modulos test_abrir_pr_create_sem_dica`):
  `vermelho: base=7f062093aec7 head=b9dab0b55245 módulos=test_abrir_pr_create_sem_dica (restrito por --modulos)`; `revertidos à base: bin/forge-abrir-pr, bin/forge-testes, changelog.d/v049-abrir-pr-create-sem-dica.md`; `contagem: não prova (passa na base)=3; prova (asserção)=1`. Só o ataque 1 cai na base; os ataques 2 a 4 guardam o que a mudança preserva (erro, seção faltando, body-file) e quem os prova são os mutantes abaixo.
- Mutantes (`bin/forge-mutante tests/mutantes/v049-abrir-pr-create-sem-dica.json`, rodados por mim; a 1ª tentativa recusou por carga 1.00 acima do teto 0.75, esperei e repeti, sem contornar), rc=0 (do shell, medido por mim; a saída do forge-mutante não traz linha rc):
  `forge-mutante: pedido=v049-abrir-pr-create-sem-dica rev=b9dab0b55245 spec=9d652ec4eb80aff2853e5e6015579250e1fa524b57606ec5f93c133bf03914ac`
  `morreu · bin/forge-abrir-pr:256` (captura do stderr desligada)
  `morreu · bin/forge-abrir-pr:257` (URL não repassada)
  `morreu · bin/forge-abrir-pr:259` (erro do gh não impresso)
  `morreu · bin/forge-abrir-pr:258` (rc diferente de 0 ignorado)
  Quatro mutantes para as 4 linhas de guarda mudadas no diff (256 a 259); `forge-mutante --cobertura --base 7f062093…` não listou condição sem mutante.
- A linha rc=0 acrescentada à mão no log do autor: a saída real do `forge-mutante` não a tem; a rodada própria acima confirma o mesmo resultado (4 mortos, rc 0), então o log do autor não induz erro.
- URL nunca se perde: `print(r.stdout)` roda antes do teste de rc, nos dois caminhos (o mutante da linha 257 prova).
- Aviso útil escondido em rc 0: o descarte é inteiro por decisão do pedido (sem filtrar texto); um aviso real do gh em rc 0 deixa de aparecer, risco aceito e baixo, porque a URL e a mensagem final do forge-abrir-pr seguem e o PR existe.
- CI do head: `gh pr checks 1355`, run 48246388587 com headSha b9dab0b5, tudo `pass` (suíte 1 a 10 de 10, passos, pareceres, instalação, catraca, teto de pulados) exceto `bateria (espera parecer)` pendente, que espera este parecer.
