---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-pr-texto-rotulo
commit: 1d0e1b1e24ad360627ea62e56d54fe15cba7928a
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 catraca pr-texto cruza `Rótulo: sem afrouxamento` com os arquivos protegidos (E1.597, PR 1263)

- ci: 1d0e1b1e24ad360627ea62e56d54fe15cba7928a verde

`gh pr checks 1263`: tudo verde (suíte 1/10 a 10/10, passos, python 3.14, verificações longas, instalação, teto de pulados, árvore provada, `catraca (conferência)`) fora `bateria`, `bateria (pareceres)` e `catraca`, que esperam o parecer ou o rótulo. Sem mutante nesta máquina (a mutação é do CI, spec `tests/mutantes/v049-catraca-pr-texto-rotulo.json`); sem suíte completa.

## Achados
- A1 (bloqueante) tests/catraca.py:2288 · Reproduzido pelo teste novo (`test_modo_pr_texto_reprova_o_ataque_e_passa_com_o_rotulo`, rotulos=() dá rc 1): só arquivo protegido + linha do modelo e sem rótulo viram vermelho no pr-texto, e o passo de regras (linha 2673) dá espera rc 3, amarelo. Contradiz a ordem do dono (vermelho só por defeito).
- A2 (bloqueante) bin/forge-check:11877 · Efeito de A1 conferido na lista: `catraca (conferência)` vermelho não está em `FORA_DA_ENTREGA` (só os CHECKS_FORA_DA_LINHA_DO_CI e as esperas), então a entrega e a linha `- ci:` não fecham antes do rótulo, que o dono só põe depois dos pareceres.

## Vermelho antes do verde
Comando: `FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho ce25daf5c40534c40e27875607ef8880356c37a1 --modulos test_catraca` (saída 0). Contagem final colada: `contagem: não prova (passa na base)=509; prova (API ausente)=8; prova (asserção)=1`. Os 9 testes da classe `RotuloDeclaradoNoTextoDoPr` provam (8 caem na base por `violacoes_do_rotulo_declarado` ausente, 1 por asserção: o do modo `pr-texto`, que na base devolve rc 0 sem rótulo); nenhum teste existente cai no HEAD. Ressalva: a linha de abertura `vermelho: base=… head=…` ficou fora da cauda que guardei; a contagem e a saída 0 são o que tenho.

## Critério → teste → resultado
| Critério (cartão CATRACA-PR-TEXTO-ROTULO-VS-ARQUIVOS) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Linha declarada + protegido + sem rótulo barra | `test_catraca_yml_com_a_linha_e_sem_rotulo_barra` | arquivo protegido | passou |
| O ataque no modo pr-texto: cai sem rótulo, passa com ele | `test_modo_pr_texto_reprova_o_ataque_e_passa_com_o_rotulo` | rótulo presente x ausente | passou |
| Só o nome exato `afrouxa-regra` vale | `test_com_o_rotulo_passa_e_outro_nome_nao_vale` | nome logo fora do limite (`-x`, caixa) | passou |
| Sem arquivo protegido passa | `test_pr_sem_arquivo_protegido_passa` | diff sem protegido | passou |
| Sem a linha, linha em comentário ou placeholder do modelo passa | `test_sem_a_linha_ou_com_ela_em_comentario_passa` | corpo vazio, comentário | passou |
| Caixa e acento não escapam | `test_variacao_de_caixa_e_acento_conta` | entrada variada | passou |
| Evento ilegível ou sem PR falha fechada | `test_evento_ilegivel_ou_sem_o_pr_barra` | JSON inválido, campo ausente, label nulo | passou |
| Dia a dia fica com o parecer | `test_arquivo_do_dia_a_dia_fica_com_o_parecer` | exceção DIA_A_DIA | passou |
| Fora do Actions só avisa | `test_fora_do_actions_avisa_e_nao_barra` | sem `$GITHUB_EVENT_PATH` | passou |
| Desenho: vermelho só por defeito, sem travar a entrega | (sem teste; contradito pelo teste do ataque) | espera x vermelho | reprovado (A1, A2) |

## Bordas e cobertura das linhas mudadas
Cobertas: ambos os retornos de `rotulos_do_evento` e as quatro exceções do `except` (uma amostra de `ValueError` e `TypeError`; `OSError` pelo mesmo ramo, sem teste próprio), `[]` sem linha, `[]` sem protegido, aviso fora do Actions, rótulo presente e ausente, e a fiação em `_main`. Sem linha de código descoberta.

## Parecer
Reprovado. O código faz o que o cartão pede e os 9 testes provam; o defeito é o desenho (A1, A2), que trava todo PR de arquivo protegido até o rótulo. Corrigir é do autor: o pr-texto deve virar espera (rc 3) como o passo de regras, ou o check entrar nas listas de espera da entrega.
