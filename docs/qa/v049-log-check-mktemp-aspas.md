---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-log-check-mktemp-aspas
commit: 9eb34320301c1cb2594171dcccf7893fa88378b8
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 (E1.2070, PR 1469, mktemp falso do log-check com caminhos entre aspas)

1.ª rodada: diff inteiro baadf75e..9eb34320 (`tests/test_fechar_log_check.py`, `changelog.d/v049-log-check-mktemp-aspas.md`). O head remoto 2886f097 só soma o parecer de review (`docs/reviews/`), sem tocar teste nem código. Sem especificação de UX nem contrato de API: a obrigação é a do cartão E1.2067 (o `mktemp` falso do teste não pode quebrar com espaço ou aspa no caminho). Nenhum código de produção mudou (`bin/forge-fechar` intacto), então não há linha de guarda a declarar.

- ci: 9eb34320301c1cb2594171dcccf7893fa88378b8 verde

## Achados
- A1 (recomendado) tests/test_fechar_log_check.py:73 · o mutante sem shlex.quote só em `real` sobrevive (OK) porque o which devolve caminho sem espaço; é equivalente hoje. Reproduzi o do review. Vira cartão só se valer pôr um mktemp numa pasta com espaço à frente do PATH.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O TMPDIR do mktemp falso vai entre aspas (shlex.quote), com espaço e aspa no caminho | `FecharLogCheck.test_tmpdir_com_espaco_e_aspa_fica_entre_aspas_simples_e_sem_tmpdir_nao_leva_o_prefixo` (2.ª chamada) | caminho com espaço e aspa simples | passou; o mutante sem o quote cai |
| O caminho do mktemp real também vai por shlex.quote e `shutil.which` nulo não entra na f-string | mesmo teste, `assertIsNotNone(real)` | which nulo | passou; sem o quote de `real` o teste ainda passa (equivalente, A1) |
| O teste quebra sem as aspas mesmo com TMPDIR do ambiente sem espaço (o falso usa a `pasta`, não `self.tmp`) | mesmo teste | TMPDIR do ambiente | passou; base cai e head passa com TMPDIR de espaço (abaixo) |
| A parada é a do check vermelho (rc 1) e a dica sai sem o prefixo de cache sem TMPDIR | mesmo teste, `returncode == 1` e `dicas == [...]` | variável ausente | passou |
| Os outros 11 testes do módulo não regridem | `tests.test_fechar_log_check` inteiro | n/a | passou (12 testes OK) |

## Cenários e resultado real
- Módulo no head, na cópia de QA (head de código idêntico ao 9eb34320): `Ran 12 tests in 15.089s`, `OK`.
- Vermelho antes do verde, pelo forge-testes: `bin/forge-testes --vermelho baadf75e466d14adf125f0ef15cb0382c3fb2afc --modulos test_fechar_log_check` saiu com `contagem: não prova (passa na base)=12` e `nenhum teste prova a mudança.` Esperado: não há código de produção na mudança, a base roda o teste com `self.tmp` sem espaço e passa. Registro a saída como está; a prova do vermelho foi à mão, abaixo.
- Vermelho à mão com TMPDIR de espaço (`com espaco`): o teste da base (`git show baadf75e:tests/test_fechar_log_check.py`) falha com `- []` contra `+ ['para ler: gh run view 12 --log-failed']` (`FAILED (failures=1)`); o teste do head, no mesmo ambiente, dá `Ran 1 test`, `OK`. Árvore restaurada com `git checkout`.
- Mutantes à mão, no lugar da spec (o forge-mutante recusa arquivo de teste, a declaração vale para as guardas de código de controle; o diff não muda nenhuma), cada um restaurado em seguida e a árvore conferida limpa:
  - sem o shlex.quote do TMPDIR da `pasta` (linha 73): o teste cai, `- []` contra `+ ['para ler: gh run view 12 --log-failed']`, `FAILED (failures=1)`. Morreu.
  - sem o shlex.quote de `real` (linha 73): `Ran 1 test`, `OK`. Sobrevive e é equivalente: o which devolve caminho sem espaço (A1).
- Bordas lidas: o `shutil.which("mktemp")` é avaliado antes de o falso ser escrito, com o PATH do teste, então não recursa para o falso; o `exec` repassa `"$@"`. O mesmo defeito de aspas no chmod falso e no check-lento falso (A2 e A3 do review) fica fora do cartão (1 comportamento) e vai ao cartão que o review pede.
- Duplicação: `python3 -m unittest tests.test_forge.AntiDuplicacao` (sem `-I`): `Ran 2 tests`, `OK`. Fragmento do changelog presente; nada de projeto de origem (R-NEUTRO) nem custo (R-CUSTO).
- Janela de carga e acessibilidade: não se aplicam (sem E2E nem medida de velocidade).
- Suíte inteira: não rerrodada; vale o CI do head, verde fora `bateria (espera parecer)`, que espera este parecer (R-QA).
