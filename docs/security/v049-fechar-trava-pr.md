---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-trava-pr
commit: d0200514d008aa7aa5cc13f0b3ffd08f4b2aa364
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049, trava por PR no forge-fechar (E1.158, I-152), PR 1176

**Afrouxa: não.** Gatilhos: controle do Forge (`bin/forge-fechar`, guarda de merge e de limpeza), arquivo de estado em `~/.forge-contrib/run`.

Etapa E1.186. Lido: o diff `a9fa23d7..d0200514` inteiro de `bin/forge-fechar` (cabeçalho, `fim()`, `travar_pr`, `marcar_mesclado`) e `tests/test_fechar_trava_pr.py`. CI do head d0200514 todo verde (run 47290376397, instalação inclusa); os 12 testes novos, rodados aqui com carga 4,3: OK. Mutante não rodado por mim (é do QA; o brief só o permite).

## O que está provado
- Trava atômica: o `ln` do arquivo temporário (`bin/forge-fechar:2031`) e a liberação da trava morta por `mv` com releitura do conteúdo (`:2057-2062`); provas: `test_segunda_sessao_ao_mesmo_tempo_para_com_4_e_depois_do_merge_tambem`, `test_trava_tomada_por_outra_sessao_na_liberacao_volta_ao_lugar`, `test_liberacao_que_falha_duas_vezes_para`.
- Pid reciclado e pid que não existe: `test_pid_reciclado_com_outra_hora_de_inicio_e_trava_morta`, `test_trava_de_pid_que_nao_existe_e_liberada`. Outro espaço de pids preso até 6 h: `test_outro_espaco_de_pids_prende_ate_6_h` (no sandbox do Bash cada comando tem o seu espaço de pids, conferido aqui: `pid:[4026533127]` e `pid:[4026532891]` em duas chamadas; então a trava do sandbox cai sempre nesse ramo, o lado seguro).
- Trava esquecida: a própria sai no `fim()` só se o conteúdo ainda é o dela (`:567`); `test_parada_solta_a_propria_trava`. PR já mesclado: `mesclado` para por 24 h e o `--limpar` a apaga; `test_mesclado_recente_para_e_o_limpar_segue_e_apaga`, `test_mesclado_de_mais_de_24_h_vence`. Ilegível para (lado seguro): `test_trava_ilegivel_para`.
- Recomeço do 2b: herda só com `--trazida`, pid da trava igual ao `$PPID` e a marca do lote igual ao `$PPID` (`:2038`); `test_recomeco_do_2b_herda_a_trava_do_pai`. A pasta nasce com `chmod 700`; a chave é o sha256 da URL e da branch, sem ler config da cópia (`:2026`); a mensagem com o caminho usa `printf %q`.
- O `--dry-run` sai antes da trava (`:2000`), sem efeito colateral.

## Achados
- A1 (recomendado) bin/forge-fechar:2009 · a hora de início sai de `ps -o lstart`, que formata pela hora local (TZ e locale) e pelo btime, que se move em salto de relógio; mesma trava lida com outro TZ ou depois de um salto vira "pid reciclado" e a trava viva é liberada. Use o campo 22 de /proc/<pid>/stat.
- A2 (recomendado) bin/forge-fechar:2005 · `trava` e `trava_minha` nascem só na linha 2005, depois do `trap fim EXIT` (:576); um `die` antes disso faz o `fim()` (:567) agir em valor herdado do ambiente, o que o R2 do lote a proibiu (comentário de :186). Inicialize as duas junto às de :186-189.
- A3 (recomendado) bin/forge-fechar:2059 · não explorável: com três sessões na mesma janela de microssegundos, a devolução por `ln` pode falhar depois do `mv`, e a trava viva de B some com C já dentro; B e C seguem, e só a releitura do PR antes do merge separa. Vira cartão.

## Sondas

## Detalhe dos achados
**A1.** Evidência: `bin/forge-fechar:2009` grava e compara a string de `ps -o lstart=`; a comparação de igualdade em `:2042` decide viva ou reciclada. O `lstart` é a soma do btime com o início do processo, formatada pela hora local: a mesma trava lida por uma sessão com `TZ` diferente (o terminal do dono sem `TZ` e o agente com `TZ` do contêiner, por exemplo) ou depois de um salto de relógio (retomada da VM, NTP em passo) dá outra string. Caminho: não há atacante; a falha é a trava abrir com o dono vivo, e duas sessões fecham o mesmo PR, que é o defeito I-152 que o item corrige (a releitura do PR antes do merge segue como segunda linha). Aqui o `ps` não roda no sandbox (`fatal library error, lookup self`), então não sondei a string real; o ramo cai em `vivo`, que é estável. Severidade: baixa. Correção mínima: ler o início pelo campo 22 de `/proc/<pid>/stat` (tiques desde o boot, sem TZ, locale nem relógio), com o `kill -0` como reserva; no mínimo, `LC_ALL=C TZ=UTC0 ps`. Teste: a mesma trava lida com `TZ` diferente segue viva. Esforço: P. Dono: o autor do item (devops-engineer).

**A2.** Evidência: `trap fim EXIT` em `:576`; `trava=""  trava_minha=""` só em `:2005`; o `fim()` em `:567` apaga `$trava` se o conteúdo bate com `$trava_minha`. Toda variável do ambiente vira variável do script; com `trava` e `trava_minha` exportadas, qualquer parada entre `:576` e `:2005` apaga o arquivo apontado. Caminho: exige quem já controla o ambiente do processo; o motivo de corrigir é a regra já firmada no R2 do lote a ("nascem vazios: o fim nunca age em valor herdado do ambiente", `:186`), que esta mudança deixa de cumprir. Severidade: baixa. Correção mínima: acrescentar `trava="" trava_minha=""` à inicialização de `:186-189`. Esforço: P. Dono: o autor do item.

**A3.** Evidência: `:2057-2062`. A sessão A move a trava que julgou morta; se B já a trocou pela sua, A tenta devolvê-la com `ln`, que falha se C criou a trava no intervalo, e A apaga a de B. Exige três rodadas do mesmo PR na mesma janela curta e não tem atacante. Severidade: informativa. Correção, se o cartão for aceito: devolver com `mv -n` ou registrar a perda com aviso a B. Esforço: P. Dono: o autor do item.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, a suíte nova (12 testes, OK) e a sonda do espaço de pids. O `ps` não roda no sandbox desta máquina (lacuna para sondar o A1 com a string real).
